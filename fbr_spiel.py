"""Eine gespielte Partie: der Mensch (oder „Bester Zug“) führt die Jäger, der Flüchtige folgt der Rechnung. Unveränderliche Stände, jede Partie ist aus
Start und Zugfolge vollständig wiederherstellbar (die App speichert nur diese beiden)."""

from dataclasses import dataclass

from fbr_loeser import Loesung
from fbr_netz import komponente


@dataclass(frozen=True)
class Stand:
    jaeger: tuple                 # Stationen der Jäger, aufsteigend
    fluechtiger: int | None       # None, wenn es gar keine freie Station gibt
    runde: int                    # gespielte Runden (Züge der Jäger)
    gefangen: bool


def beginn(loesung: Loesung, start) -> Stand:
    jaeger = tuple(sorted(start))
    r = loesung.fluechtiger_start(jaeger)
    return Stand(jaeger, r, 0, r is None)


def zug(loesung: Loesung, stand: Stand, ziel) -> Stand:
    """Eine Runde: die Jäger gehen auf `ziel` (nur eine Strecke je Jäger), dann antwortet der Flüchtige. ValueError bei einem unerlaubten Zug."""
    if stand.gefangen:
        raise ValueError("Die Partie ist schon vorbei")
    ziel = tuple(sorted(ziel))
    if ziel not in loesung.folge[stand.jaeger]:
        raise ValueError(f"Kein erlaubter Zug von {stand.jaeger} nach {ziel}")
    if stand.fluechtiger in ziel:
        return Stand(ziel, stand.fluechtiger, stand.runde + 1, True)
    antwort = loesung.fluechtiger_zug(ziel, stand.fluechtiger)
    if antwort is None:
        return Stand(ziel, stand.fluechtiger, stand.runde + 1, True)
    return Stand(ziel, antwort, stand.runde + 1, False)


def spielen(loesung: Loesung, start, zuege) -> Stand:
    """Partie vom Start an nachspielen; Züge nach dem Fang werden nicht mehr ausgeführt."""
    stand = beginn(loesung, start)
    for ziel in zuege:
        if stand.gefangen:
            break
        stand = zug(loesung, stand, ziel)
    return stand


def gebiet(loesung: Loesung, stand: Stand) -> tuple:
    """Alle Stationen, die der Flüchtige erreichen kann, ohne eine Station der Jäger zu betreten; leer, wenn er gefangen ist."""
    if stand.gefangen:
        return ()
    return komponente(loesung.netz, stand.fluechtiger, stand.jaeger)


def rang_jetzt(loesung: Loesung, stand: Stand):
    """Runden bis zum Fang bei bestem Spiel beider ab diesem Stand (0: gefangen, None: nicht zu erzwingen)."""
    return 0 if stand.gefangen else loesung.rang(stand.jaeger, stand.fluechtiger)
