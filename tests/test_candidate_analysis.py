import re
from dataclasses import dataclass

from electrical_project_analyzer.drawing.equipment_candidate import (
    EquipmentCandidate,
)
from electrical_project_analyzer.drawing.text_patterns import (
    normalize_drawing_text,
)

TAG_KEY_PATTERN = re.compile(
    r"(FC|PS|TR|Q|F|K|M|H|A|W|X|T|S|B|Y|Z)\d+[A-Z0-9]*$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class CandidateAnalysisReport:
    """Analysis result for extracted equipment candidates."""

    total_candidates: int
    valid_candidates: list[EquipmentCandidate]
    unique_valid_candidates: list[EquipmentCandidate]
    review_required_candidates: list[EquipmentCandidate]
    duplicate_tag_counts: dict[str, int]


def normalize_candidate_tag(
    tag: str,
) -> str:
    """Normalize candidate tag for duplicate detection."""

    normalized = normalize_drawing_text(tag)

    match = TAG_KEY_PATTERN.search(normalized)

    if match is not None:
        return match.group(0).upper()

    return normalized.lstrip("-=+")


def is_candidate_complete(
    candidate: EquipmentCandidate,
    min_confidence: float = 1.0,
) -> bool:
    """Return True if candidate has enough data for BOM usage."""

    if candidate.manufacturer is None:
        return False

    if candidate.model is None:
        return False

    return candidate.confidence >= min_confidence


def select_best_candidates_by_tag(
    candidates: list[EquipmentCandidate],
) -> list[EquipmentCandidate]:
    """Select one best candidate for each normalized tag."""

    best_by_tag: dict[str, EquipmentCandidate] = {}

    for candidate in candidates:
        tag_key = normalize_candidate_tag(candidate.tag)

        existing = best_by_tag.get(tag_key)

        if existing is None:
            best_by_tag[tag_key] = candidate
            continue

        if candidate.confidence > existing.confidence:
            best_by_tag[tag_key] = candidate

    return list(best_by_tag.values())


def find_duplicate_tag_counts(
    candidates: list[EquipmentCandidate],
) -> dict[str, int]:
    """Find duplicated candidate tags."""

    tag_counts: dict[str, int] = {}

    for candidate in candidates:
        tag_key = normalize_candidate_tag(candidate.tag)

        tag_counts[tag_key] = tag_counts.get(tag_key, 0) + 1

    return {tag: count for tag, count in tag_counts.items() if count > 1}


def analyze_candidates(
    candidates: list[EquipmentCandidate],
    min_confidence: float = 1.0,
) -> CandidateAnalysisReport:
    """Analyze candidate quality before BOM conversion."""

    valid_candidates = [
        candidate
        for candidate in candidates
        if is_candidate_complete(
            candidate,
            min_confidence=min_confidence,
        )
    ]

    review_required_candidates = [
        candidate
        for candidate in candidates
        if not is_candidate_complete(
            candidate,
            min_confidence=min_confidence,
        )
    ]

    unique_valid_candidates = select_best_candidates_by_tag(valid_candidates)

    duplicate_tag_counts = find_duplicate_tag_counts(candidates)

    return CandidateAnalysisReport(
        total_candidates=len(candidates),
        valid_candidates=valid_candidates,
        unique_valid_candidates=unique_valid_candidates,
        review_required_candidates=review_required_candidates,
        duplicate_tag_counts=duplicate_tag_counts,
    )
