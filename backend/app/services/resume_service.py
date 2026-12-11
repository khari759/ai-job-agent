
import fitz

from docx import Document
from pathlib import Path


def extract_resume_text(file_path: str) -> str:

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            "Resume file not found"
        )

    extension = path.suffix.lower()

    if extension == ".pdf":

        with fitz.open(file_path) as document:

            text = "\n".join(
                page.get_text()
                for page in document
            )

    elif extension == ".docx":

        document = Document(file_path)

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
        ]

        text = "\n".join(paragraphs)

        # Also extract table contents
        for table in document.tables:
            for row in table.rows:
                text += "\n" + " | ".join(
                    cell.text for cell in row.cells
                )

    else:
        raise ValueError(
            "Only PDF and DOCX are supported"
        )

    text = text.strip()

    if not text:
        raise ValueError(
            "No readable text found in resume"
        )

    return text
