from PySide6.QtWidgets import (
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.ai.review_output import (
    AiEngineeringReview,
)


class AiReviewWidget(QWidget):
    """Display one validated AI engineering review."""

    def __init__(self) -> None:
        super().__init__()

        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setPlainText("No AI review has been generated.")

        layout = QVBoxLayout(self)
        layout.addWidget(self.text_edit)

    def set_busy(self) -> None:
        """Display AI review progress."""

        self.text_edit.setPlainText("Generating AI engineering review...")

    def set_error(
        self,
        message: str,
    ) -> None:
        """Display an AI error without affecting deterministic results."""

        self.text_edit.setPlainText(f"AI review failed.\n\n{message}")

    def set_review(
        self,
        review_input: AiEngineeringReviewInput,
        review: AiEngineeringReview,
    ) -> None:
        """Display a validated structured AI review."""

        finding_lookup = {
            finding.finding_id: finding for finding in review_input.findings
        }

        lines = [
            "EXECUTIVE SUMMARY",
            "=" * 60,
            review.executive_summary,
            "",
            "PRIORITY ORDER",
            "=" * 60,
        ]

        for finding_id in review.priority_order:
            finding = finding_lookup[finding_id]

            lines.append(
                f"{finding_id} | "
                f"{finding.severity} | "
                f"{finding.rule_code} | "
                f"{finding.circuit_name or '-'}"
            )

        lines.extend(
            (
                "",
                "FINDING EXPLANATIONS",
                "=" * 60,
            )
        )

        for narrative in review.finding_explanations:
            finding = finding_lookup[narrative.finding_id]

            lines.extend(
                (
                    (
                        f"[{finding.severity}] "
                        f"{narrative.finding_id} "
                        f"{finding.rule_code}"
                    ),
                    (f"Circuit: {finding.circuit_name or '-'}"),
                    (f"Explanation: {narrative.explanation}"),
                    (f"Engineering impact: {narrative.engineering_impact}"),
                    (f"Next step: {narrative.next_step}"),
                    "",
                )
            )

        lines.extend(
            (
                "OVERALL RECOMMENDATIONS",
                "=" * 60,
            )
        )

        for recommendation in review.overall_recommendations:
            lines.append(f"- {recommendation}")

        lines.extend(
            (
                "",
                "LIMITATIONS",
                "=" * 60,
            )
        )

        for limitation in review.limitations:
            lines.append(f"- {limitation}")

        self.text_edit.setPlainText("\n".join(lines))
