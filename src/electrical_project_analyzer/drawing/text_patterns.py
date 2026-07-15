import re

TAG_PATTERN = re.compile(
    r"^-[A-Z]{1,3}\d+[A-Z0-9]*$",
    re.IGNORECASE,
)

MODEL_PATTERN = re.compile(
    r"^[A-Z0-9]+(?:[-_/][A-Z0-9]+)+$",
    re.IGNORECASE,
)


KNOWN_MANUFACTURERS = {
    "ABB",
    "SIEMENS",
    "DANFOSS",
    "SCHNEIDER",
    "EATON",
    "PHOENIX",
    "WEIDMULLER",
    "WEIDMÜLLER",
    "OMRON",
    "JUMO",
    "ENDRESS",
    "SEW",
    "WAGO",
}


def is_tag_text(
    text: str,
) -> bool:
    """Return True if text looks like an equipment tag."""

    return TAG_PATTERN.match(text.strip()) is not None


def is_model_text(
    text: str,
) -> bool:
    """Return True if text looks like a manufacturer model code."""

    return MODEL_PATTERN.match(text.strip()) is not None


def is_manufacturer_text(
    text: str,
) -> bool:
    """Return True if text matches a known manufacturer."""

    return text.strip().upper() in KNOWN_MANUFACTURERS
