from pathlib import Path

import fitz

from electrical_project_analyzer.drawing.pdf_reader import (
    PdfReader,
)


def create_sample_pdf(
    file_path: Path,
) -> None:
    document = fitz.open()

    page = document.new_page()

    page.insert_text(
        point=(72, 72),
        text="-Q1 ABB S203-C32",
    )

    page.insert_text(
        point=(72, 100),
        text="-FC1 Danfoss FC-280",
    )

    document.save(file_path)
    document.close()


def test_pdf_reader_page_count(
    tmp_path: Path,
) -> None:
    pdf_path = tmp_path / "sample.pdf"

    create_sample_pdf(pdf_path)

    reader = PdfReader(pdf_path)

    assert reader.get_page_count() == 1


def test_pdf_reader_extract_words(
    tmp_path: Path,
) -> None:
    pdf_path = tmp_path / "sample.pdf"

    create_sample_pdf(pdf_path)

    reader = PdfReader(pdf_path)

    words = reader.extract_words()

    extracted_texts = {item.text for item in words}

    assert "-Q1" in extracted_texts
    assert "ABB" in extracted_texts
    assert "S203-C32" in extracted_texts
    assert "-FC1" in extracted_texts
    assert "Danfoss" in extracted_texts
    assert "FC-280" in extracted_texts


def test_pdf_reader_rejects_missing_file(
    tmp_path: Path,
) -> None:
    pdf_path = tmp_path / "missing.pdf"

    try:
        PdfReader(pdf_path)
    except FileNotFoundError as error:
        assert "PDF file not found" in str(error)
    else:
        raise AssertionError("Expected FileNotFoundError.")
