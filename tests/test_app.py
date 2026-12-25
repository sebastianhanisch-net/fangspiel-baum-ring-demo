"""AppTest: Standard, jedes Preset, jeder Regler an beiden Grenzen, Permalink, die Jagd über die Knöpfe und der PDF-Knopf."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import fbr_constants as C

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh_app(**query) -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metrics(at):
    return {m.label: m.value for m in at.metric}


def _klick(at, key):
    at.button(key=key).click().run()
    assert not at.exception, [str(e) for e in at.exception]


def test_app_loads_with_the_tree_and_start_four():
    at = _fresh_app()
    assert _metrics(at) == {"Gespielte Runden": "0", "Stationen im Gebiet": at.metric[1].value, "Fang bei bestem Spiel": "in 4 Runden"}
    assert "Ja, hier reicht ein Jäger" in at.success[-1].value


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert len(labels) >= 6
    for index, label in enumerate(labels):
        at = _fresh_app()
        if at.button[index].disabled:
            continue
        at.button[index].click().run()
        assert not at.exception, (label, [str(e) for e in at.exception])


@pytest.mark.parametrize("plan", list(C.PLAN_NAMEN))
@pytest.mark.parametrize("start", [0, C.STATIONEN - 1])
def test_both_controls_at_both_ends(plan, start):
    at = _fresh_app()
    at.sidebar.radio(key="plan_radio").set_value(plan).run()
    at.sidebar.selectbox(key="start_wahl").set_value(start).run()
    assert not at.exception, [str(e) for e in at.exception]
    erwartet = "nicht sicher" if plan == C.PLAN_MIT else "in "
    assert _metrics(at)["Fang bei bestem Spiel"].startswith(erwartet)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_every_preset(name):
    at = _fresh_app()
    _klick(at, f"preset_{name}")
    assert at.session_state["plan_radio"] == C.PRESETS[name]["plan"]
    assert at.session_state["start_wahl"] == C.PRESETS[name]["start"]


def test_permalink_is_read_and_clamped():
    at = _fresh_app(plan="mit", start="7")
    assert at.session_state["plan_radio"] == "mit" and at.session_state["start_wahl"] == 7
    at = _fresh_app(plan="unsinn", start="99")
    assert at.session_state["plan_radio"] == "ohne" and at.session_state["start_wahl"] == C.STATIONEN - 1
    at = _fresh_app(start="abc")
    assert at.session_state["start_wahl"] == 4


def test_best_move_catches_in_four_rounds_on_the_tree():
    at = _fresh_app()
    for runde in range(1, 5):
        _klick(at, "bester_zug")
        assert _metrics(at)["Gespielte Runden"] == str(runde)
    assert _metrics(at)["Fang bei bestem Spiel"] == "gefangen" and _metrics(at)["Stationen im Gebiet"] == "0"
    assert any("Gefangen** nach 4 Runden" in s.value for s in at.success)
    assert at.button(key="bester_zug").disabled
    _klick(at, "neu")
    assert _metrics(at)["Gespielte Runden"] == "0" and not at.button(key="bester_zug").disabled


def test_the_fugitive_stays_free_on_the_ring_plan():
    at = _fresh_app(plan="mit")
    for _ in range(8):
        _klick(at, "bester_zug")
    assert _metrics(at)["Gespielte Runden"] == "8" and _metrics(at)["Fang bei bestem Spiel"] == "nicht sicher"


def test_move_buttons_and_stay():
    at = _fresh_app()
    keys = [b.key for b in at.button if (b.key or "").startswith("zug_")]
    assert "zug_4" in keys and len(keys) >= 2                 # Stehen bleiben ist dabei
    assert at.button(key="zug_4").label == "Stehen bleiben"
    ziel = next(k for k in keys if k != "zug_4")
    _klick(at, ziel)
    assert _metrics(at)["Gespielte Runden"] == "1"
    assert at.button(key=ziel).label == "Stehen bleiben"


def test_changing_a_control_starts_a_new_hunt():
    at = _fresh_app()
    _klick(at, "bester_zug")
    at.sidebar.radio(key="plan_radio").set_value("mit").run()
    assert _metrics(at)["Gespielte Runden"] == "0"
    at.sidebar.radio(key="plan_radio").set_value("ohne").run()
    assert _metrics(at)["Gespielte Runden"] == "0"


def test_pdf_is_built_only_on_click_and_dropped_when_the_state_changes():
    at = _fresh_app()
    assert not at.get("download_button")
    _klick(at, "pdf_knopf")
    assert at.get("download_button")
    assert at.session_state["pdf"][0][:5] == b"%PDF-"
    _klick(at, "bester_zug")
    assert not at.get("download_button")


def test_table_of_all_positions_shows_never_only_on_the_ring_plan():
    at = _fresh_app()
    assert "nie" not in at.dataframe[0].value.to_string()
    at.sidebar.radio(key="plan_radio").set_value("mit").run()
    assert "nie" in at.dataframe[0].value.to_string()
