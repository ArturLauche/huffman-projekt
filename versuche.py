"""Vergleicht Huffman-Dateigrößen anhand reproduzierbarer Beispieldatensätze."""

import random
import string
from pathlib import Path
from tempfile import TemporaryDirectory

from huffman import komprimieren, dekomprimieren



BEISPIEL_TEXT = """Am frühen Samstagmorgen liegt noch Nebel über dem kleinen See. Auf dem Wasser zeichnet ein Entenpaar zwei schmale Linien. Der Wind ist so schwach, dass die Äste der alten Weide kaum zittern. Erst als jemand das Tor zur Uferwiese öffnet, fliegt ein Schwarm Spatzen aus dem Gebüsch. Hinter den Bäumen wird der Himmel allmählich heller, und am anderen Ufer schaltet ein Fischer seine Lampe aus.

Vom See führt ein schmaler Weg ins Dorf. An der ersten Kreuzung duftet es nach frischem Brot, obwohl der Bäcker den Laden noch nicht geöffnet hat. Eine Frau stellt leere Kisten vor die Tür und begrüßt den Nachbarn, der mit seinem Fahrrad vorbeikommt. Sie besprechen das Fest am Nachmittag: Auf dem Platz sollen lange Tische stehen, und für den Fall, dass es regnet, bleibt die Turnhalle geöffnet.

In der Schule probt eine kleine Gruppe für ihren Auftritt. Zwei Schüler stimmen ihre Gitarren, während die anderen die Stühle zurechtrücken. Nicht jede Stelle gelingt beim ersten Versuch. An einer schwierigen Stelle spielen alle langsamer, bis sie sich auf denselben Rhythmus einigen. Als das Stück schließlich zusammenpasst, lachen sie und beginnen von vorn, diesmal ohne Unterbrechung.

Gegen Mittag weicht der Nebel. Die ersten Gäste bleiben an den Ständen stehen, schauen sich Bücher an oder kaufen ein Stück Kuchen. Kinder suchen nach einem freien Platz zum Spielen. Auf einer Bank sitzen drei ältere Männer, die sich an frühere Feste erinnern. Einer erzählt, dass die Brücke früher jeden Winter gesperrt war, weil Eis und Hochwasser das Holz beschädigten. Heute ist sie neu, aber der schmale Fußweg sieht fast noch genauso aus wie damals.

Als es dunkel wird, hängen bunte Lichter über dem Platz. Die Musik aus der Schule ist verstummt, doch die meisten Besucher bleiben noch eine Weile. Sie sprechen über Kleinigkeiten, tauschen Telefonnummern aus und helfen beim Aufräumen. Auf dem Rückweg ist der See nur noch als dunkle Fläche zwischen den Bäumen zu erkennen. Jetzt ist Wind aufgekommen, und das Wasser schlägt leise gegen die Steine am Ufer.
"""


def testdaten():
    """Liefert Texte mit gleichmäßiger, ungleicher, natürlicher und zufälliger Verteilung."""
    alphabet = string.ascii_lowercase + "012345"
    zufall = random.Random(42)
    return {
        "Gleichmäßig": alphabet * 128,
        "Stark ungleich": "a" * 3840 + alphabet * 8,
        "Deutscher Text": BEISPIEL_TEXT,
        "Zufall (Seed 42)": "".join(zufall.choices(alphabet, k=4096)),
    }


def vergleichen():
    """Komprimiert und dekomprimiert die Beispieldaten und zeigt Größenkennzahlen."""
    print(f"{'Datensatz':<20} {'Original':>8} {'Baum+Kopf':>10} "
          f"{'Nutzdaten':>9} {'Datei':>8} {'Rate':>8} {'Ersparnis':>10}")
    with TemporaryDirectory() as ordner:
        for i, (name, text) in enumerate(testdaten().items()):
            original = Path(ordner) / f"{i}.txt"
            archiv = Path(ordner) / f"{i}.huf"
            original.write_bytes(text.encode("utf-8"))
            archiv.write_bytes(komprimieren(text))

            daten = archiv.read_bytes()
            if dekomprimieren(daten).encode("utf-8") != original.read_bytes():
                raise RuntimeError(f"Beim Dekodieren gingen Daten verloren: {name}")
            groesse = original.stat().st_size
            datei = archiv.stat().st_size
            meta = 12 + int.from_bytes(daten[4:8], "big")
            rate = datei / groesse
            print(f"{name:<20} {groesse:>8} {meta:>10} {datei - meta:>9} "
                  f"{datei:>8} {rate:>8.1%} {1 - rate:>10.1%}")


if __name__ == "__main__":
    vergleichen()
