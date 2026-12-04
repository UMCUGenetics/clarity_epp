from io import StringIO
from unittest.mock import MagicMock, patch

import pytest
from pytest_unordered import unordered

from clarity_epp.instruments import label_printer

# Artifact and containers test data
ONE_CONTAINER_TWO_ARTIFACTS = {
    ("27-1438", "Well Plate 27-1438"): {
        "A:1": ("PLATE_SAMPLE_1", "Well Plate Sample 1"),
        "B:1": ("PLATE_SAMPLE_2", "Well Plate Sample 2"),
    },
}
ONE_CONTAINER_ARTIFACT = {("container-1", "Tube 1"): {"1:1": ("artifact-1", "Artifact 1")}}
TWO_CONTAINER_ARTIFACTS = {
    ("container-1", "Tube 1"): {"1:1": ("artifact-1", "Artifact 1")},
    ("container-2", "Tube 2"): {"1:1": ("artifact-2", "Artifact 2")},
}


class TestGetContainerLabels:
    @pytest.mark.parametrize(
        ("artifact_containers", "with_artifacts", "expected_count", "expected_artifact_names"),
        [
            pytest.param(
                ONE_CONTAINER_ARTIFACT, True, 1, {"Artifact 1"}, id="include_artifacts_single_container_single_artifact"
            ),
            pytest.param(ONE_CONTAINER_ARTIFACT, False, 1, None, id="container_only_single_container_single_artifact"),
            pytest.param(
                ONE_CONTAINER_TWO_ARTIFACTS,
                True,
                2,
                {"Artifact 1", "Artifact 2"},
                id="include_artifacts_single_container_two_artifacts",
            ),
            pytest.param(
                ONE_CONTAINER_TWO_ARTIFACTS,
                False,
                1,
                None,
                id="container_only_single_container_two_artifacts",
            ),
            pytest.param(
                TWO_CONTAINER_ARTIFACTS,
                True,
                2,
                {"Artifact 1", "Artifact 2"},
                id="include_artifacts_two_containers_single_artifact_each",
            ),
            pytest.param(
                TWO_CONTAINER_ARTIFACTS,
                False,
                2,
                None,
                id="container_only_two_containers_single_artifact_each",
            ),
        ],
    )
    def test_artifact_option_controls_number_of_labels(
        self,
        artifact_containers: dict[tuple[str, str], dict[str, tuple[str, str]]],
        with_artifacts: bool,
        expected_count: int,
        expected_artifact_names: set[str] | None,
    ) -> None:
        labels = label_printer.get_container_labels(
            artifact_containers,
            with_artifacts=with_artifacts,
        )

        assert len(labels) == expected_count
        assert {label["container_name"] for label in labels} == {"Plate 1"}
        if expected_artifact_names is not None:
            assert {label["artifact_name"] for label in labels} == expected_artifact_names

    @pytest.mark.parametrize(
        ("artifact_containers", "description", "expected_descriptions"),
        [
            pytest.param(
                ONE_CONTAINER_ARTIFACT,
                "single description",
                {"Tube 1": "single description"},
                id="one-description",
            ),
            pytest.param(
                ONE_CONTAINER_TWO_ARTIFACTS,
                "single description",
                {"Well Plate 27-1438": "single description"},
                id="one-description",
            ),
            pytest.param(
                TWO_CONTAINER_ARTIFACTS,
                "description-1,description-2",
                {"Tube 1": "description-1", "Tube 2": "description-2"},
                id="one-description-per-container",
            ),
        ],
    )
    def test_descriptions_are_applied_to_their_containers(
        self,
        artifact_containers: dict[tuple[str, str], dict[str, tuple[str, str]]],
        description: str,
        expected_descriptions: dict[str, str],
    ) -> None:
        labels = label_printer.get_container_labels(
            artifact_containers,
            with_artifacts=True,
            description=description,
        )

        actual_descriptions = [(label["container_name"], label["description"]) for label in labels]
        assert actual_descriptions == unordered(list(expected_descriptions.items()))

    def test_too_few_comma_separated_descriptions_raise_index_error(self) -> None:
        container_1 = ("27-1", "Tube 27-1")
        container_2 = ("27-2", "Tube 27-2")
        container_3 = ("27-3", "Tube 27-3")
        artifact = ("TUBE_SAMPLE_1", "Tube Sample 1")

        with pytest.raises(IndexError):
            label_printer.get_container_labels(
                {
                    container_1: {"1:1": artifact},
                    container_2: {"1:1": artifact},
                    container_3: {"1:1": artifact},
                },
                with_artifacts=True,
                description="description-1,description-2",
            )

    def test_empty_input_returns_no_labels(self) -> None:
        assert label_printer.get_container_labels({}, with_artifacts=True) == []


@pytest.mark.parametrize(
    ("with_artifacts", "expected_template"),
    [
        (False, "instruments/label_printer_container.tsv"),
        (True, "instruments/label_printer_container_sample.tsv"),
    ],
    ids=["without_artifacts", "with_artifacts"],
)
def test_export_labels_container_selects_correct_template(
    clarity_mock: MagicMock,
    with_artifacts: bool,
    expected_template: str,
) -> None:
    output_file = StringIO()
    with (
        patch("clarity_epp.instruments.label_printer.ClarityFactory.get_instance", return_value=clarity_mock),
        patch(
            "clarity_epp.instruments.label_printer.render_template",
            return_value="rendered labels",
        ) as render_template,
    ):
        label_printer.export_labels_container(
            process_id="process_id_lorem_ipsum",
            with_artifacts=with_artifacts,
            output_file=output_file,
        )

    render_template.assert_called_once()
    assert render_template.call_args.args[0] == expected_template
    assert output_file.getvalue() == "rendered labels"
