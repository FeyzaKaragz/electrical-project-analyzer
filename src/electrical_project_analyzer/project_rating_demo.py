from pathlib import Path

from electrical_project_analyzer.drawing.pdf_reader import (
    PdfReader,
)
from electrical_project_analyzer.drawing.project_rating_parser import (
    parse_project_rating,
)


def main() -> None:
    pdf_path = Path("data/sample_pdfs/test_drawing.pdf")

    reader = PdfReader(pdf_path)
    texts = reader.extract_words()

    rating = parse_project_rating(texts)

    print()
    print("PROJECT RATING")
    print("=" * 70)
    print(f"Project name: {rating.project_name}")
    print(f"Project ID: {rating.project_id}")
    print(f"Total power: {rating.total_power_kw} kW")
    print(f"Rated current: {rating.rated_current_a} A")
    print(f"Rated voltage: {rating.rated_voltage_v} V")
    print(f"Control voltage: {rating.control_voltage_v} V")
    print(f"Frequency: {rating.frequency_hz} Hz")
    print(f"Earthing type: {rating.earthing_type}")
    print(f"IP rating: {rating.ip_rating}")


if __name__ == "__main__":
    main()
