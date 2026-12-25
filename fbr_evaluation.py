"""Die zwei Stadtpläne, ihre Kennzahlen, die Tabellen und die Verdikte (reine Funktionen, die App ruft st.<Art>(Text))."""

from dataclasses import dataclass

import fbr_constants as C
from fbr_loeser import Loesung, jaegerzahl
from fbr_netz import gitter_positionen, stadt_teile


@dataclass(frozen=True)
class Planwerte:
    plan: str
    strecken: int
    jaeger: int                   # kleinste Zahl Jäger, die den Fang erzwingt
    fang: int                     # Runden mit dieser Zahl beim besten Start
    bester_start: tuple           # Stationen der Jäger beim besten Start
    starts_ein: int               # Startstationen, von denen EIN Jäger den Fang erzwingt
    fangbar: tuple                # (fangbare, alle) Stellungen mit einem Jäger am Zug


def netz_fuer(plan: str):
    """Ohne Rundweg: der Spannbaum des Beispielplans; mit: dazu die eine Strecke C.ZUSATZ aus demselben Plan."""
    if plan not in C.PLAN_NAMEN:
        raise ValueError(f"Unbekannter Stadtplan: {plan!r}")
    n, baum, weitere = stadt_teile(C.ZEILEN, C.SPALTEN, C.PLAN_SEED)
    if plan == C.PLAN_OHNE:
        return n, baum
    zusatz = [e for e in weitere if (e[0], e[1]) == C.ZUSATZ]
    return n, sorted(baum + zusatz)


def positionen():
    return gitter_positionen(C.ZEILEN, C.SPALTEN)


def planwerte(plan: str) -> Planwerte:
    netz = netz_fuer(plan)
    ein = Loesung(netz, 1)
    k, fang, start = jaegerzahl(netz)
    return Planwerte(plan, len(netz[1]), k, fang, start, ein.gewinnstarts(), ein.fangbare_stellungen())


def runden_text(t: int) -> str:
    return "1 Runde" if t == 1 else f"{t} Runden"


def verdict_kern(w: Planwerte, start: int, fang_start: int | None, n: int = C.STATIONEN) -> tuple[str, str]:
    """Verdikt der Kernfrage für den gewählten Stadtplan und die gewählte Startstation."""
    if fang_start is not None:
        text = (f"**Ja, hier reicht ein Jäger.** Von Station {start} aus erzwingt er den Fang in höchstens {runden_text(fang_start)}, "
                "auch gegen den besten Flüchtigen.")
        if fang_start == w.fang:
            text += " Kein Start ist schneller."
        else:
            text += f" Am schnellsten geht es von Station {w.bester_start[0]}: {runden_text(w.fang)}."
        return "success", text
    return "warning", (f"**Nein, hier nicht.** Auf diesem Stadtplan kann ein Jäger den Fang nicht erzwingen: Von keiner der {n} Startstationen aus "
                       f"gelingt es ihm gegen den besten Flüchtigen. Erst {w.jaeger} Jäger schaffen es, beim besten Start in {runden_text(w.fang)}.")


def verdict_spiel(runde: int, gefangen: bool, rang: int | None) -> tuple[str, str]:
    """Stand der laufenden Partie: gefangen, fangbar in `rang` Runden oder nicht zu erzwingen."""
    if gefangen:
        return "success", f"**Gefangen** nach {runden_text(runde)}."
    if rang is not None:
        return "info", f"Spielen beide bestmöglich, fällt der Fang in {runden_text(rang)}."
    return "warning", "Von hier aus ist der Fang nicht zu erzwingen. Der Flüchtige dieser Demo spielt bestmöglich und bleibt darum frei."


def rang_kennzahl(gefangen: bool, rang: int | None) -> str:
    if gefangen:
        return "gefangen"
    return "nicht sicher" if rang is None else f"in {runden_text(rang)}"


def vergleich_tabelle(werte) -> tuple[list, list]:
    """(Kopf, Zeilen) der Gegenüberstellung der Stadtpläne."""
    kopf = ["Stadtplan", "Strecken", "Jäger nötig", "Runden bis zum Fang (bester Start)", "Startstationen, von denen ein Jäger den Fang erzwingt"]
    zeilen = [[C.PLAN_NAMEN[w.plan], str(w.strecken), str(w.jaeger), str(w.fang), f"{w.starts_ein} von {C.STATIONEN}"] for w in werte]
    return kopf, zeilen


def stellungen_tabelle(loesung: Loesung) -> list[dict]:
    """Alle Stellungen mit einem Jäger am Zug: Zeile = Station des Jägers, Spalte = Station des Flüchtigen; „–“ auf derselben Station."""
    zeilen = []
    for c in range(loesung.n):
        zeile = {"Jäger auf": str(c)}
        for r in range(loesung.n):
            rang = loesung.rang((c,), r)
            zeile[str(r)] = "–" if c == r else "nie" if rang is None else str(rang)
        zeilen.append(zeile)
    return zeilen
