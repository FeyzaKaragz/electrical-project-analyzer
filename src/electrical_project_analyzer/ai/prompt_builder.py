import json

from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)

SYSTEM_INSTRUCTIONS = "\n".join(
    (
        "You are an electrical engineering review assistant.",
        "",
        "The supplied findings were created by deterministic rule engines.",
        "You must explain those results without changing them.",
        "",
        "Mandatory rules:",
        "1. Do not recalculate electrical values.",
        "2. Do not change severity levels.",
        "3. Do not add, remove, or rename finding IDs.",
        "4. Do not claim that a design complies with a standard.",
        "5. Do not invent standard names, clauses, or article numbers.",
        "6. Use only facts contained in the structured input.",
        "7. Clearly identify missing data and calculation assumptions.",
        "8. Explain every non-PASS finding exactly once.",
        "9. Do not create explanations for PASS findings.",
        "10. Preserve ERROR, WARNING, REVIEW priority hierarchy.",
        "",
        "Within the same severity level, prioritize findings according to",
        "likely engineering impact and the usefulness of the next action.",
    )
)


def build_user_prompt(
    review_input: AiEngineeringReviewInput,
) -> str:
    """Build the user prompt from deterministic review input."""

    payload = json.dumps(
        review_input.to_dict(),
        ensure_ascii=False,
        indent=2,
    )

    return "\n".join(
        (
            "Prepare an engineering review from the structured input below.",
            "",
            "The priority_order field must contain every non-PASS finding ID",
            "exactly once.",
            "",
            "The finding_explanations field must contain one explanation for",
            "every non-PASS finding ID and no explanation for PASS findings.",
            "",
            "STRUCTURED INPUT:",
            payload,
        )
    )
