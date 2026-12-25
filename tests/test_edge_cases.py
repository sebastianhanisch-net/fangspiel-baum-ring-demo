"""Randfälle: eine und zwei Stationen, Jäger schon beim Flüchtigen, alle Stationen besetzt, getrennte Netze, Grenzen der Jägerzahl."""

import pytest

import fbr_loeser as L
import fbr_netz as N
import fbr_spiel as S


def test_one_station_the_hunter_is_already_there():
    s = L.Loesung((1, []), 1)
    assert s.fang_ab_start((0,)) == 0 and s.bester_start() == ((0,), 0)
    st = S.beginn(s, (0,))
    assert st.gefangen and st.fluechtiger is None and S.gebiet(s, st) == ()


def test_two_stations():
    s = L.Loesung(N.pfad(2), 1)
    assert s.rang((0,), 1) == 1 and s.fang_ab_start((0,)) == 1
    st = S.beginn(s, (0,))
    assert st.fluechtiger == 1
    assert S.zug(s, st, (1,)).gefangen


def test_hunter_on_the_fugitive_has_rank_zero():
    s = L.Loesung(N.ring(5), 1)
    assert all(s.rang((c,), c) == 0 for c in range(5))


def test_disconnected_net_needs_a_hunter_per_part():
    netz = N.netz_aus(4, [(0, 1), (2, 3)])
    assert L.Loesung(netz, 1).bester_start() == (None, None)
    assert L.jaegerzahl(netz)[0] == 2


def test_hunter_number_is_capped():
    assert L.jaegerzahl(N.ring(6), k_max=1) == (None, None, None)
    with pytest.raises(ValueError):
        L.Loesung(N.pfad(3), 0)


def test_as_many_hunters_as_stations():
    s = L.Loesung(N.pfad(2), 2)
    assert s.fang_ab_start((0, 1)) == 0
    assert S.beginn(s, (0, 1)).gefangen


def test_unknown_plan_is_rejected():
    import fbr_evaluation as ev

    with pytest.raises(ValueError):
        ev.netz_fuer("anders")
