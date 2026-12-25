"""Konstanten: der Beispielplan, Regler-Grenzen, Presets und die Zahlen der Messreihen, die die App nennt (tests/test_claims.py rechnet jede nach)."""

# Beispielplan: Gitter aus 3 mal 4 Stationen, erzeugt aus dem Zufalls-Seed 37
ZEILEN, SPALTEN, PLAN_SEED = 3, 4, 37
STATIONEN = ZEILEN * SPALTEN
ZUSATZ = (2, 6)                 # die eine Strecke, die aus dem Baum den Plan mit Rundweg macht
RUNDWEG = (1, 2, 6, 5)          # der Rundweg, den sie schließt

PLAN_OHNE, PLAN_MIT = "ohne", "mit"
PLAN_NAMEN = {PLAN_OHNE: "ohne Rundweg", PLAN_MIT: "mit einer Strecke mehr"}
DEFAULT_PLAN, DEFAULT_START = PLAN_OHNE, 4

PRESETS = {
    "Ohne Rundweg, Start 4": {"plan": PLAN_OHNE, "start": DEFAULT_START},
    "Eine Strecke mehr, Start 4": {"plan": PLAN_MIT, "start": DEFAULT_START},
}
PRESET_HELP = {
    "Ohne Rundweg, Start 4": "Der Stadtplan ist ein Baum: Zwischen zwei Stationen gibt es genau einen Weg.",
    "Eine Strecke mehr, Start 4": "Dieselben Stationen, dazu die Strecke 2–6. Sie schließt den Rundweg über die Stationen 1, 2, 6 und 5.",
}

# Messung: alle Bäume mit 2 bis 9 Stationen (bis auf Umnummerierung), dazu je eine Strecke mehr
BAEUME_BIS_9 = 94
DREIECKE_BIS_9 = 915            # neue Strecke schließt ein Dreieck: ein Jäger reicht in allen diesen Fällen
