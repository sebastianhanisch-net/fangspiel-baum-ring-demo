"""Jede Zahl aus README und App, neu gerechnet."""

from functools import lru_cache
from pathlib import Path

import networkx as nx

import fbr_constants as C
import fbr_evaluation as ev
import fbr_loeser as L
import fbr_netz as N
import fbr_spiel as S
from fbr_rng import SplitMix64

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")


def loesung(plan, k=1):
    return L.Loesung(ev.netz_fuer(plan), k)


@lru_cache(maxsize=None)
def baeume():
    """Alle Bäume mit 2 bis 9 Stationen (bis auf Umnummerierung)."""
    return [N.netz_aus(n, list(g.edges())) for n in range(2, 10) for g in nx.nonisomorphic_trees(n)]


def test_the_two_plans_of_the_demo():
    ohne, mit = ev.planwerte(C.PLAN_OHNE), ev.planwerte(C.PLAN_MIT)
    assert (ohne.strecken, ohne.jaeger, ohne.fang, ohne.bester_start, ohne.starts_ein) == (11, 1, 4, (4,), 12)
    assert (mit.strecken, mit.jaeger, mit.fang, mit.starts_ein) == (12, 2, 3, 0)
    assert mit.fangbar == (78, 132) and ohne.fangbar == (132, 132)
    assert "78 von 132" in README and "0 von 12" in README


def test_catch_time_per_start_on_the_tree_is_the_distance_to_the_farthest_station():
    s = loesung(C.PLAN_OHNE)
    zeiten = [s.fang_ab_start((c,)) for c in range(12)]
    assert zeiten == [7, 6, 7, 8, 4, 5, 6, 7, 5, 6, 7, 8]
    assert zeiten == [max(z) for z in N.abstaende(ev.netz_fuer(C.PLAN_OHNE))]
    assert "7, 6, 7, 8, 4, 5, 6, 7, 5, 6, 7, 8" in README


def test_the_two_additional_streets_of_the_plan_give_the_same_numbers():
    n, baum, weitere = N.stadt_teile(3, 4, 37)
    for extra in weitere:                                     # 0-4 und 2-6
        netz = (n, sorted(baum + [extra]))
        ein = L.Loesung(netz, 1)
        assert ein.gewinnstarts() == 0 and ein.fangbare_stellungen() == (78, 132)
        assert L.jaegerzahl(netz)[:2] == (2, 3)


def test_the_extra_street_closes_the_ring_named_in_the_app():
    netz = ev.netz_fuer(C.PLAN_MIT)
    paare = {(u, v) for u, v, _ in netz[1]}
    ring = C.RUNDWEG
    assert all(tuple(sorted((ring[i], ring[(i + 1) % 4]))) in paare for i in range(4))
    assert C.ZUSATZ in paare and C.ZUSATZ not in {(u, v) for u, v, _ in ev.netz_fuer(C.PLAN_OHNE)[1]}


def test_following_the_fugitive_catches_on_the_tree_and_the_territory_shrinks():
    s = loesung(C.PLAN_OHNE)
    for start in range(12):
        stand = S.beginn(s, (start,))
        soll = s.rang((start,), stand.fluechtiger)
        groesse = 12
        while not stand.gefangen:
            c = stand.jaeger[0]
            ziel = min(w for w in s.nb[c] if s.abstand[w][stand.fluechtiger] < s.abstand[c][stand.fluechtiger])
            stand = S.zug(s, stand, (ziel,))
            if not stand.gefangen:
                neu = len(S.gebiet(s, stand))
                assert neu < groesse
                groesse = neu
        assert stand.runde == soll == s.fang_ab_start((start,))


def test_all_trees_one_hunter_following_is_never_slower():
    assert len(baeume()) == C.BAEUME_BIS_9 == 94
    stellungen = frei = 0
    for netz in baeume():
        s = L.Loesung(netz, 1)
        d = s.abstand
        memo = {}

        def gier(c, r):
            if c == r:
                return 0
            if (c, r) not in memo:
                c2 = min(w for w in s.nb[c] if d[w][r] < d[c][r])
                memo[c, r] = 1 if c2 == r else 1 + max(gier(c2, q) for q in s.nb[r] if q != c2)
            return memo[c, r]

        assert [s.fang_ab_start((c,)) for c in range(netz[0])] == [max(z) for z in d]
        for c in range(netz[0]):
            for r in range(netz[0]):
                stellungen += 1
                frei += c != r
                assert gier(c, r) == s.rang((c,), r)
    assert (stellungen, frei) == (6154, 5406)
    assert "94 Bäume" in README and "5406 Stellungen mit freiem Flüchtigen" in README


def test_one_street_more_triangle_or_longer_ring():
    dreiecke = [0, 0]
    laenger = [0, 0]
    for netz in baeume():
        n, strecken = netz
        d = N.abstaende(netz)
        for u in range(n):
            for v in range(u + 1, n):
                if d[u][v] == 1:
                    continue
                neu = (n, sorted(strecken + [(u, v, 0)]))
                reicht = L.Loesung(neu, 1).bester_start()[1] is not None
                ziel = dreiecke if d[u][v] == 2 else laenger
                ziel[0] += 1
                ziel[1] += reicht
    assert dreiecke == [C.DREIECKE_BIS_9, C.DREIECKE_BIS_9] == [915, 915]
    assert laenger == [1134, 0]
    assert "915 von 915" in README and "1134" in README


def test_forty_city_plans_tree_one_hunter_one_more_street_not():
    _, gitter = N.gitter(3, 4)
    zeiten, faelle, scheitern = [], 0, 0
    for seed in range(1, 41):
        n, baum, _ = N.stadt_teile(3, 4, seed)
        t = L.Loesung((n, baum), 1).bester_start()[1]
        assert t is not None
        zeiten.append(t)
        schon = {(u, v) for u, v, _ in baum}
        for u, v, _ in gitter:
            if (u, v) not in schon:
                faelle += 1
                scheitern += L.Loesung((n, sorted(baum + [(u, v, 0)])), 1).bester_start()[1] is None
    assert (min(zeiten), max(zeiten)) == (3, 6)
    assert (faelle, scheitern) == (240, 240)
    assert "3 bis 6 Runden" in README and "240 von 240" in README


def test_number_of_positions():
    ein, zwei = loesung(C.PLAN_MIT), loesung(C.PLAN_MIT, 2)
    assert len(ein.stellungen) * ein.n == 144 and len(zwei.stellungen) * zwei.n == 936
    assert "144 Stellungen" in README and "936" in README


def test_a_thousand_random_hunter_walks_never_catch_on_the_ring_plan():
    s = loesung(C.PLAN_MIT)
    zufall = SplitMix64(1)
    gefangen = 0
    for _ in range(1000):
        stand = S.beginn(s, (zufall.below(12),))
        for _ in range(100):
            ziele = s.nb[stand.jaeger[0]]
            stand = S.zug(s, stand, (ziele[zufall.below(len(ziele))],))
            if stand.gefangen:
                gefangen += 1
                break
    assert gefangen == 0
    assert "1000 zufällige Jägerfolgen" in README
