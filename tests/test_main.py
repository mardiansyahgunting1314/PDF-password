import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pypdf import PdfReader, PdfWriter  # noqa: E402

from main import PdfProtector  # noqa: E402


class PdfProtectorTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.plain = self.dir / "plain.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        with self.plain.open("wb") as file:
            writer.write(file)

    def test_encrypts_with_aes_256(self):
        output = self.dir / "out.pdf"
        PdfProtector("first").protect(self.plain, output)
        reader = PdfReader(str(output))
        self.assertTrue(reader.is_encrypted)
        self.assertEqual(reader.trailer["/Encrypt"]["/V"], 5)
        self.assertTrue(reader.decrypt("first"))
        self.assertEqual(len(reader.pages), 1)

    def test_encrypted_input(self):
        first, second = self.dir / "a.pdf", self.dir / "b.pdf"
        PdfProtector("first").protect(self.plain, first)
        for wrong in (None, "nope"):
            with self.assertRaises(ValueError):
                PdfProtector("second", wrong).protect(first, second)
        PdfProtector("second", "first").protect(first, second)
        self.assertTrue(PdfReader(str(second)).decrypt("second"))

    def test_rejects_same_file_and_empty_password(self):
        with self.assertRaises(ValueError):
            PdfProtector("x").protect(self.plain, self.plain)
        with self.assertRaises(ValueError):
            PdfProtector("")


if __name__ == "__main__":
    unittest.main()
