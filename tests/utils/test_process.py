import pytest
from s4.clarity.artifact import Artifact
from s4.clarity.process import Process

from clarity_epp.utils.process import get_artifact_containers_from_process, get_artifact_samples_from_process


class TestGetArtifactContainersFromProcess:
    """Tests for grouping process output artifacts by container and placement."""

    @pytest.mark.parametrize(
        ("format_placement_to_position", "expected_placement"),
        [
            (True, ["A1", "B1"]),
            (False, ["A:1", "B:1"]),
        ],
        ids=["test_position_format", "test_original_placement_format"],
    )
    def test_placement_format_matches_requested_option(
        self,
        format_placement_to_position: bool,
        expected_placement: list[str],
        process_data_well_plate: Process,
        artifacts_by_limsid_well_plate: dict[str, Artifact],
    ) -> None:
        """Verify plate placements use the requested format."""
        artifact_containers = get_artifact_containers_from_process(
            process_data_well_plate, format_placement_to_position=format_placement_to_position
        )
        assert artifact_containers == {
            ("27-1438", "Plate 27-1438"): {
                expected_placement[0]: artifacts_by_limsid_well_plate["PLATE_SAMPLE_A"],
                expected_placement[1]: artifacts_by_limsid_well_plate["PLATE_SAMPLE_B"],
            }
        }

    def test_single_artifact_is_grouped_by_container_and_placement(
        self,
        process_data_tube: Process,
        artifact_by_limsid_tube: Artifact,
    ) -> None:
        artifact_containers = get_artifact_containers_from_process(process_data_tube)

        assert artifact_containers == {("27-1", "Tube 27-1"): {"1:1": artifact_by_limsid_tube}}

    def test_multiple_artifacts_are_grouped_by_container_and_placement(
        self,
        process_data_well_plate: Process,
        artifacts_by_limsid_well_plate: dict[str, Artifact],
    ) -> None:
        artifact_containers = get_artifact_containers_from_process(process_data_well_plate)

        assert artifact_containers == {
            ("27-1438", "Plate 27-1438"): {
                "A:1": artifacts_by_limsid_well_plate["PLATE_SAMPLE_A"],
                "B:1": artifacts_by_limsid_well_plate["PLATE_SAMPLE_B"],
            }
        }

    def test_artifacts_in_multiple_containers_are_grouped_separately(
        self,
        process_data_tubes: Process,
        artifacts_by_limsid_tubes: dict[str, Artifact],
    ) -> None:
        artifact_containers = get_artifact_containers_from_process(process_data_tubes)

        assert artifact_containers == {
            ("27-1", "Tube 27-1"): {"1:1": artifacts_by_limsid_tubes["TUBE_SAMPLE_1"]},
            ("27-2", "Tube 27-2"): {"1:1": artifacts_by_limsid_tubes["TUBE_SAMPLE_2"]},
        }

    def test_artifact_labels_only_returns_artifact_ids_and_names(
        self,
        process_data_well_plate: Process,
    ) -> None:
        artifact_containers = get_artifact_containers_from_process(process_data_well_plate, artifact_labels_only=True)

        assert artifact_containers == {
            ("27-1438", "Plate 27-1438"): {
                "A:1": ("PLATE_SAMPLE_A", "Plate Sample A"),
                "B:1": ("PLATE_SAMPLE_B", "Plate Sample B"),
            }
        }


class TestGetArtifactSamplesFromProcess:
    def test_all_fields_are_returned_for_single_sample(self, process_data_tube: Process) -> None:
        artifact = process_data_tube.outputs[0]
        sample = artifact.samples[0]
        artifact_samples = get_artifact_samples_from_process(process_data_tube)

        assert artifact_samples == {
            artifact.limsid: {
                (sample.limsid, sample.name): {
                    "dx_monsternummer": sample.get("Dx Monsternummer"),
                    "dx_fractienummer": sample.get("Dx Fractienummer"),
                    "name": sample.get("name"),
                }
            }
        }

    def test_monsternummer_is_returned_for_multiple_samples(self, process_data_single_artifact_mix_samples: Process) -> None:
        artifact = process_data_single_artifact_mix_samples.outputs[0]
        first_sample, second_sample = artifact.samples
        artifact_samples = get_artifact_samples_from_process(
            process_data_single_artifact_mix_samples, fields=["Dx Monsternummer"]
        )

        samples = artifact_samples[artifact.limsid]
        assert (first_sample.limsid, first_sample.name) in samples
        assert (second_sample.limsid, second_sample.name) in samples
        assert set(samples[(first_sample.limsid, first_sample.name)]) == {"dx_monsternummer"}
        assert set(samples[(second_sample.limsid, second_sample.name)]) == {"dx_monsternummer"}
        assert samples[(first_sample.limsid, first_sample.name)]["dx_monsternummer"] == first_sample.get("Dx Monsternummer")
        assert samples[(second_sample.limsid, second_sample.name)]["dx_monsternummer"] == second_sample.get("Dx Monsternummer")

    @pytest.mark.parametrize(
        ("fields", "expected_fields"),
        [
            pytest.param(["Missing Field"], {"missing_field": None}, id="missing-field"),
            pytest.param([], {}, id="empty-fields"),
        ],
    )
    def test_requested_fields_are_mapped(
        self,
        process_data_tube: Process,
        fields: list[str],
        expected_fields: dict[str, str | None],
    ) -> None:
        artifact = process_data_tube.outputs[0]
        sample = artifact.samples[0]

        artifact_samples = get_artifact_samples_from_process(process_data_tube, fields=fields)

        assert artifact_samples == {artifact.limsid: {(sample.limsid, sample.name): expected_fields}}
