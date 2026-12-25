"""Orakel: die Tabelle des Löser gegen eine rekursive Vorwärtssuche mit Rundenzähler (anderer Rechenweg, ohne Bitmasken, geordnete Jäger).

`kann(c, r, t)`: Erzwingen die Jäger auf c (am Zug) gegen den Flüchtigen auf r den Fang in höchstens t Runden? Rang = kleinstes solches t; die Zahl der Stellungen
ist eine obere Schranke für t, darüber gilt „nicht zu erzwingen“."""

import random
from functools import lru_cache
from itertools import product

import networkx as nx
import pytest

import fbr_loeser as L
import fbr_netz as N


def orakel(netz, k):
    """{(Jägerstellung sortiert, r): Rang oder None} für alle Stellungen mit r außerhalb der Jäger."""
    n, strecken = netz
    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from((u, v) for u, v, _ in strecken)
    nb = [sorted([v, *g.neighbors(v)]) for v in range(n)]
    schranke = n ** (k + 1)

    @lru_cache(maxsize=None)
    def kann(c, r, t):
        if t == 0:
            return False
        for c2 in product(*(nb[j] for j in c)):
            if r in c2:
                return True
            if all(kann(c2, q, t - 1) for q in nb[r] if q not in c2):
                return True
        return False

    ergebnis = {}
    for c in product(range(n), repeat=k):
        if list(c) != sorted(c):
            continue
        for r in range(n):
            if r in c:
                continue
            ergebnis[c, r] = next((t for t in range(1, schranke + 1) if kann(c, r, t)), None)
    return ergebnis


def vergleiche(netz, k, name=""):
    loesung = L.Loesung(netz, k)
    for (c, r), erwartet in orakel(netz, k).items():
        assert loesung.rang(c, r) == erwartet, (name, c, r, netz)


def netz_aus_nx(g):
    return N.netz_aus(g.number_of_nodes(), list(g.edges()))


def zufallsnetz(rng, n):
    paare = {(rng.randrange(v), v) for v in range(1, n)}
    for _ in range(rng.randrange(0, n)):
        u, v = rng.sample(range(n), 2)
        paare.add((min(u, v), max(u, v)))
    return N.netz_aus(n, sorted(paare))


def test_oracle_itself_on_the_fork(gabel):
    o = orakel(gabel, 1)
    assert o[(1,), 3] == 2 and o[(2,), 3] == 1 and max(o[(1,), r] for r in (0, 2, 3, 4)) == 2


def test_all_trees_up_to_seven_stations():
    for n in range(2, 8):
        for g in nx.nonisomorphic_trees(n):
            vergleiche(netz_aus_nx(g), 1, "Baum")


@pytest.mark.parametrize("n", range(4, 9))
def test_rings(n):
    vergleiche(N.ring(n), 1, "Ring")


def test_the_two_plans_of_the_demo():
    n, baum, weitere = N.stadt_teile(3, 4, 37)
    vergleiche((n, baum), 1, "Plan ohne")
    vergleiche((n, sorted(baum + [e for e in weitere if e[:2] == (2, 6)])), 1, "Plan mit")


def test_random_connected_nets_one_and_two_hunters():
    rng = random.Random(5)
    for i in range(40):
        vergleiche(zufallsnetz(rng, rng.randint(2, 7)), 1, f"Zufall {i}")
    for i in range(12):
        vergleiche(zufallsnetz(rng, rng.randint(3, 6)), 2, f"Zufall zwei {i}")
