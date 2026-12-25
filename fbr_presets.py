"""Permalink (Begrenzen), Presets (Schnellstart) und der Zustand der gespielten Partie."""

from dataclasses import dataclass

import streamlit as st

import fbr_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: int | None = None
    hi: int | None = None
    options: tuple = ()           # erlaubte Werte, wenn es keine Zahlenspanne ist


SETTING_SPECS = {
    "plan_radio": SettingSpec("plan", str, C.DEFAULT_PLAN, options=tuple(C.PLAN_NAMEN)),
    "start_wahl": SettingSpec("start", int, C.DEFAULT_START, 0, C.STATIONEN - 1),
}
PRESET_KEYS = {"plan": "plan_radio", "start": "start_wahl"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen; Unbekanntes wird ignoriert, Zahlen auf die Grenzen begrenzt."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
            if spec.options and value not in spec.options:
                continue
            if spec.lo is not None:
                value = max(spec.lo, value)
            if spec.hi is not None:
                value = min(spec.hi, value)
            st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt jeden Regler (ein Preset ohne Eintrag meint den Standardwert) und beginnt die Partie neu."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)
    neu_beginnen()


def aktives_preset():
    """Name des Presets, dessen Werte genau den aktuellen Einstellungen entsprechen, sonst None."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
               for state_key, spec in SETTING_SPECS.items()):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")


# --- Partie -----------------------------------------------------------------------------------------------------------------------------------

def zuege(schluessel):
    """Die bisher gespielten Züge der Partie mit diesem Schlüssel (Stadtplan, Start); ein anderer Schlüssel beginnt neu."""
    partie = st.session_state.get("partie")
    if partie is None or partie[0] != schluessel:
        st.session_state["partie"] = partie = (schluessel, ())
    return partie[1]


def ziehen(schluessel, ziel):
    st.session_state["partie"] = (schluessel, zuege(schluessel) + (ziel,))


def neu_beginnen():
    st.session_state.pop("partie", None)
