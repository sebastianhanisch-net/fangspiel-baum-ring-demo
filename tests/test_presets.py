"""Presets: vollständig, gültige Werte, das erste gleich den Standardwerten; Schlüssel stimmen mit den Reglern überein."""

import fbr_constants as C
import fbr_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_allowed():
    for preset in C.PRESETS.values():
        assert preset["plan"] in C.PLAN_NAMEN and 0 <= preset["start"] < C.STATIONEN


def test_default_preset_equals_the_default_settings():
    assert C.PRESETS[next(iter(C.PRESETS))] == {"plan": C.DEFAULT_PLAN, "start": C.DEFAULT_START}


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_both_plans_have_a_preset():
    assert {p["plan"] for p in C.PRESETS.values()} == set(C.PLAN_NAMEN)
