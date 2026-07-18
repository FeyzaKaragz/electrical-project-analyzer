def normalize_catalog_key(
    value: str,
) -> str:
    """Normalize catalog text for consistent searching."""

    return value.strip().upper().replace(" ", "").replace("_", "-")
