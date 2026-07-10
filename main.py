from __future__ import annotations

import argparse
import getpass
from pathlib import Path


def protect_pdf(input_pdf: Path, output_pdf: Path, password: str) -> None:
    """Create a password-protected copy of a PDF file."""
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError as exc:
        raise RuntimeError(
            "Package 'pypdf' belum terpasang. Install dulu dengan: pip install pypdf"
        ) from exc

    if not input_pdf.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {input_pdf}")

    if input_pdf.resolve() == output_pdf.resolve():
        raise ValueError("File output harus berbeda dari file input.")

    reader = PdfReader(str(input_pdf))
    if reader.is_encrypted:
        raise ValueError("PDF input sudah terenkripsi. Gunakan PDF tanpa password.")

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)

    writer.encrypt(password)

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    with output_pdf.open("wb") as file:
        writer.write(file)


def parse_args() -> argparse.Namespace:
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
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    password = args.password or getpass.getpass("Masukkan password PDF: ")

    if not password:
        raise SystemExit("Password tidak boleh kosong.")

    try:
        protect_pdf(args.input, args.output, password)
    except Exception as exc:
        raise SystemExit(f"Gagal membuat PDF berpassword: {exc}") from exc

    print(f"PDF berhasil dibuat dengan password: {args.output}")


if __name__ == "__main__":
    main()
