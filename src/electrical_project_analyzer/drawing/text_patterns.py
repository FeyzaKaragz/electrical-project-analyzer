import re

TAG_PREFIXES = (
    "FC",
    "PS",
    "TR",
    "Q",
    "F",
    "K",
    "M",
    "H",
    "A",
    "W",
    "X",
    "T",
    "S",
    "B",
    "Y",
    "Z",
)

TAG_PREFIX_PATTERN = "|".join(
    sorted(
        TAG_PREFIXES,
        key=len,
        reverse=True,
    )
)

TAG_PATTERN = re.compile(
    rf"^(?:[-=+A-Z0-9_.]*)?"
    rf"(?:{TAG_PREFIX_PATTERN})"
    rf"\d+[A-Z0-9]*$",
    re.IGNORECASE,
)

MODEL_PATTERN = re.compile(
    r"^[A-Z0-9]+(?:[-_/\.][A-Z0-9]+)+$",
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
    "KRAUS",
    "NAIMER",
    "KRAUS&NAIMER",
    "SICK",
    "IFM",
    "TURCK",
    "FESTO",
    "PILZ",
}


def normalize_drawing_text(
    text: str,
) -> str:
    """Normalize drawing text for pattern matching."""

    normalized = text.strip()

    replacements = {
        "–": "-",
        "—": "-",
        "−": "-",
        "‐": "-",
    }

    for old, new in replacements.items():
        normalized = normalized.replace(old, new)

    normalized = normalized.strip(" \t\r\n:;,()[]{}<>")

    normalized = normalized.replace(" ", "")

    return normalized.upper()


def is_tag_text(
    text: str,
) -> bool:
    """Return True if text looks like an equipment tag."""

    normalized = normalize_drawing_text(text)

    if is_model_code_like(normalized):
        return False

    return TAG_PATTERN.match(normalized) is not None


def is_model_text(
    text: str,
) -> bool:
    """Return True if text looks like a manufacturer model code."""

    normalized = normalize_drawing_text(text)

    return is_model_code_like(normalized)


def is_model_code_like(
    text: str,
) -> bool:
    """Return True if text has a model-code-like structure."""

    normalized = normalize_drawing_text(text)

    return MODEL_PATTERN.match(normalized) is not None


def is_manufacturer_text(
    text: str,
) -> bool:
    """Return True if text matches a known manufacturer."""

    normalized = normalize_drawing_text(text)

    return normalized in KNOWN_MANUFACTURERS
