import argparse
import os

from electrical_project_analyzer.ai.openai_reviewer import (
    OpenAiEngineeringReviewer,
)
from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.ai.review_output import (
    AiEngineeringReview,
    AiFindingNarrative,
)
from electrical_project_analyzer.ai.review_service import (
    AiEngineeringReviewService,
)
from electrical_project_analyzer.findings.finding_report import FindingReport
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity


class DemoAiReviewer:
    """Offline reviewer used to demonstrate the AI service contract."""

    def review(
        self,
        review_input: AiEngineeringReviewInput,
    ) -> AiEngineeringReview:
        """Create a deterministic demonstration response."""

        narratives: list[AiFindingNarrative] = []

        for finding in review_input.findings:
            if finding.severity == "PASS":
                continue

            narratives.append(
                AiFindingNarrative(
                    finding_id=finding.finding_id,
                    explanation=(
                        f"{finding.rule_code} requires engineering attention."
                    ),
                    engineering_impact=(
                        "The deterministic rule identified a possible design concern."
                    ),
                    next_step=(
                        finding.recommendation or "Review the source project data."
                    ),
                )
            )

        return AiEngineeringReview(
            executive_summary=(
                "The deterministic analysis identified "
                f"{len(narratives)} actionable findings."
            ),
            priority_order=list(review_input.actionable_finding_ids),
            finding_explanations=narratives,
            overall_recommendations=[
                "Resolve ERROR findings before WARNING and REVIEW findings.",
                "Confirm missing manufacturer and installation data.",
            ],
            limitations=[
                "The AI did not perform or modify electrical calculations.",
                "The review is limited to supplied deterministic findings.",
            ],
        )


def create_demo_report() -> FindingReport:
    """Create representative findings from previous sessions."""

    results = [
        CheckResult(
            rule_code="VFD_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message=("VFD rated current is lower than motor rated current."),
            page_number=4,
            circuit_name="ODS-2000 Pump",
            actual_value="10.00 A",
            expected_value=">= 13.55 A",
            recommendation="Review the VFD selection.",
        ),
        CheckResult(
            rule_code="CABLE_VOLTAGE_DROP_001",
            severity=CheckSeverity.WARNING,
            message=("Approximate voltage drop exceeds the configured limit."),
            page_number=5,
            circuit_name="Water Cooling Loop Pump",
            actual_value="3.80%",
            expected_value="<= 3.00%",
            recommendation=("Review the cable section and cable length."),
        ),
        CheckResult(
            rule_code="CABLE_MCB_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Cable ampacity cannot be determined "
                "because installation data is missing."
            ),
            page_number=6,
            circuit_name="Auxiliary Pump",
            recommendation=("Enter the installation method and correction factors."),
        ),
        CheckResult(
            rule_code="MOTOR_DATA_001",
            severity=CheckSeverity.PASS,
            message="Required motor data is available.",
            page_number=3,
            circuit_name="ODS-1000 Pump",
        ),
    ]

    return FindingReport.from_check_result_groups(results)


def create_review_input() -> AiEngineeringReviewInput:
    """Create complete structured input for the AI layer."""

    return AiEngineeringReviewInput.from_finding_report(
        report=create_demo_report(),
        project_name="ODS & HEX PUMP CONTROL PANEL",
        project_id="MAT-OPR-0626-CP0001-01",
        total_power_kw=12.5,
        rated_current_a=22.0,
        rated_voltage_v=400.0,
        assumptions=(
            ("Motor current checks use assumed cos(phi)=0.85 and efficiency=0.90."),
            ("Project current checks use assumed cos(phi)=0.85."),
            ("Development cable ampacity tables are not approved for design."),
            ("Voltage drop is a first-pass resistive calculation."),
        ),
    )


def print_review(
    review_input: AiEngineeringReviewInput,
    review: AiEngineeringReview,
) -> None:
    """Print one validated AI engineering review."""

    finding_lookup = {finding.finding_id: finding for finding in review_input.findings}

    print("AI ENGINEERING REVIEW")
    print("=" * 60)
    print()
    print(review.executive_summary)
    print()

    print("PRIORITY ORDER")
    print("=" * 60)

    for finding_id in review.priority_order:
        finding = finding_lookup[finding_id]

        print(
            f"{finding_id} | "
            f"{finding.severity} | "
            f"{finding.rule_code} | "
            f"{finding.circuit_name}"
        )

    print()
    print("FINDING EXPLANATIONS")
    print("=" * 60)

    for explanation in review.finding_explanations:
        finding = finding_lookup[explanation.finding_id]

        print(f"[{finding.severity}] {explanation.finding_id} {finding.rule_code}")
        print(f"  Circuit: {finding.circuit_name}")
        print(f"  Explanation: {explanation.explanation}")
        print(f"  Engineering impact: {explanation.engineering_impact}")
        print(f"  Next step: {explanation.next_step}")
        print()

    print("OVERALL RECOMMENDATIONS")
    print("=" * 60)

    for recommendation in review.overall_recommendations:
        print(f"- {recommendation}")

    print()
    print("LIMITATIONS")
    print("=" * 60)

    for limitation in review.limitations:
        print(f"- {limitation}")


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""

    parser = argparse.ArgumentParser(description="Run the AI engineering review demo.")

    parser.add_argument(
        "--live",
        action="store_true",
        help="Call the OpenAI API instead of using the offline reviewer.",
    )

    return parser.parse_args()


def main() -> None:
    """Run the offline or live AI engineering review."""

    arguments = parse_arguments()
    review_input = create_review_input()

    if arguments.live:
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY is required for live mode.")

        provider = OpenAiEngineeringReviewer()
    else:
        provider = DemoAiReviewer()

    service = AiEngineeringReviewService(provider=provider)

    review = service.create_review(review_input)

    print_review(
        review_input=review_input,
        review=review,
    )


if __name__ == "__main__":
    main()
