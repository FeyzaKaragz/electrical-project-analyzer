import pytest

from electrical_project_analyzer.domain.cable import (
    Cable,
    CableInsulation,
    ConductorMaterial,
)


def test_cable_creation() -> None:
    cable = Cable(
        tag="-W1",
        cores=4,
        section_mm2=4.0,
        material=ConductorMaterial.COPPER,
        insulation=CableInsulation.XLPE,
        length_m=38.0,
        cable_type="N2XH-J",
    )

    assert cable.tag == "-W1"
    assert cable.cores == 4
    assert cable.section_mm2 == 4.0
    assert cable.length_m == 38.0


def test_zero_section_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="Cable section must be greater than zero",
    ):
        Cable(
            tag="-W1",
            cores=4,
            section_mm2=0,
            material=ConductorMaterial.COPPER,
            insulation=CableInsulation.XLPE,
        )


def test_negative_length_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="Cable length must be greater than zero",
    ):
        Cable(
            tag="-W1",
            cores=4,
            section_mm2=4,
            material=ConductorMaterial.COPPER,
            insulation=CableInsulation.XLPE,
            length_m=-10,
        )
