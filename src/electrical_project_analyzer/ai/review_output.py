from pydantic import BaseModel, ConfigDict, Field


class AiFindingNarrative(BaseModel):
    """AI explanation associated with one deterministic finding."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    finding_id: str = Field(min_length=1)
    explanation: str = Field(min_length=1)
    engineering_impact: str = Field(min_length=1)
    next_step: str = Field(min_length=1)


class AiEngineeringReview(BaseModel):
    """Structured AI-generated engineering narrative."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    executive_summary: str = Field(min_length=1)
    priority_order: list[str]
    finding_explanations: list[AiFindingNarrative]
    overall_recommendations: list[str]
    limitations: list[str]
