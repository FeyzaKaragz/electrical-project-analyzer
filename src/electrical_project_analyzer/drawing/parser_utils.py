import re


def parse_decimal(
    value: str,
) -> float:
    return float(value.strip().replace(",", "."))


def find_first_group(
    text: str,
    pattern: str,
    group_number: int = 1,
) -> str | None:
    match = re.search(
        pattern,
        text,
        flags=re.IGNORECASE,
    )

    if match is None:
        return None

    return match.group(group_number).strip()


def find_first_float(
    text: str,
    pattern: str,
    group_number: int = 1,
) -> float | None:
    value = find_first_group(
        text=text,
        pattern=pattern,
        group_number=group_number,
    )

    if value is None:
        return None

    return parse_decimal(value)
