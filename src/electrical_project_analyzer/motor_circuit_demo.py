from pathlib import Path

from electrical_project_analyzer.drawing.motor_circuit_extractor import (
    extract_motor_circuits,
)
from electrical_project_analyzer.drawing.pdf_reader import PdfReader


def main() -> None:
    pdf_path = Path("data/sample_pdfs/test_drawing.pdf")

    reader = PdfReader(pdf_path)
    texts = reader.extract_words()

    circuits = extract_motor_circuits(texts)

    print()
    print("MOTOR CIRCUIT EXTRACTION")
    print("=" * 100)
    print(f"PDF: {pdf_path}")
    print(f"Detected motor circuits: {len(circuits)}")
    print()

    for circuit in circuits:
        print("-" * 100)
        print(f"Page: {circuit.page_number} | Circuit: {circuit.circuit_name}")
        print(
            f"Motor: {circuit.motor_tag} | "
            f"{circuit.motor_power_kw} kW | "
            f"{circuit.motor_current_a} A | "
            f"{circuit.motor_voltage_v} V"
        )
        print(
            f"Cable: {circuit.motor_cable_tag} | "
            f"{circuit.motor_cable_cores}x"
            f"{circuit.motor_cable_section_mm2} mm² | "
            f"{circuit.motor_cable_type}"
        )
        print(
            f"MCB: {circuit.mcb_tag} | "
            f"{circuit.mcb_curve}"
            f"{circuit.mcb_current_a} A | "
            f"{circuit.mcb_model}"
        )
        print(
            f"ELCB: {circuit.elcb_tag} | "
            f"{circuit.elcb_current_a} A | "
            f"{circuit.elcb_residual_current_ma} mA | "
            f"{circuit.elcb_model}"
        )
        print(
            f"VFD: {circuit.vfd_tag} | "
            f"{circuit.vfd_power_kw} kW | "
            f"{circuit.vfd_current_a} A | "
            f"{circuit.vfd_model}"
        )


if __name__ == "__main__":
    main()
