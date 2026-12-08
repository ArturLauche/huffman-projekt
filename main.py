import argparse
import heapq
import json
from itertools import count
from pathlib import Path


class Knoten:
    def __init__(self, zeichen=None, links=None, rechts=None):
        self.zeichen = zeichen
        self.links = links
        self.rechts = rechts


def _haeufigkeiten(text):
    anzahl = {}
    for zeichen in text:
        if zeichen in anzahl:
            anzahl[zeichen] += 1
        else:
            anzahl[zeichen] = 1
    return anzahl


def baum_bauen(anzahl):
    # Die laufende Nummer entscheidet bei gleicher Häufigkeit.
    nummer = count()
    heap = []
    for zeichen, gewicht in sorted(anzahl.items()):
        heapq.heappush(heap, (gewicht, next(nummer), Knoten(zeichen)))
    while len(heap) > 1:
        gewicht_links, _, links = heapq.heappop(heap)
        gewicht_rechts, _, rechts = heapq.heappop(heap)
        parent = Knoten(links=links, rechts=rechts)
        heapq.heappush(heap, (gewicht_links + gewicht_rechts, next(nummer), parent))
    return heap[0][2] if heap else None


def codetabelle(baum):
    codes = {}

    def besuchen(knoten, pfad):
        if knoten.zeichen is not None:
            codes[knoten.zeichen] = pfad or "0"
            return
        besuchen(knoten.links, pfad + "0")
        besuchen(knoten.rechts, pfad + "1")

    if baum is not None:
        besuchen(baum, "")
    return codes


def _baumdaten(knoten):
    if knoten is None:
        return None
    if knoten.zeichen is not None:
        return knoten.zeichen
    return [_baumdaten(knoten.links), _baumdaten(knoten.rechts)]


def _baum_laden(daten, gesehen):
    if isinstance(daten, str) and len(daten) == 1 and daten not in gesehen:
        gesehen.add(daten)
        return Knoten(daten)
    if isinstance(daten, list) and len(daten) == 2:
        links = _baum_laden(daten[0], gesehen)
        rechts = _baum_laden(daten[1], gesehen)
        return Knoten(links=links, rechts=rechts)
    raise ValueError("Ungültiger Huffman-Baum.")


def _dekodieren(bits, baum):
    if baum is None:
        if bits:
            raise ValueError("Bits ohne Huffman-Baum.")
        return ""
    if baum.zeichen is not None:
        if "1" in bits:
            raise ValueError("Ungültiger Code für ein einzelnes Zeichen.")
        return baum.zeichen * len(bits)

    zeichen = []
    knoten = baum
    for bit in bits:
        knoten = knoten.links if bit == "0" else knoten.rechts
        if knoten.zeichen is not None:
            zeichen.append(knoten.zeichen)
            knoten = baum
    if knoten is not baum:
        raise ValueError("Die Bitfolge endet mitten in einem Codewort.")
    return "".join(zeichen)


def komprimieren(text):
    baum = baum_bauen(_haeufigkeiten(text))
    codes = codetabelle(baum)
    bits = "".join(codes[zeichen] for zeichen in text)
    # Nur die letzte Gruppe wird bei Bedarf rechts mit Nullen gefüllt.
    nutzdaten = bytes(int(bits[i:i + 8].ljust(8, "0"), 2)
                     for i in range(0, len(bits), 8))
    baum_bytes = json.dumps(_baumdaten(baum), ensure_ascii=False,
                            separators=(",", ":")).encode("utf-8")
    # HUF1 | 4 Byte Baumgröße | 4 Byte Bitanzahl | Baum | gepackte Bits
    return (b"HUF1" + len(baum_bytes).to_bytes(4, "big")
            + len(bits).to_bytes(4, "big") + baum_bytes + nutzdaten)


def dekomprimieren(daten):
    if len(daten) < 12 or daten[:4] != b"HUF1":
        raise ValueError("Keine gültige HUF1-Datei.")
    baum_ende = 12 + int.from_bytes(daten[4:8], "big")
    bitanzahl = int.from_bytes(daten[8:12], "big")
    if baum_ende > len(daten) or len(daten) - baum_ende != (bitanzahl + 7) // 8:
        raise ValueError("Die Dateigröße passt nicht zum Huffman-Header.")
    baumdaten = json.loads(daten[12:baum_ende].decode("utf-8"))
    baum = None if baumdaten is None else _baum_laden(baumdaten, set())
    if (baum is None) != (bitanzahl == 0):
        raise ValueError("Baum und Bitanzahl passen nicht zusammen.")
    alle_bits = "".join(format(byte, "08b") for byte in daten[baum_ende:])
    if "1" in alle_bits[bitanzahl:]:
        raise ValueError("Ungültige Füllbits.")
    return _dekodieren(alle_bits[:bitanzahl], baum)


def main():
    parser = argparse.ArgumentParser(description="UTF-8-Text mit Huffman kodieren.")
    quelle = parser.add_mutually_exclusive_group()
    quelle.add_argument("-t", "--text", help="Text direkt eingeben")
    quelle.add_argument("-d", "--datei", type=Path, help="Quelldatei")
    parser.add_argument("-u", "--umkehren", action="store_true", help="Datei dekodieren")
    parser.add_argument("-s", "--speichern", type=Path, help="Datei für die Ausgabe")
    args = parser.parse_args()
    if args.umkehren and args.datei is None:
        parser.error("--umkehren benötigt --datei")
    if args.datei and args.speichern and args.datei.resolve() == args.speichern.resolve():
        parser.error("Quelle und Ausgabedatei müssen verschieden sein.")

    try:
        # Eingabe
        if args.umkehren:
            text = dekomprimieren(args.datei.read_bytes())
            if args.speichern:
                args.speichern.write_bytes(text.encode("utf-8"))
            else:
                print(text, end="")
            return
        if args.datei:
            text = args.datei.read_bytes().decode("utf-8")
        elif args.text is not None:
            text = args.text
        else:
            text = input("Text eingeben: ")

        # Verarbeitung
        daten = komprimieren(text)

        # Ausgabe
        if args.speichern:
            args.speichern.write_bytes(daten)
            print(f"Gespeichert: {args.speichern} ({len(daten)} Byte)")
        else:
            baum = baum_bauen(_haeufigkeiten(text))
            codes = codetabelle(baum)
            print("Häufigkeiten:", _haeufigkeiten(text))
            print("Codewörter:", codes)
            print("Kodiert:", "".join(codes[zeichen] for zeichen in text))
            print("Dekodiert:", dekomprimieren(daten))
    except (OSError, ValueError, RecursionError) as fehler:
        parser.exit(1, f"Fehler: {fehler}\n")


if __name__ == "__main__":
    main()
