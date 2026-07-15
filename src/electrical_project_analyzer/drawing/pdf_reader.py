from pathlib import Path

import fitz

from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)


class PdfReader:
    """Reads text and coordinates from a PDF drawing."""

    def __init__(
        self,
        file_path: Path,
    ) -> None:
        self.file_path = file_path

        if not self.file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {self.file_path}")

        if self.file_path.suffix.lower() != ".pdf":
            raise ValueError("File must have .pdf extension.")

    def get_page_count(self) -> int:
        """Return PDF page count."""

        with fitz.open(self.file_path) as document:
            return document.page_count

    def extract_words(self) -> list[DrawingText]:
        """Extract words from PDF with coordinates."""

        extracted_texts: list[DrawingText] = []

        with fitz.open(self.file_path) as document:
            for page_index, page in enumerate(document):
                words = page.get_text("words")

                for word in words:
                    x0, y0, x1, y1, text, *_ = word

                    if not str(text).strip():
                        continue

                    extracted_texts.append(
                        DrawingText(
                            text=str(text),
                            page_number=page_index + 1,
                            x0=float(x0),
                            y0=float(y0),
                            x1=float(x1),
                            y1=float(y1),
                        )
                    )

        return extracted_texts
