"""Verdikte und Tabellen an handgesetzten Werten: jeder Zweig und jede Zahl im Text."""

import fbr_constants as C
import fbr_evaluation as ev
import fbr_loeser as L
import fbr_netz as N


def werte(plan=C.PLAN_OHNE, jaeger=1, fang=4, start=(4,), ein=12):
    return ev.Planwerte(plan, 11, jaeger, fang, start, ein, (132, 132))


def test_verdict_yes_names_start_and_rounds():
    art, text = ev.verdict_kern(werte(), 4, 4)
    assert art == "success"
    assert "Von Station 4 aus" in text and "höchstens 4 Runden" in text and "Kein Start ist schneller." in text


def test_verdict_yes_with_a_slower_start_names_the_best_one():
    art, text = ev.verdict_kern(werte(), 0, 7)
    assert art == "success" and "Von Station 0 aus" in text and "höchstens 7 Runden" in text
    assert "Am schnellsten geht es von Station 4: 4 Runden." in text


def test_verdict_no_names_hunters_rounds_and_stations():
    art, text = ev.verdict_kern(werte(C.PLAN_MIT, 2, 3, (1, 6), 0), 4, None)
    assert art == "warning"
    assert "Von keiner der 12 Startstationen" in text and "Erst 2 Jäger" in text and "in 3 Runden" in text


def test_verdict_game_all_three_states():
    assert ev.verdict_spiel(1, True, 0) == ("success", "**Gefangen** nach 1 Runde.")
    assert ev.verdict_spiel(3, True, 0)[1] == "**Gefangen** nach 3 Runden."
    art, text = ev.verdict_spiel(2, False, 1)
    assert art == "info" and "in 1 Runde." in text
    assert ev.verdict_spiel(2, False, None)[0] == "warning"


def test_catch_metric():
    assert ev.rang_kennzahl(True, 0) == "gefangen"
    assert ev.rang_kennzahl(False, None) == "nicht sicher"
    assert ev.rang_kennzahl(False, 1) == "in 1 Runde"
    assert ev.rang_kennzahl(False, 4) == "in 4 Runden"


def test_comparison_table_rows():
    kopf, zeilen = ev.vergleich_tabelle([werte(), werte(C.PLAN_MIT, 2, 3, (1, 6), 0)])
    assert len(kopf) == 5
    assert zeilen[0] == ["ohne Rundweg", "11", "1", "4", "12 von 12"]
    assert zeilen[1] == ["mit einer Strecke mehr", "11", "2", "3", "0 von 12"]


def test_position_table_marks_same_station_and_never():
    s = L.Loesung(N.ring(4), 1)
    tabelle = ev.stellungen_tabelle(s)
    assert tabelle[0] == {"Jäger auf": "0", "0": "–", "1": "1", "2": "nie", "3": "1"}
    assert len(tabelle) == 4
