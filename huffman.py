import heapq
import json
from itertools import count


class Knoten:
    def __init__(self, zeichen: str | None=None, links: Knoten | None=None, rechts: Knoten | None=None):
        self.zeichen = zeichen
        self.links = links
        self.rechts = rechts


def _haeufigkeiten(text: str):
    anzahl: dict[str, int] = {}
    for zeichen in text:
        if zeichen in anzahl:
            anzahl[zeichen] += 1
        else:
            anzahl[zeichen] = 1
    return anzahl


def baum_bauen(anzahl: dict[str, int]):
    nummer = count()
    heap: list[tuple[int, int, Knoten]] = []
    for zeichen, gewicht in sorted(anzahl.items()):
        heapq.heappush(heap, (gewicht, next(nummer), Knoten(zeichen)))
    while len(heap) > 1:
        gewicht_links, _, links = heapq.heappop(heap)
        gewicht_rechts, _, rechts = heapq.heappop(heap)
        parent = Knoten(links=links, rechts=rechts)
        heapq.heappush(heap, (gewicht_links + gewicht_rechts, next(nummer), parent))
    return heap[0][2] if heap else None


def codetabelle(baum: Knoten | None):
    codes: dict[str, str] = {}

    def besuchen(knoten: Knoten, pfad: str):
        if knoten.zeichen is not None:
            codes[knoten.zeichen] = pfad or "0"
            return
        besuchen(knoten.links, pfad + "0") # erlaubt, da Zeichen immer Blätter sind # type: ignore
        besuchen(knoten.rechts, pfad + "1") # type: ignore

    if baum is not None:
        besuchen(baum, "")
    return codes


def _baumdaten(knoten: Knoten | None): # type: ignore
    if knoten is None:
        return None
    if knoten.zeichen is not None:
        return knoten.zeichen
    return [_baumdaten(knoten.links), _baumdaten(knoten.rechts)]  # type: ignore


def _baum_laden(daten: str, gesehen: set[str]):
    if len(daten) == 1 and daten not in gesehen: # isinstance(daten, str) and 
        gesehen.add(daten)
        return Knoten(daten)
    # if isinstance(daten, list) and len(daten) == 2:
    #     links = _baum_laden(daten[0], gesehen)
    #     rechts = _baum_laden(daten[1], gesehen)
    #     return Knoten(links=links, rechts=rechts)
    raise ValueError("Ungültiger Huffman-Baum.")


def _dekodieren(bits: str, baum: Knoten | None):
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
        knoten = knoten.links if bit == "0" else knoten.rechts  # type: ignore
        if knoten.zeichen is not None: # type: ignore
            zeichen.append(knoten.zeichen) # type: ignore
            knoten = baum
    if knoten is not baum:
        raise ValueError("Die Bitfolge endet mitten in einem Codewort.")
    return "".join(zeichen) # type: ignore


def komprimieren(text: str):
    baum = baum_bauen(_haeufigkeiten(text))
    codes = codetabelle(baum)
    bits = "".join(codes[zeichen] for zeichen in text)
    nutzdaten = bytes(int(bits[i:i + 8].ljust(8, "0"), 2)
                     for i in range(0, len(bits), 8))
    baum_bytes = json.dumps(_baumdaten(baum), ensure_ascii=False,
                            separators=(",", ":")).encode("utf-8")
    # HUF1 | 4 Byte Baumgröße | 4 Byte Bitanzahl | Baum | gepackte Bits
    return (b"HUF1" + len(baum_bytes).to_bytes(4, "big")
            + len(bits).to_bytes(4, "big") + baum_bytes + nutzdaten)


def dekomprimieren(daten: bytes):
    if len(daten) < 12 or daten[:4] != b"HUF1":
        raise ValueError("Keine gültige HUF1-Datei.")
    baum_ende = 12 + int.from_bytes(daten[4:8], "big")
    bitanzahl = int.from_bytes(daten[8:12], "big")
    if baum_ende > len(daten) or len(daten) - baum_ende != (bitanzahl + 7) // 8:
        raise ValueError("Die Dateigröße passt nicht zum Huffman-Header.")
    baumdaten: str = json.loads(daten[12:baum_ende].decode("utf-8"))
    baum = None if baumdaten is "" else _baum_laden(baumdaten, set())
    if (baum is None) != (bitanzahl == 0):
        raise ValueError("Baum und Bitanzahl passen nicht zusammen.")
    alle_bits = "".join(format(byte, "08b") for byte in daten[baum_ende:])
    if "1" in alle_bits[bitanzahl:]:
        raise ValueError("Ungültige Füllbits.")
    return _dekodieren(alle_bits[:bitanzahl], baum)