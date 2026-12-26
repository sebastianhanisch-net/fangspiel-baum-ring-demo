# Ein Jäger reicht nicht immer – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-fangspiel-baum-ring-demo.streamlit.app/)**

Demo der Reihe „Fangen und Entkommen“ (Bereich Spieltheorie) auf der Website „Sebastian Hanisch – Operations Research und Machine Learning“. In einer erfundenen Stadt verfolgt ein **Jäger** einen **Flüchtigen** über einen
**Stadtplan** aus 12 Stationen; beide sehen einander die ganze Zeit. Das Spiel heißt in der Literatur *Cops and Robbers*. Man kann selbst jagen oder sich den besten Zug zeigen lassen.

## Kernfrage

Reicht ein Jäger, wenn er den Flüchtigen immer sieht?

Auf einem Stadtplan ohne Rundwege (ein Baum) fängt ein Jäger jeden Flüchtigen, schon indem er in jeder Runde einen Schritt auf ihn zugeht. Kommt **eine** Strecke dazu, die einen Rundweg aus mindestens vier Stationen schließt,
kann ein Jäger den Fang nicht mehr erzwingen. Der zweite Satz gilt für Baum plus eine Strecke, nicht für beliebige Netze mit Rundwegen.

## Modell

* Stationen und Strecken (ein Netz); Stadtplan auf einem Raster von 3 mal 4 Stationen.
* Der Jäger wählt seine Station, **dann** der Flüchtige seine. Beide sehen sich von Anfang an.
* Je Runde zieht erst der Jäger, dann der Flüchtige, jeder höchstens eine Strecke; Stehenbleiben ist erlaubt. Der Flüchtige geht nie auf den Jäger.
* Gefangen ist er, wenn der Jäger auf seine Station zieht. „Fangzeit“ ist die kleinste Rundenzahl, in der der Jäger den Fang erzwingt; der Flüchtige spielt dabei bestmöglich.

Der Beispielplan ist aus dem Zufalls-Seed 37 erzeugt. Die Fassung **ohne Rundweg** ist sein Spannbaum (11 Strecken), die Fassung **mit einer Strecke mehr** bekommt die Strecke 2–6 aus demselben Plan dazu; sie schließt den Rundweg über die
Stationen 1, 2, 6 und 5. Gleichungen und Beweisideen stehen im 📐-Expander der App.

## Methodik

* **Rückwärtsrechnung** über alle Stellungen (`fbr_loeser.py`): 144 Stellungen bei einem Jäger, 936 bei zwei Jägern auf 12 Stationen. Live, ohne Vorberechnung.
* **Flüchtiger:** wählt Station bzw. Zug mit dem größten Rang (nie fangbar zuerst), bei Gleichstand den größten Abstand zum Jäger, dann die kleinste Nummer.
* **„Besten Zug machen“:** kleinster schlimmster Rang, dann kleinster Abstand zum Flüchtigen, dann kleinste Nummer.
* **Regeln des Spiels** nach J. Petr, J. Portier und L. Versteegen, *A faster algorithm for Cops and Robbers*, arXiv:2112.07449, Abschnitt 1 (dort wird das Spiel Nowakowski und Winkler sowie Quilliot zugeschrieben).

## Befunde (gemessen, keine Behauptungen)

| Frage | Befund | Test (`tests/test_claims.py`, exakt) |
|---|---|---|
| Stadtplan ohne Rundweg, ein Jäger | Fang erzwingbar von allen 12 Startstationen; am schnellsten von Station 4 in 4 Runden | `test_the_two_plans_of_the_demo` |
| Fangzeit je Startstation 0 bis 11 | 7, 6, 7, 8, 4, 5, 6, 7, 5, 6, 7, 8 Runden: jeweils der Abstand zur weitesten Station | `test_catch_time_per_start_on_the_tree_is_the_distance_to_the_farthest_station` |
| Dieselben Stationen mit Strecke 2–6, ein Jäger | Von 0 von 12 Startstationen ist der Fang erzwingbar | `test_the_two_plans_of_the_demo` |
| Und trotzdem: einzelne Stellungen | 78 von 132 Stellungen (Jäger am Zug, Flüchtiger auf anderer Station) sind fangbar; der Flüchtige muss richtig wählen | `test_the_two_plans_of_the_demo` |
| Mit Strecke 2–6, zwei Jäger | Fang in 3 Runden beim besten Start | `test_the_two_plans_of_the_demo` |
| Die andere weitere Strecke des Plans (0–4) statt 2–6 | Dieselben Zahlen | `test_the_two_additional_streets_of_the_plan_give_the_same_numbers` |
| Spielregel: immer auf ihn zu (Baum, alle 12 Starts) | Fang in genau der Fangzeit, das Gebiet wird jede Runde kleiner | `test_following_the_fugitive_catches_on_the_tree_and_the_territory_shrinks` |
| 1000 zufällige Jägerfolgen zu je 100 Runden (Plan mit Strecke 2–6) | 0-mal gefangen (folgt aus der Rechnung, prüft die Spielregel der App) | `test_a_thousand_random_hunter_walks_never_catch_on_the_ring_plan` |
| Alle 94 Bäume mit 2 bis 9 Stationen (bis auf Umnummerierung) | Fangzeit ab Start = Abstand zur weitesten Station; „immer einen Schritt auf ihn zu“ ist in allen 5406 Stellungen mit freiem Flüchtigen nie langsamer als das Beste | `test_all_trees_one_hunter_following_is_never_slower` |
| Baum plus eine Strecke, die ein Dreieck schließt | Ein Jäger reicht in 915 von 915 Paaren aus Baum und neuer Strecke | `test_one_street_more_triangle_or_longer_ring` |
| Baum plus eine Strecke, Rundweg aus mindestens vier Stationen | Ein Jäger reicht in keinem von 1134 solchen Paaren | `test_one_street_more_triangle_or_longer_ring` |
| 40 Stadtpläne (Zufalls-Seed 1 bis 40) | Spannbaum: ein Jäger, beim besten Start 3 bis 6 Runden. Spannbaum plus eine weitere Gitterstrecke: 240 von 240 nicht mit einem Jäger | `test_forty_city_plans_tree_one_hunter_one_more_street_not` |

Dass ein Jäger auf jedem Baum reicht und auf jedem „Baum plus eine Strecke mit Rundweg ab vier Stationen“ nicht, ist zusätzlich von Hand begründet (📐-Expander der App).

## Ehrliche Grenzen

* Ein kleiner erfundener Plan mit 12 Stationen. „Ein Rundweg mehr, und einer reicht nicht“ ist nur für Baum plus eine Strecke mit einem Rundweg aus mindestens vier Stationen begründet, nicht für beliebige Netze mit Rundwegen.
* Der Flüchtige spielt bestmöglich. Ein echter Mensch macht Fehler und kann dann auch auf dem Rundweg gefangen werden.
* Der Jäger sieht den Flüchtigen die ganze Zeit. Ohne Sicht gelten diese Zahlen nicht (darum geht es in der Demo „Das Netz räumen“).
* Gezogen wird über Knöpfe, nicht per Klick ins Bild.

## Verifikation

105 Tests (`pytest tests`):

* **Kern:** Handrechnung an einem Baum mit 5 Stationen (bester Start 1 oder 2, zwei Runden; mit Zusatzstrecke 2–4 reicht ein Jäger weiter, mit 0–3 nicht), Ring mit 4 Stationen, Netzhilfen, Gleichstandsregeln, Randfälle (eine und zwei Stationen, getrenntes Netz, Fang im Startmoment).
* **Orakel:** `tests/test_oracle_fangspiel_baum_ring.py` rechnet die Tabelle noch einmal als Vorwärtssuche mit Rundenzähler (geordnete Jäger, ohne Bitmasken): alle Bäume bis 7 Stationen, Ringe 4 bis 8, die beiden Pläne der Demo und Zufallsnetze mit einem und zwei Jägern.
* **Zahlen:** die Messzahlen dieser Seite und der App rechnet `tests/test_claims.py` neu.
* **Oberfläche:** AppTest (jeder Schnellstart-Knopf, beide Regler an beiden Grenzen, Permalink, Jagd über die Knöpfe, PDF), Layout, Footer, Laufzeit-Importe, Bild und PDF.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `fbr_netz.py` | Netze: Gitter, Stadtplan-Erzeuger, Nachbarn, Abstände, erreichbare Stationen |
| `fbr_rng.py` | SplitMix64 (einzige Zufallsquelle) |
| `fbr_loeser.py` | Rückwärtsrechnung für ein bis mehrere Jäger, Entscheidungen beider Seiten |
| `fbr_spiel.py` | Gespielte Partie, Gebiet des Flüchtigen |
| `fbr_plot.py` | Stadtplan-Bild (Plotly, Achsen fest) |
| `fbr_pdf_export.py` | PDF-Bericht mit gezeichnetem Stadtplan (fpdf2) |
| `fbr_evaluation.py` | Die zwei Pläne, Kennzahlen, Tabellen, Verdikte |
| `fbr_presets.py` | Permalink, Schnellstart, Zustand der Partie |
| `fbr_constants.py` | Beispielplan, Reglergrenzen, Schnellstart-Werte |
| `fbr_layout.py` | Fester Kopf (Stylesheet) |
| `modul_frisch.py` | Geänderte Hilfsmodule nach einem Update neu laden |
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Lauf |
| `.streamlit/config.toml` | Streamlit-Einstellungen |
| `requirements.txt` / `requirements-dev.txt` | Laufzeit / zusätzlich pytest und networkx |
| `tests/` | siehe oben |

## Bewusst nicht umgesetzt

* Keine Klicks ins Diagramm; gezogen wird über Knöpfe.
* Kein Netz-Editor und keine weiteren Netze: die Demo stellt genau einen Unterschied gegenüber (eine Strecke mehr).
* Wie viele Jäger ein beliebiges Netz braucht (Demo „Mehrere Jäger“) und wie man rückwärts rechnet (Demo „Vom Fang aus rückwärts“) sind Themen eigener Demos.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Fangen und Entkommen: Jäger gegen Flüchtigen](https://sebastianhanisch.net/konzepte-fangen.html).
