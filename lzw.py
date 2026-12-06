# --- importierte Module ---

import argparse
import pathlib

# --- Hilfsfunktionen ---

def str_zu_bytes(eingabe: str):
    """
    Wandelt einen String in ein Bytearray um, wobei jedes Zeichen in seine ASCII-Darstellung konvertiert wird.
    """
    ausgabe = bytearray()
    for zeichen in eingabe:
        repraesentation = ord(zeichen)
        if repraesentation > 255:
            raise ValueError(f"Zeichen '{zeichen}' ist kein ASCII-Zeichen.")
        ausgabe.append(repraesentation)
    return ausgabe

def argumente_einlesen():
    """
    Liest die Argumente aus der Kommandozeile ein und gibt sie zurück.
    """
    # list die Argumente aus der Kommandozeile ein
    parser = argparse.ArgumentParser(
        prog="python lzw.py",
        description="Komprimiert oder dekomprimiert Text und Dateien.",
        epilog="Beispiel: python lzw.py -t 'Hallo Welt' -s komprimiert.lzw"
    )
    # Man kann entweder Text oder eine Datei angeben
    quelle = parser.add_mutually_exclusive_group(required=True)
    quelle.add_argument(
        "-t", "--text", help="Text, der (de-)komprimiert werden soll")
    quelle.add_argument(
        "-d", "--datei", type=pathlib.Path, help="Datei, die (de-)komprimiert werden soll")
    parser.add_argument(
        "-u", "--umkehren", action="store_true", help="Dekomprimieren der Datei")
    parser.add_argument(
        "-s", "--speichern", metavar="DATEI", help="Dateiname der (de-)komprimierten Datei")
    parser.add_argument(
        "-v", "--verbosity", type=int, choices=[0, 1, 2], help="0: Nur notwendige Ausgaben, 1: Abschlussausgabe, 2: Abschlussausgabe + Komprimierungsrate", default=1)
    argumente = parser.parse_args()

    if argumente.umkehren and argumente.text:
        parser.error("--umkehren funktioniert nur mit --datei")
    
    return argumente

# --- LZW-Algorithmus ---

def komprimieren(eingabe: str):
    """
    Komprimiert einen String mit dem LZW-Algorithmus.
    """
    # Muster mit allen Ascii-Zeichen + Mehr Zeichen, die wir so noch bekommen
    muster: dict[str,int] = {}
    for i in range(256):
        muster[chr(i)] = i
    # Prüfen, ob der Text nur aus ASCII-Zeichen besteht
    for zeichen in eingabe:
        if ord(zeichen) > 255:
            raise ValueError(f"Zeichen '{zeichen}' ist kein ASCII-Zeichen.")
    # bytearray für die komprimierten Daten
    ausgabe = bytearray()
    # LZW-Kodierung
    index = 0
    muster_index = 256
    while True:
        # bricht ab, wenn das Ende der Eingabedaten erreicht ist
        if index == len(eingabe):
            break
        # größte nächste Zeichenkette die in der Mustertabelle existiert finden 
        # (mit einem Zeichen mehr)
        zeichenkette = eingabe[index]
        versatz = 1
        ende = False
        while zeichenkette in muster:
            if index + versatz == len(eingabe):
                ende = True
                break
            zeichenkette += eingabe[index+versatz]
            versatz += 1
        # kodierte Zeichenkette speichern
        if ende:
            ausgabe.extend(muster[zeichenkette].to_bytes(2))
            break
        zeichenketten_index = muster[zeichenkette[:-1]]
        ausgabe.extend(zeichenketten_index.to_bytes(2))
        # Neues Muster speichern und Musterindex erhöhen
        muster[zeichenkette] = muster_index
        muster_index += 1
        # Index um die Länge der kodierten Zeichenkette erhöhen
        index += versatz - 1
    # Die komprimierten Daten zurückgeben
    return ausgabe

def dekomprimieren(eingabe: bytearray):
    """
    Dekomprimiert Daten, die mit dem LZW-Algorithmus komprimiert wurden.
    """
    # Muster mit allen Ascii-Zeichen
    muster: dict[int,str] = {}
    for i in range(256):
        muster[i] = chr(i)
    # LZW-Dekodierung
    muster_index = 256
    ausgabe = ""
    letzte_zeichenkette = ""
    while True:
        # kodierte Zeichenkette aus der Eingabe lesen oder 
        # abbrechen, wenn das Ende der Eingabedaten erreicht ist
        if len(eingabe) < 2:
            break
        bytes_index = eingabe.take_bytes(2) 
        
        zeichenketten_index = int.from_bytes(bytes_index)
        # Zeichenkette aus der Mustertabelle abrufen
        if zeichenketten_index in muster:
            zeichenkette = muster[zeichenketten_index]
        elif zeichenketten_index == muster_index and letzte_zeichenkette:
            # Sonderfall: Code ist noch nicht in der Tabelle
            zeichenkette = letzte_zeichenkette + letzte_zeichenkette[0]
        else:
            raise ValueError(f"Ungültiger Code: {zeichenketten_index}")
        
        # Neues Muster speichern
        if letzte_zeichenkette:
            # Muster wird aus der letzten Zeichenkette und 
            # dem ersten Zeichen der aktuellen Zeichenkette erstellt
            muster[muster_index] = letzte_zeichenkette + zeichenkette[0]
            muster_index += 1
        ausgabe += zeichenkette
        letzte_zeichenkette = zeichenkette
    return ausgabe

def main():
    argumente = argumente_einlesen()
    ausgabe: str | bytearray = ""

    if argumente.umkehren:
        if argumente.datei:
            with open(argumente.datei, "rb") as f:
                eingabe_daten = bytearray(f.read())
        elif argumente.text:
            eingabe_daten = str_zu_bytes(argumente.text)
        else: 
            # wird ausgeführt, wenn der text leer ist.
            raise ValueError("Es muss ein Text angegeben werden.")

        ausgabe = dekomprimieren(eingabe_daten)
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
        
        ausgabe = komprimieren(eingabe_daten)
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

if __name__ == "__main__":
    main()