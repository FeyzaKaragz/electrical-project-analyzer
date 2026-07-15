from pathlib import Path

from electrical_project_analyzer.drawing.candidate_extractor import (
    extract_equipment_candidates,
)
from electrical_project_analyzer.drawing.pdf_reader import (
    PdfReader,
)


def main() -> None:
    pdf_path = Path("data/sample_pdfs/test_drawing.pdf")

    reader = PdfReader(pdf_path)

    texts = reader.extract_words()

    candidates = extract_equipment_candidates(
        texts,
        max_distance=120.0,
    )

    print()
    print("PDF EQUIPMENT CANDIDATES")
    print("=" * 80)

    print(f"File: {pdf_path}")
    print(f"Extracted text count: {len(texts)}")
    print(f"Candidate count: {len(candidates)}")

    print()
    print(f"{'Tag':<12}{'Manufacturer':<20}{'Model':<25}{'Confidence':>10}")

    print("-" * 80)

    for candidate in candidates[:100]:
        manufacturer = candidate.manufacturer or "-"
        model = candidate.model or "-"

        print(
            f"{candidate.tag:<12}"
            f"{manufacturer:<20}"
            f"{model:<25}"
            f"{candidate.confidence:>10.2f}"
        )


if __name__ == "__main__":
    main()
