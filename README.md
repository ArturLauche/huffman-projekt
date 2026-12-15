# Huffman-Projekt

Dieses Projekt implementiert zwei verlustfreie Kompressionsverfahren:

- **Huffman**: weist häufigen Zeichen kurze Bitcodes und seltenen Zeichen
  längere Bitcodes zu. Der Huffman-Baum wird zusammen mit den gepackten Bits
  gespeichert.
- **LZW**: ersetzt wiederkehrende Zeichenfolgen durch Codes aus einem
  Wörterbuch, das während der Kompression und Dekompression aufgebaut wird.

Die Programme verwenden nur die Python-Standardbibliothek. Benötigt wird
Python 3.10 oder neuer.

## Komprimieren und Dekomprimieren

`main.py` ist das Kommandozeilenprogramm. Eine Quelle muss entweder mit
`--text` oder `--datei` angegeben werden; der Algorithmus ist standardmäßig
Huffman.

```powershell
# Text mit Huffman komprimieren und in einer Datei speichern
python main.py --text "Hallo Welt" --speichern hallo.huf

# Eine UTF-8-Textdatei mit LZW komprimieren
python main.py --datei eingabe.txt --algorithmus lzw --speichern eingabe.lzw

# Eine Huffman-Datei dekomprimieren
python main.py --datei hallo.huf --umkehren --speichern wiederhergestellt.txt

# Eine LZW-Datei dekomprimieren
python main.py --datei eingabe.lzw --algorithmus lzw --umkehren --speichern wiederhergestellt.txt
```

Wichtige Optionen:

| Option | Bedeutung |
| --- | --- |
| `-t`, `--text` | Text direkt übergeben |
| `-d`, `--datei` | Eingabedatei angeben |
| `-a`, `--algorithmus` | `huffman` oder `lzw` auswählen |
| `-u`, `--umkehren` | Eine zuvor komprimierte Datei dekomprimieren |
| `-s`, `--speichern` | Ergebnis in einer Datei speichern |
| `-v`, `--verbosity` | LZW-Ausgabe steuern: `0`, `1` oder `2` |

Beim Dekomprimieren muss derselbe Algorithmus wie beim Komprimieren gewählt
werden. Die Eingabe- und Ausgabedatei müssen verschieden sein.

Huffman verarbeitet Unicode-Text. LZW arbeitet in dieser Implementierung mit
Zeichenwerten von 0 bis 255; Zeichen außerhalb dieses Bereichs werden
zurückgewiesen. Komprimierte LZW-Codes belegen jeweils zwei Bytes.

## Vergleich der Kompressionsgrößen

`vgl.py` vergleicht standardmäßig die Ein-Byte-Ausgangsgröße, Huffman und LZW
anhand der vier reproduzierbaren Beispieldatensätze aus `versuche.py`.
Außerdem überprüft das Skript für beide Verfahren, dass die dekomprimierten
Daten dem Ausgangstext entsprechen.

```powershell
python vgl.py
python vgl.py --text "Beispieltext"
python vgl.py --datei eigener_text.txt
```

Die Vergleichsspalte `ASCII` steht für die Größe bei einem Byte pro Zeichen.
Bei einer mit `--datei` eingebundenen Datei ist die tatsächliche Kodierung zu
beachten: Die Faust-Datei liegt in Latin-1 vor und kann daher nicht direkt mit
der Größe des UTF-8-Originals verglichen werden. Die Huffman- und LZW-Spalten
geben jeweils die tatsächliche Größe der komprimierten Bytes an,
einschließlich des Huffman-Headers und -Baums.

`versuche.py` enthält einen zusätzlichen Vergleich für Huffman mit vier
festgelegten Beispieldatensätzen. Die komprimierten Dateien werden nur in
einem temporären Verzeichnis angelegt und nach dem Lauf entfernt.

## Python-Schnittstellen

### Huffman (`huffman.py`)

- `komprimieren(text: str) -> bytes`: erzeugt ein HUF1-Archiv.
- `dekomprimieren(daten: bytes) -> str`: prüft und dekodiert ein HUF1-Archiv.
- `baum_bauen(anzahl)`: erstellt aus einer Zeichenhäufigkeitstabelle den
  Huffman-Baum.
- `codetabelle(baum)`: erstellt die Zuordnung von Zeichen zu Bitcodes.

Das HUF1-Format besteht aus der Kennung `HUF1`, der Länge der JSON-kodierten
Baumstruktur (4 Byte), der Anzahl gültiger Bits (4 Byte), der Baumstruktur und
den gepackten Bits. Mehrbyte-Zahlen im Header sind Big-Endian; ungenutzte Bits
des letzten Datenbytes dienen als Null-Füllbits.

### LZW (`lzw.py`)

- `komprimieren(eingabe: str) -> bytearray`: kodiert Zeichenfolgen als
  zweibyte Big-Endian-Codes.
- `dekomprimieren(eingabe: bytes | bytearray) -> str`: setzt den Wörterbuchtext
  aus den Codes wieder zusammen.
- `str_zu_bytes(eingabe: str) -> bytearray`: wandelt jedes Zeichen mit einem
  Wert von höchstens 255 in ein Byte um.

Das LZW-Datenformat enthält keinen eigenen Datei-Header. Zum Dekodieren muss
deshalb der Algorithmus bekannt sein.
