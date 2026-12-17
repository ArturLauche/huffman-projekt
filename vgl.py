"""Vergleicht die Bytegrößen von Huffman, LZW und einer Ein-Byte-Kodierung."""

import argparse
from pathlib import Path
import string
import huffman
import lzw
import random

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
    with open("Faust_I_.txt", "r", encoding="latin-1") as f:
        faust = f.read()
    with open("Grundgesetz.txt", "r", encoding="latin-1") as f:
        grundgesetz = f.read()
    return {
        "Gleichmäßig": alphabet * 128,
        "Stark ungleich": "a" * 3840 + alphabet * 8,
        "Deutscher Text": BEISPIEL_TEXT,
        "Zufall": "".join(zufall.choices(alphabet, k=4096)),
        "Faust_I_.txt": faust,
        "Grundgesetz.txt": grundgesetz,
    }

def vergleichen(daten: dict[str, str] | None = None) -> None:
    """Gibt Dateigrößen aus und prüft den verlustfreien Rundlauf beider Verfahren."""
    daten = testdaten() if daten is None else daten
    print(f"{'Datensatz':<20} {'ASCII':>9} {'Huffman':>9} "
          f"{'LZW':>9} {'Besser':>8}")

    for name, text in daten.items():
        ascii_groesse = len(lzw.str_zu_bytes(text))
        huffman_daten = huffman.komprimieren(text)
        lzw_daten = lzw.komprimieren(text)

        if huffman.dekomprimieren(huffman_daten) != text:
            raise RuntimeError(f"Huffman-Rundlauf ist fehlgeschlagen: {name}")
        if lzw.dekomprimieren(lzw_daten) != text:
            raise RuntimeError(f"LZW-Rundlauf ist fehlgeschlagen: {name}")

        huffman_groesse = len(huffman_daten)
        lzw_groesse = len(lzw_daten)
        groessen = {
            "ASCII": ascii_groesse,
            "Huffman": huffman_groesse,
            "LZW": lzw_groesse,
        }
        kleinster_wert = min(groessen.values())
        beste = [algorithmus for algorithmus, groesse in groessen.items()
                 if groesse == kleinster_wert]
        besser = ", ".join(beste)
        print(f"{name:<20} {ascii_groesse:>9} "
              f"{huffman_groesse:>9} {lzw_groesse:>9} {besser:>8}")


def main() -> None:
    """Liest Text, Datei oder standardmäßig die Beispieldatensätze."""
    parser = argparse.ArgumentParser(
        description="Vergleicht die Huffman- und LZW-Kompression.",
    )
    quelle = parser.add_mutually_exclusive_group()
    quelle.add_argument("-t", "--text", help="Zu vergleichenden Text")
    quelle.add_argument("-d", "--datei", type=Path, help="Textdatei")
    argumente = parser.parse_args()

    if argumente.datei:
        daten = argumente.datei.read_bytes()
        try:
            text = daten.decode("utf-8")
        except UnicodeDecodeError:
            text = daten.decode("latin-1")
        vergleichen({"Datei": text})
    elif argumente.text is not None:
        vergleichen({"Text": argumente.text})
    else:
        vergleichen(testdaten())


if __name__ == "__main__":
    main()