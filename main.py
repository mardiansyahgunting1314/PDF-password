"""Membuat salinan PDF yang dilindungi password."""
from __future__ import annotations

import argparse
import getpass
import os
from pathlib import Path
from typing import Optional, Sequence


class PdfProtector:
    """Buat salinan PDF terenkripsi dengan AES-256."""

    ALGORITHM = "AES-256"

    def __init__(self, password: str, input_password: Optional[str] = None) -> None:
        if not password:
            raise ValueError("Password tidak boleh kosong.")
        self.password = password
        self.input_password = input_password

    @staticmethod
    def is_encrypted(input_pdf: Path) -> bool:
        return PdfProtector._open(input_pdf).is_encrypted

    @staticmethod
    def _open(input_pdf: Path):
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError(
                "Package 'pypdf' belum terpasang. Install dulu dengan: "
                "pip install -r requirements.txt"
            ) from exc
        if not input_pdf.is_file():
            raise FileNotFoundError(f"File tidak ditemukan: {input_pdf}")
        return PdfReader(str(input_pdf))

    def protect(self, input_pdf: Path, output_pdf: Path) -> None:
        """Tulis salinan berpassword dari input_pdf ke output_pdf."""
        reader = self._open(input_pdf)

        if output_pdf.exists() and os.path.samefile(input_pdf, output_pdf):
            raise ValueError("File output harus berbeda dari file input.")

        if reader.is_encrypted:
            if self.input_password is None:
                raise ValueError("PDF input terenkripsi. Berikan password PDF input.")
            if not reader.decrypt(self.input_password):
                raise ValueError("Password PDF input salah.")

        from pypdf import PdfWriter

        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        writer.encrypt(self.password, algorithm=self.ALGORITHM)

        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        with output_pdf.open("wb") as file:
            writer.write(file)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Membuat salinan PDF yang dilindungi password."
    )
    parser.add_argument("input", type=Path, help="Path PDF asli.")
    parser.add_argument("output", type=Path, help="Path PDF hasil yang diberi password.")
    parser.add_argument(
        "-p",
        "--password",
        help="Password PDF. Jika kosong, program akan meminta password secara aman.",
    )
    parser.add_argument(
        "--input-password",
        help="Password PDF input jika sudah terenkripsi. Jika kosong, akan diminta.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        input_password = args.input_password
        if input_password is None and PdfProtector.is_encrypted(args.input):
            input_password = getpass.getpass("Masukkan password PDF input: ")
        password = args.password or getpass.getpass("Masukkan password PDF: ")
        PdfProtector(password, input_password).protect(args.input, args.output)
    except Exception as exc:
        raise SystemExit(f"Gagal membuat PDF berpassword: {exc}") from exc

    print(f"PDF berhasil dibuat dengan password: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
