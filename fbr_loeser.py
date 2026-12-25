"""Löser des sichtbaren Fangspiels (klassisches „Cops and Robbers“) für 1 oder mehr Jäger. Nur Standardbibliothek und das Netzmodul.

Regel: Die Jäger wählen ihre Stationen, dann der Flüchtige seine; beide sehen sich von Anfang an. Je Runde ziehen erst alle Jäger (jeder höchstens eine Strecke,
Stehenbleiben erlaubt), dann der Flüchtige (höchstens eine Strecke, nie auf einen Jäger). Gefangen ist er, wenn ein Jäger auf seine Station zieht.

`rang(jaeger, r)`: kleinste Zahl Runden, mit der die Jäger von dieser Stellung aus (Jäger am Zug) den Fang erzwingen; 0, wenn schon ein Jäger auf r steht;
None, wenn sie ihn nicht erzwingen können. Berechnet rückwärts als kleinster Fixpunkt: In Runde t kommen die Stellungen dazu, von denen ein Jägerzug zum Fang
führt oder zu einer Lage, in der jede Antwort des Flüchtigen schon in höchstens t-1 Runden gewonnen ist. Zustände als Bitmaske je Jägerstellung."""

from itertools import combinations_with_replacement, product

from fbr_netz import abstaende, nachbarmasken, nachbarn


class Loesung:
    """Die vollständige Rechnung für `netz` mit `k` Jägern. `jaeger` ist immer ein aufsteigend sortiertes Tupel der Länge k."""

    def __init__(self, netz, k=1):
        if k < 1:
            raise ValueError("Es braucht mindestens einen Jäger")
        self.netz, self.k, self.n = netz, k, netz[0]
        self.nb = nachbarn(netz)
        self.masken = nachbarmasken(netz)
        self.abstand = abstaende(netz)
        self.stellungen = list(combinations_with_replacement(range(self.n), k))
        self.folge = {c: sorted({tuple(sorted(p)) for p in product(*(self.nb[j] for j in c))}) for c in self.stellungen}
        self._besetzt = {c: sum(1 << j for j in set(c)) for c in self.stellungen}
        self._rang = self._rechne()

    def _rechne(self):
        n, besetzt = self.n, self._besetzt
        gewonnen = dict(besetzt)                            # Runde 0: der Flüchtige steht schon unter einem Jäger
        rang = {c: [0 if besetzt[c] >> r & 1 else None for r in range(n)] for c in self.stellungen}
        runde = 0
        while True:
            runde += 1
            gut = {}                                        # je Jägerstellung nach dem Zug: Flüchtlingsstationen, die damit gewonnen sind
            for c in self.stellungen:
                maske = besetzt[c]
                for r in range(n):
                    if not (self.masken[r] & ~besetzt[c]) & ~gewonnen[c]:   # jede Antwort schon gewonnen (oder keine möglich)
                        maske |= 1 << r
                gut[c] = maske
            neu = {}
            for c in self.stellungen:
                maske = gewonnen[c]
                for ziel in self.folge[c]:
                    maske |= gut[ziel]
                neu[c] = maske
            if neu == gewonnen:
                return rang
            for c in self.stellungen:
                dazu = neu[c] & ~gewonnen[c]
                for r in range(n):
                    if dazu >> r & 1:
                        rang[c][r] = runde
            gewonnen = neu

    def rang(self, jaeger, r):
        return self._rang[tuple(sorted(jaeger))][r]

    def freie(self, jaeger):
        return [r for r in range(self.n) if r not in jaeger]

    def fang_ab_start(self, jaeger):
        """Runden, die die Jäger von diesen Startstationen aus brauchen, wenn der Flüchtige danach seine Station bestmöglich wählt (None: nie sicher)."""
        werte = [self.rang(jaeger, r) for r in self.freie(jaeger)]
        if not werte:
            return 0                                        # keine freie Station: der Flüchtige kann gar nicht anfangen
        return None if None in werte else max(werte)

    def bester_start(self):
        """(Stellung, Runden) mit der kleinsten Fangzeit, bei Gleichstand die kleinste Stellung; (None, None), wenn es keinen sicheren Start gibt."""
        sichere = [(t, c) for c in self.stellungen if (t := self.fang_ab_start(c)) is not None]
        if not sichere:
            return None, None
        t, c = min(sichere)
        return c, t

    def gewinnstarts(self):
        """Zahl der Startstellungen, von denen aus der Fang gegen den besten Flüchtigen zu erzwingen ist."""
        return sum(self.fang_ab_start(c) is not None for c in self.stellungen)

    def fangbare_stellungen(self):
        """(Zahl der Stellungen mit Jäger am Zug und Flüchtigem auf freier Station, in denen der Fang erzwingbar ist, Zahl aller solchen Stellungen)."""
        alle = [(c, r) for c in self.stellungen for r in self.freie(c)]
        return sum(self.rang(c, r) is not None for c, r in alle), len(alle)

    # --- Entscheidungen beider Seiten (Gleichstandsregeln) -------------------------------------------------------------------------------

    def _nah(self, jaeger, r):
        """Abstände der Jäger zu r, der kleinste zuerst."""
        return tuple(sorted(self.abstand[j][r] for j in jaeger))

    def _schlechtigkeit(self, jaeger, r):
        """Ordnung des Flüchtigen: nie fangbar zuerst, dann der größte Rang, dann der größte Abstand zum Jäger, dann die kleinste Nummer."""
        rang = self.rang(jaeger, r)
        return (0, 0) if rang is None else (1, -rang), tuple(-d for d in self._nah(jaeger, r)), r

    def fluechtiger_zug(self, jaeger, r):
        """Antwort des Flüchtigen, nachdem die Jäger auf `jaeger` gezogen sind; None, wenn er nirgends hinkann."""
        wahl = [q for q in self.nb[r] if q not in jaeger]
        return min(wahl, key=lambda q: self._schlechtigkeit(jaeger, q)) if wahl else None

    def fluechtiger_start(self, jaeger):
        wahl = self.freie(jaeger)
        return min(wahl, key=lambda q: self._schlechtigkeit(jaeger, q)) if wahl else None

    def schlimmster_rang(self, ziel, r):
        """Schlimmster Rang nach dem Jägerzug auf `ziel` (0: Fang sofort; None: der Flüchtige hat eine sichere Antwort)."""
        if r in ziel:
            return 0
        werte = [self.rang(ziel, q) for q in self.nb[r] if q not in ziel]
        if not werte:
            return 0
        return None if None in werte else max(werte)

    def bester_zug(self, jaeger, r):
        """Kleinster schlimmster Rang, dann kleinster Abstand zum Flüchtigen, dann kleinste Stellung. Ohne sicheren Zug läuft der Jäger damit auf ihn zu."""
        def schluessel(ziel):
            rang = self.schlimmster_rang(ziel, r)
            return (1, 0) if rang is None else (0, rang), self._nah(ziel, r), ziel

        return min(self.folge[tuple(sorted(jaeger))], key=schluessel)


def jaegerzahl(netz, k_max=4):
    """(Zahl der Jäger, Runden, Startstellung) der kleinsten Jägerzahl, die den Fang erzwingt; (None, None, None), wenn auch k_max nicht reicht."""
    for k in range(1, k_max + 1):
        start, t = Loesung(netz, k).bester_start()
        if t is not None:
            return k, t, start
    return None, None, None
