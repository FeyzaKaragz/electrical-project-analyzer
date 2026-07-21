from dataclasses import dataclass
from typing import Any

from electrical_project_analyzer.findings.engineering_finding import (
    EngineeringFinding,
)
from electrical_project_analyzer.findings.finding_report import FindingReport


@dataclass(frozen=True, slots=True)
class AiFindingInput:
    """One deterministic finding prepared for the AI layer."""

    finding_id: str
    rule_code: str
    severity: str
    message: str
    page_number: int | None
    circuit_name: str | None
    actual_value: str | int | float | None
    expected_value: str | int | float | None
    recommendation: str | None

    @classmethod
    def from_engineering_finding(
        cls,
        finding: EngineeringFinding,
        finding_id: str,
    ) -> "AiFindingInput":
        """Create an AI input finding from a normalized finding."""

        return cls(
            finding_id=finding_id,
            rule_code=finding.rule_code,
            severity=finding.severity.value,
            message=finding.message,
            page_number=finding.page_number,
            circuit_name=finding.circuit_name,
            actual_value=finding.actual_value,
            expected_value=finding.expected_value,
            recommendation=finding.recommendation,
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert the finding into a JSON-compatible dictionary."""

        return {
            "finding_id": self.finding_id,
            "rule_code": self.rule_code,
            "severity": self.severity,
            "message": self.message,
            "page_number": self.page_number,
            "circuit_name": self.circuit_name,
            "actual_value": self.actual_value,
            "expected_value": self.expected_value,
            "recommendation": self.recommendation,
        }


@dataclass(frozen=True, slots=True)
class AiEngineeringReviewInput:
    """Structured deterministic data supplied to an AI reviewer."""

    project_name: str | None
    project_id: str | None
    total_power_kw: float | None
    rated_current_a: float | None
    rated_voltage_v: float | None
    total_count: int
    pass_count: int
    warning_count: int
    error_count: int
    review_count: int
    findings: tuple[AiFindingInput, ...]
    assumptions: tuple[str, ...]

    @classmethod
    def from_finding_report(
        cls,
        report: FindingReport,
        project_name: str | None = None,
        project_id: str | None = None,
        total_power_kw: float | None = None,
        rated_current_a: float | None = None,
        rated_voltage_v: float | None = None,
        assumptions: tuple[str, ...] = (),
    ) -> "AiEngineeringReviewInput":
        """Create structured AI input from a finding report."""

        findings = tuple(
            AiFindingInput.from_engineering_finding(
                finding=finding,
                finding_id=f"F{index:04d}",
            )
            for index, finding in enumerate(
                report.findings,
                start=1,
            )
        )

        summary = report.summary

        return cls(
            project_name=project_name,
            project_id=project_id,
            total_power_kw=total_power_kw,
            rated_current_a=rated_current_a,
            rated_voltage_v=rated_voltage_v,
            total_count=summary.total_count,
            pass_count=summary.pass_count,
            warning_count=summary.warning_count,
            error_count=summary.error_count,
            review_count=summary.review_count,
            findings=findings,
            assumptions=assumptions,
        )

    @property
    def actionable_finding_ids(self) -> tuple[str, ...]:
        """Return IDs of non-PASS findings."""

        return tuple(
            finding.finding_id
            for finding in self.findings
            if finding.severity != "PASS"
        )

    @property
    def severity_by_finding_id(self) -> dict[str, str]:
        """Return severity lookup data for validation."""

        return {finding.finding_id: finding.severity for finding in self.findings}

    def to_dict(self) -> dict[str, Any]:
        """Convert the complete input into a JSON-compatible dictionary."""

        return {
            "project": {
                "project_name": self.project_name,
                "project_id": self.project_id,
                "total_power_kw": self.total_power_kw,
                "rated_current_a": self.rated_current_a,
                "rated_voltage_v": self.rated_voltage_v,
            },
            "finding_summary": {
                "total_count": self.total_count,
                "pass_count": self.pass_count,
                "warning_count": self.warning_count,
                "error_count": self.error_count,
                "review_count": self.review_count,
            },
            "findings": [finding.to_dict() for finding in self.findings],
            "assumptions": list(self.assumptions),
        }
