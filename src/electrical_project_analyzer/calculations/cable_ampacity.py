import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any


def _normalize_text(value: str) -> str:
    return value.strip().casefold()


def _convert_float_mapping(
    values: dict[str, Any],
) -> dict[float, float]:
    return {float(key): float(value) for key, value in values.items()}


@dataclass(frozen=True, slots=True)
class CableAmpacityTable:
    """One cable ampacity table for a defined installation condition."""

    table_id: str
    verification_status: str
    source_reference: str
    installation_method: str
    conductor_material: str
    insulation_material: str
    loaded_conductors: int
    reference_ambient_temperature_c: float
    ambient_temperature_factors: dict[float, float]
    ampacity_by_section_mm2: dict[float, float]

    def __post_init__(self) -> None:
        if not self.table_id.strip():
            raise ValueError("Cable ampacity table ID cannot be blank.")

        if self.loaded_conductors <= 0:
            raise ValueError("Loaded conductor count must be greater than zero.")

        if not self.ambient_temperature_factors:
            raise ValueError("At least one ambient temperature factor is required.")

        if not self.ampacity_by_section_mm2:
            raise ValueError("At least one cable section is required.")

        if any(value <= 0 for value in self.ambient_temperature_factors.values()):
            raise ValueError("Ambient temperature factors must be greater than zero.")

        if any(value <= 0 for value in self.ampacity_by_section_mm2.values()):
            raise ValueError("Ampacity values must be greater than zero.")

    def matches(
        self,
        installation_method: str,
        conductor_material: str,
        insulation_material: str,
        loaded_conductors: int,
    ) -> bool:
        """Return whether the table matches the requested conditions."""

        return (
            _normalize_text(self.installation_method)
            == _normalize_text(installation_method)
            and _normalize_text(self.conductor_material)
            == _normalize_text(conductor_material)
            and _normalize_text(self.insulation_material)
            == _normalize_text(insulation_material)
            and self.loaded_conductors == loaded_conductors
        )

    def get_base_ampacity(
        self,
        section_mm2: float,
    ) -> float | None:
        """Return the base ampacity for an exact cable section."""

        for (
            known_section,
            ampacity_a,
        ) in self.ampacity_by_section_mm2.items():
            if abs(known_section - section_mm2) < 1e-9:
                return ampacity_a

        return None

    def get_temperature_factor(
        self,
        ambient_temperature_c: float,
    ) -> float | None:
        """Return the correction factor for an exact temperature entry."""

        for (
            known_temperature,
            factor,
        ) in self.ambient_temperature_factors.items():
            if abs(known_temperature - ambient_temperature_c) < 1e-9:
                return factor

        return None


@dataclass(frozen=True, slots=True)
class AmpacityCalculation:
    """Calculated cable ampacity after correction factors."""

    table_id: str
    verification_status: str
    source_reference: str
    base_ampacity_a: float
    ambient_temperature_factor: float
    grouping_factor: float
    adjusted_ampacity_a: float


def load_cable_ampacity_tables(
    path: str | Path,
) -> list[CableAmpacityTable]:
    """Load cable ampacity tables from JSON."""

    file_path = Path(path)
    raw_data = json.loads(
        file_path.read_text(
            encoding="utf-8",
        )
    )
    raw_tables = raw_data.get("tables")

    if not isinstance(raw_tables, list):
        raise ValueError("Cable ampacity JSON must contain a tables list.")

    tables: list[CableAmpacityTable] = []

    for raw_table in raw_tables:
        if not isinstance(raw_table, dict):
            raise ValueError("Each cable ampacity table must be an object.")

        temperature_factors = raw_table.get("ambient_temperature_factors")
        section_ampacities = raw_table.get("ampacity_by_section_mm2")

        if not isinstance(
            temperature_factors,
            dict,
        ):
            raise ValueError("Ambient temperature factors must be an object.")

        if not isinstance(
            section_ampacities,
            dict,
        ):
            raise ValueError("Section ampacities must be an object.")

        tables.append(
            CableAmpacityTable(
                table_id=str(raw_table["table_id"]),
                verification_status=str(raw_table["verification_status"]),
                source_reference=str(raw_table["source_reference"]),
                installation_method=str(raw_table["installation_method"]),
                conductor_material=str(raw_table["conductor_material"]),
                insulation_material=str(raw_table["insulation_material"]),
                loaded_conductors=int(raw_table["loaded_conductors"]),
                reference_ambient_temperature_c=float(
                    raw_table["reference_ambient_temperature_c"]
                ),
                ambient_temperature_factors=(
                    _convert_float_mapping(temperature_factors)
                ),
                ampacity_by_section_mm2=(_convert_float_mapping(section_ampacities)),
            )
        )

    return tables


def find_matching_ampacity_table(
    tables: Iterable[CableAmpacityTable],
    installation_method: str,
    conductor_material: str,
    insulation_material: str,
    loaded_conductors: int,
) -> CableAmpacityTable | None:
    """Find the first table matching all installation conditions."""

    return next(
        (
            table
            for table in tables
            if table.matches(
                installation_method=installation_method,
                conductor_material=conductor_material,
                insulation_material=insulation_material,
                loaded_conductors=loaded_conductors,
            )
        ),
        None,
    )


def calculate_adjusted_ampacity(
    table: CableAmpacityTable,
    section_mm2: float,
    ambient_temperature_c: float,
    grouping_factor: float,
) -> AmpacityCalculation:
    """Apply ambient temperature and grouping factors."""

    if section_mm2 <= 0:
        raise ValueError("Cable section must be greater than zero.")

    if not 0 < grouping_factor <= 1:
        raise ValueError("Grouping factor must be greater than zero and at most one.")

    base_ampacity_a = table.get_base_ampacity(section_mm2)

    if base_ampacity_a is None:
        raise ValueError(
            f"Cable section {section_mm2:g} mm2 is not in table {table.table_id}."
        )

    temperature_factor = table.get_temperature_factor(ambient_temperature_c)

    if temperature_factor is None:
        raise ValueError(
            f"Ambient temperature "
            f"{ambient_temperature_c:g} C "
            f"is not in table {table.table_id}."
        )

    adjusted_ampacity_a = base_ampacity_a * temperature_factor * grouping_factor

    return AmpacityCalculation(
        table_id=table.table_id,
        verification_status=(table.verification_status),
        source_reference=table.source_reference,
        base_ampacity_a=base_ampacity_a,
        ambient_temperature_factor=(temperature_factor),
        grouping_factor=grouping_factor,
        adjusted_ampacity_a=adjusted_ampacity_a,
    )
