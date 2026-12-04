from clarity_epp.utils.artifact import get_mix_sample_barcode


def test_get_mix_sample_barcode_converts_valid_numbers_and_ignores_invalid_numbers() -> None:
    artifact_samples = {
        ("sample-1", "Sample 1"): {"dx_monsternummer": "1234D567"},
        ("sample-2", "Sample 2"): {"dx_monsternummer": "D890"},
        ("sample-3", "Sample 3"): {"dx_monsternummer": "invalid"},
    }

    assert get_mix_sample_barcode(artifact_samples) == "34567D890"
