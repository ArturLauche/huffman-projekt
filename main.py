"""Kommandozeilenprogramm für Huffman- und LZW-Kompression."""

import huffman, lzw
import argparse
import pathlib

parser = argparse.ArgumentParser(
    prog="python main.py",
    description="Komprimiert oder dekomprimiert Text und Dateien.",
    epilog="Beispiel: python main.py -t 'Hallo Welt' -s komprimiert.huff")
quelle = parser.add_mutually_exclusive_group(required=True)
quelle.add_argument("-t", "--text", help="Text, der (de-)komprimiert werden soll")
quelle.add_argument("-d", "--datei", type=pathlib.Path, help="Text, der (de-)komprimiert werden soll")
parser.add_argument("-u", "--umkehren", action="store_true", help="Dekomprimieren der Datei")
parser.add_argument("-s", "--speichern", metavar="DATEI",type=pathlib.Path, help="Dateiname der (de-)komprimierten Datei")
parser.add_argument("-a", "--algorithmus", choices=["huffman", "lzw"], default="huffman", help="Komprimierungsalgorithmus")
parser.add_argument("-v", "--verbosity", type = int, choices=[0, 1, 2], default=1, help="Ausführlichkeit der Ausgabe")
argumente = parser.parse_args()

# Gemeinsame Argumentfehler abfangen, bevor die jeweilige Pipeline startet.
if argumente.umkehren and argumente.datei is None:
    parser.error("--umkehren benötigt --datei")
if argumente.datei and argumente.speichern and argumente.datei.resolve() == argumente.speichern.resolve():
    parser.error("Quelle und Ausgabedatei müssen verschieden sein.")

if argumente.algorithmus == "huffman":
    try:
        if argumente.umkehren:
            text = huffman.dekomprimieren(argumente.datei.read_bytes())
            if argumente.speichern:
                argumente.speichern.write_bytes(text.encode("utf-8"))
            else:
                print(text, end="")
        else:
            if argumente.datei:
                text = argumente.datei.read_bytes().decode("utf-8")
            elif argumente.text is not None:
                text = argumente.text
            else:
                text = input("Text eingeben: ")

            daten = huffman.komprimieren(text)

            if argumente.speichern:
                argumente.speichern.write_bytes(daten)
                print(f"Gespeichert: {argumente.speichern} ({len(daten)} Byte)")
            else:
                baum = huffman.baum_bauen(huffman._haeufigkeiten(text))  # type: ignore
                codes = huffman.codetabelle(baum)
                print("Häufigkeiten:", huffman._haeufigkeiten(text)) # type: ignore
                print("Codewörter:", codes)
                print("Kodiert:", "".join(codes[zeichen] for zeichen in text))
                print("Dekodiert:", huffman.dekomprimieren(daten))
    except (OSError, ValueError, RecursionError) as fehler:
        parser.exit(1, f"Fehler: {fehler}\n")
else:
    ausgabe: str | bytearray = ""

    if argumente.umkehren:
        if argumente.datei:
            with open(argumente.datei, "rb") as f:
                eingabe_daten = bytearray(f.read())
        elif argumente.text:
            eingabe_daten = lzw.str_zu_bytes(argumente.text)
        else: 
            # wird ausgeführt, wenn der text leer ist.
            raise ValueError("Es muss ein Text angegeben werden.")

        ausgabe = lzw.dekomprimieren(eingabe_daten)
        if argumente.verbosity >= 1:
            print("Dekomprimierung abgeschlossen.")
    else: # komprimieren
        if argumente.datei:
            with open(argumente.datei, "r") as f:
                eingabe_daten = f.read()
            if argumente.verbosity >= 1:
                print(f"Datei '{argumente.datei}' eingelesen.")
        elif argumente.text:
            eingabe_daten = argumente.text
        else: 
            # wird ausgeführt, wenn der text leer ist.
            raise ValueError("Es muss ein Text angegeben werden.")
        
        ausgabe = lzw.komprimieren(eingabe_daten)
        if argumente.verbosity >= 1:
            print("Komprimierung abgeschlossen.")
    
    if argumente.speichern:
        with open(argumente.speichern, "w" if argumente.umkehren else "wb") as f:
            f.write(ausgabe)
            if argumente.verbosity >= 1:
                print(f"Ausgabe in Datei '{argumente.speichern}' gespeichert.")
    else:
        print(ausgabe)

    # Kompressionsrate und Ersparnis nur ausgeben, 
    # wenn die Verbosity auf 2 gesetzt ist und nicht dekomprimiert wird
    if argumente.verbosity == 2 and not argumente.umkehren:
        komprimierungsrate = int(len(ausgabe) / len(eingabe_daten) * 100)
        ersparnis = 100 - komprimierungsrate
        print(f"Ersparnis: {ersparnis}%")