"""LZW-Kompression für Zeichenwerte von 0 bis 255."""

# --- Hilfsfunktionen ---

def str_zu_bytes(eingabe: str):
    """
    Wandelt Zeichenwerte bis 255 direkt in Bytes um.

    Raises:
        ValueError: Wenn ein Zeichen außerhalb des Ein-Byte-Bereichs liegt.
    """
    ausgabe = bytearray()
    for zeichen in eingabe:
        repraesentation = ord(zeichen)
        if repraesentation > 255:
            raise ValueError(f"Zeichen '{zeichen}' ist kein gültiges Zeichen.")
        ausgabe.append(repraesentation)
    return ausgabe

# --- LZW-Algorithmus ---

def komprimieren(eingabe: str):
    """
    Komprimiert einen String mit LZW in Zweibyte-Codes (Big-Endian).

    Raises:
        ValueError: Wenn ein Zeichenwert größer als 255 ist.
    """
    # Muster mit allen Ascii-Zeichen + Mehr Zeichen, die wir so noch bekommen
    muster: dict[str,int] = {}
    for i in range(256):
        muster[chr(i)] = i
    # Prüfen, ob der Text nur aus ASCII-Zeichen besteht
    for zeichen in eingabe:
        if ord(zeichen) > 255:
            raise ValueError(f"Zeichen '{zeichen}' ist kein gültiges Zeichen.")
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

def dekomprimieren(eingabe: bytearray | bytes):
    """
    Dekomprimiert LZW-Codes aus Bytes oder einem Bytearray.

    Raises:
        ValueError: Wenn ein Code nicht aus dem Wörterbuch herleitbar ist.
    """
    # Muster mit allen Ascii-Zeichen
    muster: dict[int,str] = {}
    for i in range(256):
        muster[i] = chr(i)
    # LZW-Dekodierung
    muster_index = 256
    ausgabe = ""
    letzte_zeichenkette = ""
    if len(eingabe) % 2 != 0:
        raise ValueError("Ungültige Eingabedaten.")

    while len(eingabe) >= 2:
        # kodierte Zeichenkette aus der Eingabe lesen oder
        # abbrechen, wenn das Ende der Eingabedaten erreicht ist
        if len(eingabe) == 0:
            break
        
        bytes_index = eingabe[:2]
        eingabe = eingabe[2:]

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