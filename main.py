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
    anzahl = {} # Zählt die Häufigkeit jedes Zeichens im Text
    for zeichen in text:
        if zeichen in anzahl: # Wenn das Zeichen bereits in der Zählung ist
            anzahl[zeichen] += 1 
        else:
            anzahl[zeichen] = 1
    return anzahl


def baum_bauen(anzahl): 
    nummer = count()
    heap = []
    for zeichen, gewicht in sorted(anzahl.items()): # Sortiert die Zeichen nach Gewicht und fügt sie in den Heap ein
        heapq.heappush(heap, (gewicht, next(nummer), Knoten(zeichen)))
    while len(heap) > 1: # Solange mehr als ein Knoten im Heap ist, werden die beiden Knoten mit dem kleinsten Gewicht zusammengeführt
        gewicht_links, _, links = heapq.heappop(heap)
        gewicht_rechts, _, rechts = heapq.heappop(heap)
        parent = Knoten(links=links, rechts=rechts)
        heapq.heappush(heap, (gewicht_links + gewicht_rechts, next(nummer), parent)) # Der neue Knoten wird wieder in den Heap eingefügt
    return heap[0][2] if heap else None


def codetabelle(baum):
    codes = {}

    def besuchen(knoten, pfad):
        if knoten.zeichen is not None: # Wenn der Knoten ein Blatt ist, wird der Pfad als Code für das Zeichen gespeichert
            codes[knoten.zeichen] = pfad or "0"
            return
        besuchen(knoten.links, pfad + "0")
        besuchen(knoten.rechts, pfad + "1")

    if baum is not None: # Wenn der Baum nicht leer ist, wird die rekursive Funktion besuchen aufgerufen, um die Codes zu generieren
        besuchen(baum, "")
    return codes


def _baumdaten(knoten):
    if knoten is None:
        return None
    if knoten.zeichen is not None: # Wenn der Knoten ein Blatt ist, wird das Zeichen zurückgegeben
        return knoten.zeichen
    return [_baumdaten(knoten.links), _baumdaten(knoten.rechts)]


def _baum_laden(daten, gesehen):
    if isinstance(daten, str) and len(daten) == 1 and daten not in gesehen: # Wenn die Daten ein einzelnes Zeichen sind, wird ein Blattknoten erstellt
        gesehen.add(daten)
        return Knoten(daten)
    if isinstance(daten, list) and len(daten) == 2: # Wenn die Daten eine Liste mit zwei Elementen sind, werden die linken und rechten Knoten rekursiv geladen
        links = _baum_laden(daten[0], gesehen)
        rechts = _baum_laden(daten[1], gesehen)
        return Knoten(links=links, rechts=rechts)
    raise ValueError("Ungültiger Huffman-Baum.") # Wenn die Daten nicht den erwarteten Formaten entsprechen, wird ein ValueError ausgelöst


def _dekodieren(bits, baum):
    if baum is None: # Bei leeren Baum und Bits wird ein leerer String zurückgegeben
        if bits:
            raise ValueError("Bits ohne Huffman-Baum.")
        return ""
    if baum.zeichen is not None:
        # Wenn der Knoten ein Blatt ist, wird der Code für das Zeichen zurückgegeben
        if "1" in bits:
            raise ValueError("Ungültiger Code für ein einzelnes Zeichen.")
        return baum.zeichen * len(bits)
    zeichen = []
    knoten = baum
    for bit in bits: # Für jedes Bit wird der Baum traversiert, um das entsprechende Zeichen zu finden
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
    nutzdaten = bytes(int(bits[i:i + 8].ljust(8, "0"), 2) # Die Bits werden in Bytes umgewandelt, wobei die letzte Gruppe von Bits mit Nullen aufgefüllt wird, falls sie weniger als 8 Bits enthält
                     for i in range(0, len(bits), 8))
    baum_bytes = json.dumps(_baumdaten(baum), ensure_ascii=False, # Der Huffman-Baum wird in JSON-Format serialisiert, um ihn in der komprimierten Datei zu speichern
                            separators=(",", ":")).encode("utf-8")
    # HUF1 | 4 Byte Baumgröße | 4 Byte Bitanzahl | Baum | gepackte Bits
    return (b"HUF1" + len(baum_bytes).to_bytes(4, "big") 
            + len(bits).to_bytes(4, "big") + baum_bytes + nutzdaten)


def dekomprimieren(daten):
    if len(daten) < 12 or daten[:4] != b"HUF1": # Überprüft, ob die Daten das richtige Format haben (mindestens 12 Bytes und beginnen mit "HUF1")
        raise ValueError("Keine gültige HUF1-Datei.")
    baum_ende = 12 + int.from_bytes(daten[4:8], "big")
    bitanzahl = int.from_bytes(daten[8:12], "big")
    if baum_ende > len(daten) or len(daten) - baum_ende != (bitanzahl + 7) // 8: # Überprüft, ob die Größe des Baums und die Anzahl der Bits mit der Dateigröße übereinstimmen
        raise ValueError("Die Dateigröße passt nicht zum Huffman-Header.")
    baumdaten = json.loads(daten[12:baum_ende].decode("utf-8"))
    baum = None if baumdaten is None else _baum_laden(baumdaten, set())
    if (baum is None) != (bitanzahl == 0): # Überprüft, ob der Baum und die Bitanzahl konsistent sind (kein Baum sollte mit einer Bitanzahl ungleich null einhergehen und umgekehrt)
        raise ValueError("Baum und Bitanzahl passen nicht zusammen.")
    alle_bits = "".join(format(byte, "08b") for byte in daten[baum_ende:])
    if "1" in alle_bits[bitanzahl:]:
        raise ValueError("Ungültige Füllbits.")
    return _dekodieren(alle_bits[:bitanzahl], baum) # Dekodiert die Bits mit dem Huffman-Baum und gibt den ursprünglichen Text zurück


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

        daten = komprimieren(text)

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
