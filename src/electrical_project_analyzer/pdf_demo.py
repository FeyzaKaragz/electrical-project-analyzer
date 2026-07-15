from pathlib import Path

from electrical_project_analyzer.drawing.pdf_reader import (
    PdfReader,
)


def main() -> None:
    pdf_path = Path(
        "data/sample_pdfs/test_drawing.pdf"
    )

    reader = PdfReader(pdf_path)

    print()
    print("PDF TEXT EXTRACTION")
    print("=" * 70)

    print(f"File: {pdf_path}")
    print(f"Pages: {reader.get_page_count()}")

    words = reader.extract_words()

    print(f"Extracted words: {len(words)}")
    print()

    for item in words[:100]:
        print(
            f"Page {item.page_number:<3} | "
            f"{item.text:<25} | "
            f"x0={item.x0:.1f} "
            f"y0={item.y0:.1f} "
            f"x1={item.x1:.1f} "
            f"y1={item.y1:.1f}"
        )


if __name__ == "__main__":
    main()