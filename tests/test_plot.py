"""Stadtplan-Bild und PDF-Zeichnung: Formen, Farben, Beschriftungen, feste Achsen, auch die Fälle mehrerer Jäger, Verkehrsmittel und entfernter Stationen."""

import fbr_constants as C
import fbr_evaluation as ev
import fbr_netz as N
import fbr_pdf_export as P
import fbr_plot as V

NETZ = N.stadt(3, 4, 37)
POS = N.gitter_positionen(3, 4)


def spur(fig, name):
    return next(t for t in fig.data if t.name == name)


def texte(fig):
    return [a.text for a in fig.layout.annotations if a.text]


def test_shapes_and_colours_never_only_colour():
    fig = V.stadtplan(NETZ, POS, jaeger=(4,), fluechtiger=7, moeglich=(6, 7))
    assert spur(fig, "Jäger").marker.symbol == "square" and spur(fig, "Jäger").marker.color == V.FARBE_JAEGER
    assert spur(fig, "Flüchtiger").marker.symbol == "circle" and spur(fig, "Flüchtiger").marker.color == V.FARBE_FLUECHTIGER
    assert list(spur(fig, "Mögliche Standorte").x) == [2, 3]
    assert texte(fig) == ["Jäger", "Flüchtiger"]
    assert len(spur(fig, "Station").x) == 12 and list(spur(fig, "Station").text) == [str(i) for i in range(12)]


def test_fixed_axes_equal_scale_no_drag():
    fig = V.stadtplan(NETZ, POS)
    assert fig.layout.xaxis.fixedrange and fig.layout.yaxis.fixedrange
    assert fig.layout.yaxis.scaleanchor == "x" and fig.layout.yaxis.scaleratio == 1 and fig.layout.dragmode is False


def test_several_hunters_are_numbered_and_share_a_station():
    fig = V.stadtplan(NETZ, POS, jaeger=(0, 0, 5), fluechtiger=11)
    assert "J1 + J2" in texte(fig) and "J3" in texte(fig)


def test_caught_fugitive_is_smaller_and_labelled():
    fig = V.stadtplan(NETZ, POS, jaeger=(5,), fluechtiger=5)
    assert spur(fig, "Flüchtiger").marker.size < spur(fig, "Jäger").marker.size
    assert texte(fig) == ["Jäger fängt ihn"]


def test_marked_street_is_drawn_apart_from_the_others():
    fig = V.stadtplan(NETZ, POS, markiert=[C.ZUSATZ], markiert_name="Zusätzliche Strecke 2–6")
    marke = spur(fig, "Zusätzliche Strecke 2–6")
    assert marke.line.dash == "dashdot" and marke.line.color == V.FARBE_MARKIERT
    assert len(spur(fig, "Strecke").x) == 3 * (len(NETZ[1]) - 1)


def test_transport_types_removed_stations_arrows_and_labels():
    fig = V.stadtplan(NETZ, POS, art_namen=("Bus", "Bahn", "Fähre"), grau=(3,), pfeile=[(3, 2)], beschriftung={0: "2"})
    striche = {spur(fig, n).line.dash for n in ("Bus", "Bahn", "Fähre")}
    assert striche == {"solid", "dash", "dot"}
    assert len(spur(fig, "Station").x) == 11 and list(spur(fig, "Entfernte Station").text) == ["3"]
    assert "2" in texte(fig)
    assert any(a.showarrow for a in fig.layout.annotations)


def test_empty_city_plan_and_single_station_draw():
    V.stadtplan((1, []), [(0, 0)], jaeger=(0,))
    V.stadtplan(ev.netz_fuer("ohne"), ev.positionen())


def test_pdf_report_with_map_table_and_all_cases():
    daten = P.bericht("Titel – „Ü“ →", zeilen=[("a", 1)], legende="Legende",
                      plan=dict(netz=NETZ, positionen=POS, jaeger=(0, 0), fluechtiger=0, moeglich=(1,), markiert=[C.ZUSATZ], art_namen=("a", "b", "c")),
                      verdikte=["**Ja** ≤ 3"], tabellen=[("T", ["x", "y"], [["1", "2"]])], fussnote="Fuß")
    assert daten[:5] == b"%PDF-" and len(daten) > 2000
    assert P.latin1("**a** – → ∞ ≤ „x“ 漢") == 'a - -> unendlich <= "x" ?'
    assert P._rgb("#1f6fd1") == (31, 111, 209) and P._rgb("rgba(242,142,43,0.30)") == (242, 142, 43)
