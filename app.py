"""Ein Jäger reicht nicht immer - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein Jäger verfolgt einen Flüchtigen auf einem Stadtplan, beide sehen sich (Cops and Robbers). Ohne Rundweg (Baum) reicht ein Jäger, mit einer Strecke mehr, die einen
Rundweg aus mindestens vier Stationen schließt, nicht. Die Jagd wird live über alle Stellungen gerechnet.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import pandas  # noqa: F401  früh geladen, damit kein Lauf beim Kaltstart ein halb geladenes Modul sieht
import streamlit as st

import fbr_constants as C
import fbr_evaluation as ev
from fbr_layout import dunkles_design, kopf_css
from fbr_loeser import Loesung
from fbr_pdf_export import bericht
from fbr_plot import stadtplan
from fbr_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    neu_beginnen,
    sidebar_presets,
    sync_query_params,
    ziehen,
    zuege,
)
from fbr_spiel import gebiet, rang_jetzt, spielen

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Ein Jäger reicht nicht immer – Sebastian Hanisch", layout="wide")


@st.cache_resource(show_spinner=False)
def _loesung(plan):
    return Loesung(ev.netz_fuer(plan), 1)


@st.cache_data(show_spinner=False)
def _werte(plan):
    return ev.planwerte(plan)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in fbr_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🚓 Ein Jäger reicht nicht immer")

st.markdown(
    """
Fahndung in einer erfundenen Stadt: Ein **Jäger** verfolgt einen **Flüchtigen** über einen **Stadtplan** aus Stationen und Strecken, und beide sehen einander die ganze Zeit
(Fachname des Spiels: *Cops and Robbers*). Ohne Rundweg fängt der Jäger jeden Flüchtigen; kommt **eine** Strecke dazu, die einen Rundweg aus mindestens vier Stationen schließt, kann
er den Fang nicht mehr erzwingen. Sie können selbst jagen; weiter unten folgen **Wo die Annahmen enden** und die **Mathematische Formulierung**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/fangen-rundweg-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Ein Jäger verfolgt einen Flüchtigen, beide sehen einander. Ohne Rundweg, also ohne einen Ring, auf dem man wieder am Anfang ankommt, gewinnt der Jäger: Er geht immer auf den Flüchtigen zu, und der Teil des Netzes, in den der Jäger dabei hineinläuft und in dem der Flüchtige sitzt, wird immer kleiner. Führt aber ein Weg rundherum, wie um einen Häuserblock mit vier Ecken, kann der Flüchtige dem Jäger stets gegenüber bleiben: Nach jedem Schritt des Jägers ist die neue Gegenecke höchstens einen Schritt entfernt.

Das gilt, solange beide sich abwechseln, gleich schnell sind und der Flüchtige keinen Fehler macht. Und nur für ein Netz mit genau einem solchen Rundweg: Bei vielen Querverbindungen kann ein Jäger auch wieder reichen.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/fangen-rundweg-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert das Fangspiel", expanded=True):
    st.markdown(
        """
1. **Start:** Erst wählt der Jäger seine Station (in der Seitenleiste), dann der Flüchtige seine.
2. **Runde:** Erst zieht der Jäger, dann der Flüchtige, jeder höchstens eine Strecke. Stehenbleiben ist erlaubt. Der Flüchtige geht nie auf die Station des Jägers.
3. **Fang:** Zieht der Jäger auf die Station des Flüchtigen, ist die Jagd vorbei.
4. **Der Gegner:** Der Flüchtige dieser Demo spielt bestmöglich. Er spielt so, als kennte er jeden Plan des Jägers: Er wählt stets die Station, von der aus der Fang gar nicht oder erst am spätesten gelingt.
5. **Gebiet:** Alle Stationen, die der Flüchtige erreichen kann, ohne die Station des Jägers zu betreten, haben im Bild einen hellen orangen Hof.

**Warum es am Rundweg hängt:** Ohne Rundweg liegt der Flüchtige in einem Ast hinter dem Jäger, und jeder Schritt auf ihn zu macht diesen Ast kleiner. Mit genau einer Strecke mehr, die einen Rundweg
aus mindestens vier Stationen schließt, kann er auf der anderen Seite herumlaufen.
"""
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    plan = st.radio("Stadtplan", options=list(C.PLAN_NAMEN), format_func=C.PLAN_NAMEN.get, key="plan_radio",
                    help="Beide Pläne haben dieselben Stationen. Der zweite hat die Strecke 2–6 zusätzlich.")
    start = st.selectbox("Startstation des Jägers", options=list(range(C.STATIONEN)), key="start_wahl",
                         help="Hier beginnt der Jäger. Der Flüchtige wählt danach seine Station. Eine Änderung beginnt die Jagd neu.")

sync_query_params({"plan_radio": plan, "start_wahl": start})

# --- Die Jagd ------------------------------------------------------------------------------------------------------------------------------

loesung = _loesung(plan)
netz = loesung.netz
schluessel = (plan, int(start))
partie = zuege(schluessel)
stand = spielen(loesung, (int(start),), partie)
gebiet_jetzt = gebiet(loesung, stand)
rang = rang_jetzt(loesung, stand)

st.markdown("## 🎯 Die Jagd")
m1, m2, m3 = st.columns(3)
m1.metric("Gespielte Runden", stand.runde)
m2.metric("Stationen im Gebiet", len(gebiet_jetzt))
m3.metric("Fang bei bestem Spiel", ev.rang_kennzahl(stand.gefangen, rang))
art, text = ev.verdict_spiel(stand.runde, stand.gefangen, rang)
getattr(st, art)(text)

markiert = [C.ZUSATZ] if plan == C.PLAN_MIT else []
st.plotly_chart(
    stadtplan(netz, ev.positionen(), jaeger=stand.jaeger, fluechtiger=stand.fluechtiger, moeglich=gebiet_jetzt, moeglich_name="Gebiet des Flüchtigen",
              markiert=markiert, markiert_name="Zusätzliche Strecke 2–6"),
    width="stretch", key="stadtplan", config={"displayModeBar": False},
)
legende = "Blaues Quadrat: Jäger. Oranger Kreis: Flüchtiger. Heller oranger Hof: sein Gebiet. Die Zahlen sind die Nummern der Stationen."
if plan == C.PLAN_MIT:
    legende += " Die Strich-Punkt-Linie ist die zusätzliche Strecke 2–6."
st.caption(legende)

# --- Züge ------------------------------------------------------------------------------------------------------------------------------------

c_jetzt = stand.jaeger[0]
ziele = loesung.nb[c_jetzt]
st.markdown(f"**Zug des Jägers** (er steht auf Station {c_jetzt}):")
spalten = st.columns(len(ziele))
for spalte, w in zip(spalten, ziele):
    beschriftung = "Stehen bleiben" if w == c_jetzt else f"Jäger nach {w}"
    spalte.button(beschriftung, key=f"zug_{w}", on_click=ziehen, args=(schluessel, (w,)), disabled=stand.gefangen, width="stretch")
b1, b2 = st.columns(2)
if stand.gefangen:
    bester = stand.jaeger
else:
    bester = loesung.bester_zug(stand.jaeger, stand.fluechtiger)
b1.button("✨ Besten Zug machen", key="bester_zug", on_click=ziehen, args=(schluessel, bester), disabled=stand.gefangen, width="stretch",
          help="Der Zug, mit dem der Fang am schnellsten sicher ist. Gibt es keinen, geht der Jäger auf den Flüchtigen zu.")
b2.button("🔁 Neu beginnen", key="neu", on_click=neu_beginnen, width="stretch")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

werte = _werte(plan)
alle_werte = [_werte(p) for p in C.PLAN_NAMEN]
kern_art, kern_text = ev.verdict_kern(werte, int(start), loesung.fang_ab_start((int(start),)))

# PDF unter dem Hauptbild, erzeugt erst auf Klick
stand_pdf = (schluessel, partie)
if st.button("📄 PDF erstellen", key="pdf_knopf"):
    kopf, zeilen = ev.vergleich_tabelle(alle_werte)
    daten = bericht(
        "Ein Jäger reicht nicht immer",
        zeilen=[("Stadtplan", C.PLAN_NAMEN[plan]), ("Startstation des Jägers", start), ("Gespielte Runden", stand.runde),
                ("Stationen im Gebiet des Flüchtigen", len(gebiet_jetzt)), ("Fang bei bestem Spiel", ev.rang_kennzahl(stand.gefangen, rang))],
        plan=dict(netz=netz, positionen=ev.positionen(), jaeger=stand.jaeger, fluechtiger=stand.fluechtiger, moeglich=gebiet_jetzt, markiert=markiert),
        legende=legende,
        verdikte=[kern_text],
        tabellen=[("Die zwei Stadtpläne nebeneinander", kopf, zeilen)],
        fussnote="Demo von Sebastian Hanisch, sebastianhanisch.net. Ein kleiner erfundener Stadtplan; der Flüchtige spielt bestmöglich.",
    )
    st.session_state["pdf"] = (daten, stand_pdf)
if st.session_state.get("pdf", (None, None))[1] == stand_pdf:
    st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="ein-jaeger-reicht-nicht-immer.pdf", mime="application/pdf",
                       key="pdf_laden")

st.markdown("## ❓ Kernfrage: Reicht ein Jäger, wenn er den Flüchtigen immer sieht?")
getattr(st, kern_art)(kern_text)
st.markdown("**Die zwei Stadtpläne nebeneinander**")
kopf, zeilen = ev.vergleich_tabelle(alle_werte)
st.table([dict(zip(kopf, zeile)) for zeile in zeilen])
st.caption("Jäger wählen zuerst ihre Stationen, dann der Flüchtige; gerechnet über alle Stellungen.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    f"""
| Annahme | Wenn sie nicht gilt | Wo es weitergeht |
|---|---|---|
| **Der Jäger sieht den Flüchtigen die ganze Zeit.** | Ohne Sicht weiß der Jäger nicht, wo er suchen muss; die Zahlen dieser Seite gelten dann nicht. | „Das Netz räumen“ |
| **Der Flüchtige spielt bestmöglich.** | Ein Mensch macht Fehler und kann dann auch auf dem Rundweg gefangen werden. | – |
| **Ein Stadtplan ohne Rundweg oder mit genau einer Strecke mehr.** | Für Netze mit mehreren Rundwegen sagt diese Seite nichts. Schließt die eine neue Strecke ein Dreieck statt eines längeren Rundwegs, reicht ein Jäger weiter (gemessen an allen Bäumen mit 2 bis 9 Stationen: {C.DREIECKE_BIS_9} von {C.DREIECKE_BIS_9} Paaren aus Baum und neuer Strecke). | „Vom Fang aus rückwärts“ |
| **Ein oder zwei Jäger auf 12 Stationen.** | Wie viele Jäger ein anderer Stadtplan braucht, bleibt hier offen. | „Mehrere Jäger“ |
"""
)

st.markdown("---")

with st.expander("🧮 Alle Stellungen dieses Stadtplans"):
    st.markdown(
        "Zahl der Runden, die der Jäger bei bestem Spiel beider noch braucht, wenn er am Zug ist. **Nie** heißt: von hier aus nicht zu erzwingen. Die Tabelle wird live gerechnet. "
        "Woher die Zahlen kommen, zeigt die Demo „Vom Fang aus rückwärts“."
    )
    st.dataframe(ev.stellungen_tabelle(loesung), hide_index=True, width="stretch")
    fangbar, alle = werte.fangbar
    st.caption(f"Spalten: Station des Flüchtigen. Fangbar sind {fangbar} von {alle} Stellungen mit dem Jäger am Zug und dem Flüchtigen auf einer anderen Station.")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/fangen-rundweg-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist der Stadtplan als Graph; gesucht ist die Fangzeit für jede Stellung und die kleinste Fangzeit über alle Startstationen des Jägers.

| Symbol | Bedeutung |
|---|---|
| $N[v]$ | die Station $v$ und alle Stationen, die eine Strecke mit ihr verbindet |
| $c$, $r$ | Station des Jägers, Station des Flüchtigen |
| $T(c, r)$ | Runden bis zum Fang bei bestem Spiel, Jäger am Zug; $\infty$ heißt nicht zu erzwingen |
| $T^\ast$ | Fangzeit beim besten Start |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/fangen-rundweg-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Gleichung.** $T(c, c) = 0$, und für $c \neq r$

$$T(c, r) = \min_{c' \in N[c]} \begin{cases} 1 & \text{falls } c' = r \\ 1 + \max_{r' \in N[r] \setminus \{c'\}} T(c', r') & \text{sonst} \end{cases}$$

Gesucht ist die kleinste Lösung (die Rechnung baut sie Runde für Runde auf). Die Fangzeit ist $T^\ast = \min_c \max_{r \neq c} T(c, r)$.

**Auf einem Baum reicht ein Jäger.** Er geht in jeder Runde einen Schritt auf den Flüchtigen zu. Der Flüchtige kommt an ihm nicht vorbei, bleibt also in dem Ast hinter der Station, auf die der
Jäger zuläuft, und dieser Ast wird mit jedem Schritt kürzer. Der Jäger entfernt sich dabei in jeder Runde um eine Strecke von seiner Startstation $s$, immer in Richtung einer Station im Ast; nach
so vielen Runden, wie die weiteste Station von $s$ entfernt ist, ist der Fang darum spätestens gefallen. Schneller geht es nicht: Der Flüchtige kann gleich an dieser Station beginnen und bleiben.

**Baum plus eine Strecke mit einem Rundweg aus mindestens vier Stationen: ein Jäger reicht nie.** Der Flüchtige verlässt den Rundweg nicht. Steht der Jäger in einem Ast, der am Rundweg hängt,
behandelt der Flüchtige ihn so, als stünde er an der Station des Rundwegs, an der der Ast hängt: Ein Schritt des Jägers ist dann höchstens ein Schritt dieses Bildes auf dem Rundweg. Der Flüchtige beginnt
mindestens zwei Stationen von diesem Bild entfernt (auf einem Rundweg ab vier Stationen geht das) und stellt diesen Abstand nach jedem Jägerzug wieder her: Das Bild steht dann höchstens neben ihm,
und die Nachbarstation auf der anderen Seite ist wieder mindestens zwei Stationen entfernt. Weil das Bild nach einem Jägerzug nie auf seiner Station steht, trifft der Jäger ihn nicht.

**Regeln nach** J. Petr, J. Portier und L. Versteegen, *A faster algorithm for Cops and Robbers*, arXiv:2112.07449, Abschnitt 1 (dort wird das Spiel Nowakowski und Winkler sowie Quilliot zugeschrieben).
"""
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Fangen und Entkommen: Jäger gegen Flüchtigen](https://sebastianhanisch.net/konzepte-fangen.html)."
)
