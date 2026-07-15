from electrical_project_analyzer.drawing.text_patterns import (
    is_manufacturer_text,
    is_model_text,
    is_tag_text,
)


def test_tag_detection() -> None:
    assert is_tag_text("-Q1")
    assert is_tag_text("-M12")
    assert is_tag_text("-FC1")
    assert is_tag_text("-A10")

    assert not is_tag_text("Q1")
    assert not is_tag_text("ABB")
    assert not is_tag_text("S203-C32")


def test_model_detection() -> None:
    assert is_model_text("S203-C32")
    assert is_model_text("FC-280")
    assert is_model_text("AF16-30-10")
    assert is_model_text("6ES7214-1AG40-0XB0")

    assert not is_model_text("-Q1")
    assert not is_model_text("ABB")


def test_manufacturer_detection() -> None:
    assert is_manufacturer_text("ABB")
    assert is_manufacturer_text("abb")
    assert is_manufacturer_text("Siemens")
    assert is_manufacturer_text("Danfoss")

    assert not is_manufacturer_text("S203-C32")
    assert not is_manufacturer_text("-Q1")
