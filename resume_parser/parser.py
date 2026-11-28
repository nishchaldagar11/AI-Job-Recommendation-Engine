
import pymupdf
from pathlib import Path


def extract_text_from_pdf(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Resume not found: {path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported currently.")

    extracted_text = []

    with pymupdf.open(path) as document:
        for page in document:
            extracted_text.append(page.get_text())

    return "\n".join(extracted_text).strip()


def extract_text_from_pdf_bytes(file_bytes: bytes) -> str:
    with pymupdf.open(stream=file_bytes, filetype="pdf") as document:
        return "\n".join(
            page.get_text() for page in document
        ).strip()
