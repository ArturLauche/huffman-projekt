import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from main import _haeufigkeiten, baum_bauen, codetabelle, dekomprimieren, komprimieren
from versuche import testdaten


class HuffmanTests(unittest.TestCase):
    def test_praefixcode(self):
        codes = codetabelle(baum_bauen(_haeufigkeiten("BANANE")))
        self.assertEqual(len(codes), 4)
        for zeichen, code in codes.items():
            for anderes, anderer_code in codes.items():
                if zeichen != anderes:
                    self.assertFalse(anderer_code.startswith(code))

    def test_rundlauf(self):
        for text in ["", "aaaaa", "🌳" * 9, "BANANE", "Ärger, Straße & 💡\r\n\n",
                     *testdaten().values()]:
            with self.subTest(zeichen=len(text)):
                self.assertEqual(dekomprimieren(komprimieren(text)), text)

    def test_gepackte_bits(self):
        daten = komprimieren("aaaaa")
        baum_ende = 12 + int.from_bytes(daten[4:8], "big")
        self.assertEqual(int.from_bytes(daten[8:12], "big"), 5)
        self.assertEqual(daten[baum_ende:], b"\x00")
        self.assertEqual(dekomprimieren(daten), "aaaaa")

    def test_kaputte_datei(self):
        with self.assertRaises(ValueError):
            dekomprimieren(b"kein Huffman")
        with self.assertRaises(ValueError):
            dekomprimieren(komprimieren("BANANE")[:-1])

    def test_kommandozeile_mit_dateien(self):
        script = Path(__file__).with_name("main.py").resolve()
        with TemporaryDirectory() as ordner:
            original = Path(ordner) / "original.txt"
            archiv = Path(ordner) / "archiv.huf"
            kopie = Path(ordner) / "kopie.txt"
            original.write_bytes("Grüße aus Berlin! 🌳\r\n".encode("utf-8"))
            subprocess.run([sys.executable, script, "-d", original, "-s", archiv],
                           check=True, capture_output=True)
            subprocess.run([sys.executable, script, "-u", "-d", archiv, "-s", kopie],
                           check=True, capture_output=True)
            self.assertEqual(original.read_bytes(), kopie.read_bytes())


if __name__ == "__main__":
    unittest.main()
