"""Utilities related to artifacts."""

import re


def get_mix_sample_barcode(artifact_samples: dict[tuple[str, str], dict[str, str | None]]) -> str:
    """Generate a shortened barcode name for the samples in a mixed artifact."""
    barcodes = []

    for sample_fields in artifact_samples.values():
        monster_number = sample_fields.get("dx_monsternummer", "")
        if not monster_number:
            continue
        if re.fullmatch(r"\d{4}D\d+", monster_number):
            barcodes.append(monster_number[2:4] + monster_number[5:])
        elif monster_number.startswith("D"):
            barcodes.append(monster_number)

    return "".join(barcodes)
