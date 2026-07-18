from pathlib import Path

from electrical_project_analyzer.bom.aggregator import create_bom
from electrical_project_analyzer.catalog.sqlite_catalog_repository import (
    SQLiteCatalogRepository,
)
from electrical_project_analyzer.catalog.sqlite_equipment_catalog import (
    SQLiteEquipmentCatalog,
)
from electrical_project_analyzer.drawing.candidate_analysis import (
    analyze_candidates,
)
from electrical_project_analyzer.drawing.candidate_converter import (
    convert_candidates_to_equipment,
)
from electrical_project_analyzer.drawing.candidate_extractor import (
    extract_equipment_candidates,
)
from electrical_project_analyzer.drawing.pdf_reader import PdfReader
from electrical_project_analyzer.exporters.excel_report import (
    export_pdf_analysis_report,
)


def main() -> None:
    pdf_path = Path("data/sample_pdfs/test_drawing.pdf")

    reader = PdfReader(pdf_path)

    texts = reader.extract_words()

    candidates = extract_equipment_candidates(
        texts,
        max_distance=100.0,
    )

    report = analyze_candidates(
        candidates,
        min_confidence=1.0,
    )

    equipment_list = convert_candidates_to_equipment(report.unique_valid_candidates)

    catalog_repository = SQLiteCatalogRepository(
        Path("data/catalog/equipment_catalog.db")
    )

    catalog = SQLiteEquipmentCatalog(catalog_repository)
    enriched_equipment_list = catalog.enrich_equipment_list(equipment_list)

    bom = create_bom(enriched_equipment_list)

    output_path = Path("data/output/pdf_analysis_report.xlsx")

    export_pdf_analysis_report(
        output_path=output_path,
        report=report,
        bom=bom,
    )

    print()
    print("PDF BOM EXTRACTION")
    print("=" * 80)

    print(f"File: {pdf_path}")
    print(f"Excel report: {output_path}")
    print(f"Extracted text count: {len(texts)}")
    print(f"Candidate count: {report.total_candidates}")
    print(f"Valid candidate count: {len(report.valid_candidates)}")
    print(f"Unique valid candidate count: {len(report.unique_valid_candidates)}")
    print(f"Review required count: {len(report.review_required_candidates)}")
    print(f"Duplicate tag count: {len(report.duplicate_tag_counts)}")
    print(f"Equipment count: {len(enriched_equipment_list)}")
    print(f"BOM row count: {len(bom)}")

    print()
    print("BILL OF MATERIALS")
    print("=" * 80)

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
    print("DUPLICATE TAGS")
    print("=" * 80)

    if not report.duplicate_tag_counts:
        print("No duplicate tags detected.")
    else:
        for tag, count in sorted(report.duplicate_tag_counts.items()):
            print(f"{tag:<15} count={count}")

    print()
    print("REVIEW REQUIRED CANDIDATES")
    print("=" * 80)

    for candidate in report.review_required_candidates[:50]:
        print(
            f"{candidate.tag:<12}"
            f"manufacturer={candidate.manufacturer or '-':<18}"
            f"model={candidate.model or '-':<28}"
            f"confidence={candidate.confidence:.2f}"
        )


if __name__ == "__main__":
    main()
