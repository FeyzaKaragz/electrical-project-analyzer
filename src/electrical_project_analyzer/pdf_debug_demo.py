from collections import Counter
from pathlib import Path

from electrical_project_analyzer.drawing.pdf_reader import (
    PdfReader,
)
from electrical_project_analyzer.drawing.text_patterns import (
    is_manufacturer_text,
    is_model_text,
    is_tag_text,
    normalize_drawing_text,
)


def main() -> None:
    pdf_path = Path("data/sample_pdfs/test_drawing.pdf")

    reader = PdfReader(pdf_path)
    texts = reader.extract_words()

    print()
    print("PDF DEBUG")
    print("=" * 80)
    print(f"File: {pdf_path}")
    print(f"Total words: {len(texts)}")

    normalized_words = [normalize_drawing_text(item.text) for item in texts]

    tag_words = [item.text for item in texts if is_tag_text(item.text)]

    model_words = [item.text for item in texts if is_model_text(item.text)]

    manufacturer_words = [
        item.text for item in texts if is_manufacturer_text(item.text)
    ]

    print()
    print("PATTERN COUNTS")
    print("-" * 80)
    print(f"Tag-like words:          {len(tag_words)}")
    print(f"Model-like words:        {len(model_words)}")
    print(f"Manufacturer-like words: {len(manufacturer_words)}")

    print()
    print("FIRST 100 RAW WORDS")
    print("-" * 80)

    for item in texts[:100]:
        print(
            f"Page {item.page_number:<3} | "
            f"{item.text:<30} | "
            f"normalized={normalize_drawing_text(item.text)}"
        )

    print()
    print("SAMPLE TAG-LIKE WORDS")
    print("-" * 80)

    for word in tag_words[:50]:
        print(word)

    print()
    print("SAMPLE MODEL-LIKE WORDS")
    print("-" * 80)

    for word in model_words[:50]:
        print(word)

    print()
    print("SAMPLE MANUFACTURER WORDS")
    print("-" * 80)

    for word in manufacturer_words[:50]:
        print(word)

    print()
    print("MOST COMMON NORMALIZED WORDS")
    print("-" * 80)

    counter = Counter(normalized_words)

    for word, count in counter.most_common(50):
        print(f"{word:<30} {count}")


if __name__ == "__main__":
    main()
