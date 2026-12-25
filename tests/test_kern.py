"""Netz, Löser und Spiel gegen Handrechnung (Mini-Instanz „Gabel“, Ring mit 4 Stationen) und die Gleichstandsregeln."""

import pytest
from conftest import GABEL

import fbr_loeser as L
import fbr_netz as N
import fbr_spiel as S
from fbr_rng import SplitMix64


def test_splitmix64_reference_values():
    # Referenzfolge von SplitMix64 mit Zustand 0 (veröffentlichte Testwerte des Verfahrens)
    z = SplitMix64(0)
    assert [z.next() for _ in range(3)] == [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]


def test_city_plan_is_the_tree_plus_the_extra_streets_and_is_connected():
    n, baum, weitere = N.stadt_teile(3, 4, 37)
    assert n == 12 and len(baum) == 11 and [(u, v) for u, v, _ in weitere] == [(0, 4), (2, 6)]
    assert N.stadt(3, 4, 37) == (12, sorted(baum + weitere))
    assert N.komponente((n, baum), 0) == tuple(range(12))


def test_neighbours_are_closed_and_sorted(gabel):
    assert N.nachbarn(gabel) == [[0, 1], [0, 1, 2, 4], [1, 2, 3], [2, 3], [1, 4]]
    assert N.nachbarmasken(gabel, offen=True)[1] == 0b10101


def test_grid_positions_and_ring_helpers():
    assert N.gitter_positionen(2, 3) == [(0, 0), (1, 0), (2, 0), (0, -1), (1, -1), (2, -1)]
    assert N.ring(4)[1] == [(0, 1, 0), (0, 3, 0), (1, 2, 0), (2, 3, 0)]
    assert [len(x) for x in N.nachbarn(N.stern(5))] == [5, 2, 2, 2, 2]


def test_distances_on_the_fork(gabel):
    d = N.abstaende(gabel)
    assert [max(z) for z in d] == [3, 2, 2, 3, 3]


def test_component_stops_at_blocked_stations(gabel):
    assert N.komponente(gabel, 3, (2,)) == (3,)
    assert N.komponente(gabel, 0, (1,)) == (0,)
    assert N.komponente(gabel, 4, ()) == (0, 1, 2, 3, 4)
    assert N.komponente(gabel, 2, (2,)) == ()


def test_fork_by_hand(gabel):
    s = L.Loesung(gabel, 1)
    assert [s.fang_ab_start((c,)) for c in range(5)] == [3, 2, 2, 3, 3]
    assert s.bester_start() == ((1,), 2)                      # Gleichstand 1 und 2: die kleinere Station
    assert s.rang((1,), 3) == 2                               # Jäger nach 2 (der Flüchtige kann nur stehen), dann nach 3
    assert s.rang((3,), 3) == 0 and s.rang((2,), 3) == 1
    st = S.beginn(s, (1,))
    assert st.fluechtiger == 3 and not st.gefangen
    st = S.zug(s, st, (2,))
    assert (st.fluechtiger, st.runde, st.gefangen) == (3, 1, False)
    st = S.zug(s, st, (3,))
    assert st.gefangen and st.runde == 2


def test_one_street_more_triangle_and_square(gabel):
    dreieck = N.netz_aus(5, GABEL + [(2, 4)])
    viereck = N.netz_aus(5, GABEL + [(0, 3)])
    assert L.Loesung(dreieck, 1).bester_start()[1] is not None
    assert L.Loesung(viereck, 1).bester_start() == (None, None)


def test_ring_of_four_one_hunter_never_two_in_one_round():
    ring = N.ring(4)
    ein = L.Loesung(ring, 1)
    for c in range(4):
        assert ein.rang((c,), (c + 2) % 4) is None              # die Station gegenüber ist nie fangbar
        assert ein.rang((c,), (c + 1) % 4) == 1
    assert L.jaegerzahl(ring) == (2, 1, (0, 1))


def test_flight_rule_largest_rank_then_distance_then_number():
    s = L.Loesung(N.ring(6), 1)
    # Ring 6, Jäger auf 0, Flüchtiger auf 3: 2, 3, 4 sind alle nie fangbar; 3 ist am weitesten entfernt
    assert [s.rang((0,), q) for q in (2, 3, 4)] == [None, None, None]
    assert s.fluechtiger_zug((0,), 3) == 3
    assert s.fluechtiger_start((0,)) == 3
    # Flüchtiger auf 2: 2 und 3 (nie fangbar) vor 1; 3 ist weiter weg
    assert s.fluechtiger_zug((0,), 2) == 3
    pfad = L.Loesung(N.pfad(5), 1)
    assert pfad.fluechtiger_start((2,)) == 0                   # beide Enden gleich weit und gleich gut: die kleinste Nummer


def test_flight_rule_prefers_never_over_a_long_chase(gabel):
    s = L.Loesung(N.netz_aus(5, GABEL + [(0, 3)]), 1)
    for c in range(5):
        r = s.fluechtiger_start((c,))
        assert s.rang((c,), r) is None


def test_best_move_rule_smallest_worst_rank_then_distance_then_number(gabel):
    s = L.Loesung(gabel, 1)
    assert s.bester_zug((1,), 3) == (2,)                       # nur so wird es in 2 Runden gefangen
    ring = L.Loesung(N.ring(6), 1)
    assert ring.bester_zug((0,), 3) == (1,)                    # kein sicherer Zug: auf ihn zu; 1 und 5 gleich nah, kleinste Nummer
    assert ring.bester_zug((1,), 2) == (2,)                    # sofort fangen
    # zwei Jäger: Zug als sortierte Stellung
    zwei = L.Loesung(N.ring(4), 2)
    ziel = zwei.bester_zug((0, 1), 3)
    assert ziel == tuple(sorted(ziel)) and 3 in ziel


def test_two_hunters_move_at_most_one_street_each():
    s = L.Loesung(N.pfad(4), 2)
    assert s.folge[(0, 3)] == [(0, 2), (0, 3), (1, 2), (1, 3)]
    with pytest.raises(ValueError):
        S.zug(s, S.beginn(s, (0, 3)), (2, 3))


def test_illegal_moves_and_moves_after_the_catch(gabel):
    s = L.Loesung(gabel, 1)
    st = S.beginn(s, (1,))
    with pytest.raises(ValueError):
        S.zug(s, st, (3,))                                     # zwei Strecken weit
    ende = S.spielen(s, (1,), [(2,), (3,), (2,)])              # Züge nach dem Fang werden nicht ausgeführt
    assert ende.gefangen and ende.runde == 2
    with pytest.raises(ValueError):
        S.zug(s, ende, (2,))
    assert S.gebiet(s, ende) == ()


def test_territory_is_the_reachable_part(gabel):
    s = L.Loesung(gabel, 1)
    assert S.gebiet(s, S.beginn(s, (1,))) == (3, 2) [::-1]
    assert S.rang_jetzt(s, S.beginn(s, (1,))) == 2
