import os
from typing import Any

from openai import OpenAI

from electrical_project_analyzer.ai.prompt_builder import (
    SYSTEM_INSTRUCTIONS,
    build_user_prompt,
)
from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.ai.review_output import (
    AiEngineeringReview,
)

DEFAULT_OPENAI_MODEL = "gpt-5.6"


class OpenAiEngineeringReviewer:
    """Create structured engineering narratives with the OpenAI API."""

    def __init__(
        self,
        model: str | None = None,
        client: Any | None = None,
    ) -> None:
        self._model = model or os.getenv("OPENAI_MODEL") or DEFAULT_OPENAI_MODEL

        self._client = client if client is not None else OpenAI()

    def review(
        self,
        review_input: AiEngineeringReviewInput,
    ) -> AiEngineeringReview:
        """Request and parse one structured engineering review."""

        response = self._client.responses.parse(
            model=self._model,
            input=[
                {
                    "role": "system",
                    "content": SYSTEM_INSTRUCTIONS,
                },
                {
                    "role": "user",
                    "content": build_user_prompt(review_input),
                },
            ],
            text_format=AiEngineeringReview,
        )

        parsed_review = response.output_parsed

        if parsed_review is None:
            raise RuntimeError("OpenAI returned no parsed engineering review.")

        return parsed_review
