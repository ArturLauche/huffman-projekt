"""Vergleicht die Bytegrößen von Huffman, LZW und einer Ein-Byte-Kodierung."""

import argparse
import random
import string
from pathlib import Path

import huffman
import lzw


BEISPIEL_TEXT = """Am fruehen Samstagmorgen liegt noch Nebel über dem kleinen See.
Auf dem Wasser zeichnet ein Entenpaar zwei schmale Linien.
Der Wind ist so schwach, dass die Äste der alten Weide kaum zittern.
"""


def testdaten() -> dict[str, str]:
    """Erstellt reproduzierbare Texte für verschiedene Zeichenverteilungen."""
    alphabet = string.ascii_lowercase + "012345"
    zufall = random.Random(42)
    return {
        "Gleichmäßig": alphabet * 128,
        "Stark ungleich": "a" * 3840 + alphabet * 8,
        "Deutscher Text": BEISPIEL_TEXT,
        "Zufall (Seed 42)": "".join(zufall.choices(alphabet, k=4096)),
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
    """Liest Text, Datei oder standardmäßig Faust I und startet den Vergleich."""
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
        faust_datei = Path(__file__).with_name("Faust_I_.txt")
        text = faust_datei.read_text(encoding="latin-1")
        vergleichen({"Faust I": text})


if __name__ == "__main__":
    main()