from pathlib import Path

from electrical_project_analyzer.bom.aggregator import create_bom
from electrical_project_analyzer.drawing.candidate_converter import (
    convert_candidates_to_equipment,
)
from electrical_project_analyzer.drawing.candidate_extractor import (
    extract_equipment_candidates,
)
from electrical_project_analyzer.drawing.pdf_reader import PdfReader


def main() -> None:
    pdf_path = Path("data/sample_pdfs/test_drawing.pdf")

    reader = PdfReader(pdf_path)

    texts = reader.extract_words()

    candidates = extract_equipment_candidates(
        texts,
        max_distance=120.0,
    )

    equipment_list = convert_candidates_to_equipment(candidates)

    bom = create_bom(equipment_list)

    print()
    print("PDF BOM EXTRACTION")
    print("=" * 80)

    print(f"File: {pdf_path}")
    print(f"Extracted text count: {len(texts)}")
    print(f"Candidate count: {len(candidates)}")
    print(f"Equipment count: {len(equipment_list)}")
    print(f"BOM row count: {len(bom)}")

    print()
    print(f"{'Manufacturer':<18}{'Model':<30}{'Category':<18}{'Qty':>5}")

    print("-" * 80)

    for item in bom:
        print(
            f"{item.manufacturer:<18}"
            f"{item.model:<30}"
            f"{item.category.value:<18}"
            f"{item.quantity:>5}"
        )

    print()
    print("LOW CONFIDENCE / REVIEW NOTES")
    print("=" * 80)

    low_confidence_candidates = [
        candidate for candidate in candidates if candidate.confidence < 1.0
    ]

    print(f"Candidates needing review: {len(low_confidence_candidates)}")

    for candidate in low_confidence_candidates[:50]:
        print(
            f"{candidate.tag:<12}"
            f"manufacturer={candidate.manufacturer or '-':<18}"
            f"model={candidate.model or '-':<25}"
            f"confidence={candidate.confidence:.2f}"
        )


if __name__ == "__main__":
    main()
