from pathlib import Path

from electrical_project_analyzer.calculations.cable_ampacity import (
    CableAmpacityTable,
    load_cable_ampacity_tables,
)
from electrical_project_analyzer.findings.finding_report import (
    FindingReport,
)
from electrical_project_analyzer.review.cable_check_context import (
    CableCheckContext,
)
from electrical_project_analyzer.review.cable_circuit_checks import (
    review_cable_circuit,
)
from electrical_project_analyzer.review.check_result import (
    CheckResult,
)
from electrical_project_analyzer.review.maintenance_switch_checks import (
    review_maintenance_switch,
)
from electrical_project_analyzer.review.motor_circuit_checks import (
    review_motor_circuit,
)
from electrical_project_analyzer.review.motor_protection_checks import (
    review_motor_protection,
)
from electrical_project_analyzer.review.project_power_checks import (
    review_project_power,
)
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)
from electrical_project_analyzer.review.rcd_checks import (
    review_rcd_protection,
)
from electrical_project_analyzer.review.vfd_protection_checks import (
    review_vfd_upstream_protection,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_AMPACITY_TABLE_PATH = (
    PROJECT_ROOT / "data" / "engineering" / "cable_ampacity_table.json"
)


class ProjectReviewRunner:
    """Run deterministic checks for extracted project data."""

    def __init__(
        self,
        ampacity_table_path: Path | None = None,
    ) -> None:
        table_path = (
            ampacity_table_path
            if ampacity_table_path is not None
            else DEFAULT_AMPACITY_TABLE_PATH
        )

        self._ampacity_tables: tuple[
            CableAmpacityTable,
            ...,
        ] = tuple(load_cable_ampacity_tables(table_path))

    def create_report(
        self,
        project_rating: object | None,
        motor_circuits: tuple[object, ...],
    ) -> FindingReport:
        """Create one finding report from all available checks."""

        result_groups: list[list[CheckResult]] = []

        for circuit in motor_circuits:
            result_groups.append(self._review_motor(circuit))

            result_groups.append(self._review_cable(circuit))

            result_groups.append(self._review_protection(circuit))

        if project_rating is not None:
            result_groups.append(
                self._review_project(
                    project_rating,
                    motor_circuits,
                )
            )

        return FindingReport.from_check_result_groups(*result_groups)

    def _review_motor(
        self,
        circuit: object,
    ) -> list[CheckResult]:
        """Run motor and VFD output-side checks."""

        return review_motor_circuit(circuit)

    def _review_cable(
        self,
        circuit: object,
    ) -> list[CheckResult]:
        """Run cable checks using currently available context."""

        context = CableCheckContext(
            installation_method=None,
            conductor_material=None,
            insulation_material=None,
            ambient_temperature_c=None,
            grouping_factor=None,
            loaded_conductors=None,
            cable_length_m=None,
        )

        return review_cable_circuit(
            circuit,
            context,
            self._ampacity_tables,
        )

    def _review_protection(
        self,
        circuit: object,
    ) -> list[CheckResult]:
        """Run upstream, RCD, switch, and overload checks."""

        context = ProtectionCheckContext()

        results: list[CheckResult] = []

        results.extend(
            review_vfd_upstream_protection(
                circuit,
                context,
            )
        )

        results.extend(
            review_rcd_protection(
                circuit,
                context,
            )
        )

        results.extend(
            review_maintenance_switch(
                circuit,
                context,
            )
        )

        results.extend(
            review_motor_protection(
                circuit,
                context,
            )
        )

        return results

    def _review_project(
        self,
        project_rating: object,
        motor_circuits: tuple[object, ...],
    ) -> list[CheckResult]:
        """Run project-level power and current checks."""

        return review_project_power(
            project_rating,
            motor_circuits,
        )
