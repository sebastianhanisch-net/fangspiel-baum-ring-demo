"""Netze: Stadtpläne aus Stationen und Strecken. Nur Standardbibliothek und der eigene Zufallsgenerator.

Ein Netz ist (n, strecken) mit strecken = sortierte Liste von (u, v, art), u < v; die Stationen heißen 0 bis n-1, `art` ist die Nummer des Verkehrsmittels.
Alle Ergebnisse sind Listen oder Tupel in fester Reihenfolge (nie Reihenfolgen aus set oder dict)."""

from fbr_rng import SplitMix64


def netz_aus(n, paare, art=0):
    """Netz aus Stationenpaaren; die Paare werden geordnet und sortiert, alle mit derselben Art."""
    return n, sorted((min(u, v), max(u, v), art) for u, v in paare)


def pfad(n):
    return netz_aus(n, [(i, i + 1) for i in range(n - 1)])


def ring(n):
    return netz_aus(n, [(i, (i + 1) % n) for i in range(n)])


def stern(n):
    """Station 0 in der Mitte, n-1 Strecken nach außen."""
    return netz_aus(n, [(0, i) for i in range(1, n)])


def gitter(zeilen, spalten):
    paare = []
    for z in range(zeilen):
        for s in range(spalten):
            v = z * spalten + s
            if s + 1 < spalten:
                paare.append((v, v + 1))
            if z + 1 < zeilen:
                paare.append((v, v + spalten))
    return netz_aus(zeilen * spalten, paare)


def stadt_teile(zeilen, spalten, seed, p_extra=0.45, arten=3):
    """Zufälliger Stadtplan auf dem Gitter, getrennt nach (n, Spannbaum, weitere Strecken).

    Die Gitterstrecken werden gemischt (Fisher-Yates); eine Strecke, die zwei noch getrennte Teile verbindet, gehört zum Spannbaum, jede andere kommt mit
    Wahrscheinlichkeit p_extra hinzu. Jede Strecke bekommt eine von `arten` Verkehrsmittel-Arten."""
    zufall = SplitMix64(seed)
    n, alle = gitter(zeilen, spalten)
    rest = list(alle)
    for i in range(len(rest) - 1, 0, -1):
        j = zufall.below(i + 1)
        rest[i], rest[j] = rest[j], rest[i]
    wurzel = list(range(n))

    def finde(x):
        while wurzel[x] != x:
            wurzel[x] = wurzel[wurzel[x]]
            x = wurzel[x]
        return x

    baum, weitere = [], []
    for u, v, _ in rest:
        a, b = finde(u), finde(v)
        if a != b:
            wurzel[a] = b
            baum.append((u, v, zufall.below(arten)))
        elif zufall.uniform() < p_extra:
            weitere.append((u, v, zufall.below(arten)))
    return n, sorted(baum), sorted(weitere)


def stadt(zeilen, spalten, seed, p_extra=0.45, arten=3):
    """Der ganze Stadtplan: Spannbaum und weitere Strecken zusammen."""
    n, baum, weitere = stadt_teile(zeilen, spalten, seed, p_extra, arten)
    return n, sorted(baum + weitere)


def gitter_positionen(zeilen, spalten):
    """Koordinaten fürs Bild, Zeile 0 oben. Nur zum Zeichnen: nichts rechnet damit."""
    return [(s, -z) for z in range(zeilen) for s in range(spalten)]


def nachbarn(netz):
    """Abgeschlossene Nachbarschaft je Station (mit der Station selbst: Stehenbleiben ist erlaubt), aufsteigend."""
    n, strecken = netz
    listen = [[v] for v in range(n)]
    for u, v, _ in strecken:
        listen[u].append(v)
        listen[v].append(u)
    return [sorted(set(x)) for x in listen]


def nachbarmasken(netz, offen=False, art=None):
    """Bitmaske der Nachbarn je Station; abgeschlossen (mit der Station selbst), wenn offen=False; mit `art` nur die Strecken dieser Art."""
    n, strecken = netz
    masken = [0 if offen else 1 << v for v in range(n)]
    for u, v, a in strecken:
        if art is None or a == art:
            masken[u] |= 1 << v
            masken[v] |= 1 << u
    return masken


def abstaende(netz):
    """Matrix der kürzesten Wege in Strecken (Breitensuche); None, wenn nicht erreichbar."""
    n = netz[0]
    nb = nachbarn(netz)
    d = [[None] * n for _ in range(n)]
    for s in range(n):
        d[s][s] = 0
        rand = [s]
        while rand:
            neu = []
            for u in rand:
                for v in nb[u]:
                    if d[s][v] is None:
                        d[s][v] = d[s][u] + 1
                        neu.append(v)
            rand = neu
    return d


def komponente(netz, start, gesperrt=()):
    """Alle Stationen, die man von `start` erreicht, ohne eine gesperrte Station zu betreten (aufsteigend); leer, wenn `start` selbst gesperrt ist."""
    zu = set(gesperrt)
    if start in zu:
        return ()
    nb = nachbarn(netz)
    gesehen, offen = {start}, [start]
    while offen:
        for w in nb[offen.pop()]:
            if w not in gesehen and w not in zu:
                gesehen.add(w)
                offen.append(w)
    return tuple(sorted(gesehen))
