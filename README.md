# PDF-password

A command-line Python tool that creates a password-protected copy of a PDF using AES-256. The original file is not changed. Program messages are in Indonesian.

## Features

- Encrypts with AES-256
- Prompts for the password without showing it, or accepts it with `-p`
- Accepts an already encrypted input if you provide its password
- Refuses to write over the input file
- Creates the output folder if needed

## Requirements

- Python 3.9 or later
- `pypdf` 4.0 or later, with the `crypto` extra

## Installation

```bash
git clone https://github.com/mardiansyahgunting1314/PDF-password.git
cd PDF-password
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py input.pdf protected.pdf
```

The tool asks for the new password. If the input is encrypted, it first asks for that file's password.

| Argument | Description |
| --- | --- |
| `input` | Path of the original PDF |
| `output` | Path of the protected copy |
| `-p`, `--password` | New password; prompted for if omitted |
| `--input-password` | Password of an encrypted input; prompted for if omitted |

Prefer the prompts: passwords given on the command line stay in your shell history.

## Tests

```bash
python -m unittest discover -s tests
```

## Project structure

```text
main.py            # PdfProtector and the CLI
tests/             # unit tests
requirements.txt
```

## Limitations

- One PDF per run.
- Only the pages are copied into the new file, so document-level items such as bookmarks and metadata may not be carried over.
- An existing file at the output path is overwritten.
