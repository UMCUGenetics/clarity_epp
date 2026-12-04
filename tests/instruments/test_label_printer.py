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


# Sample fields test data
SINGLE_SAMPLE_FIELDS = {("sample-1", "Sample 1"): {"dx_fractienummer": "fraction-1"}}
MIXED_SAMPLE_FIELDS = {
    ("sample-1", "Sample 1"): {"dx_monsternummer": "1234D567"},
    ("sample-2", "Sample 2"): {"dx_monsternummer": "D890"},
}
SAMPLE_FIELDS_WITHOUT_FRACTION_NUMBER = {("sample-1", "Sample 1"): {"dx_monsternummer": "1234D567"}}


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


class TestGetLabelsNuncSample:
    @pytest.mark.parametrize(
        ("sample_fields", "expected_sample"),
        [
            pytest.param(SINGLE_SAMPLE_FIELDS, "fraction-1", id="single-sample"),
            pytest.param(MIXED_SAMPLE_FIELDS, "34567D890", id="mixed-samples"),
            pytest.param(None, None, id="sample-mapping-missing"),
            pytest.param({}, None, id="sample-mapping-empty"),
            pytest.param(SAMPLE_FIELDS_WITHOUT_FRACTION_NUMBER, None, id="fraction-number-missing"),
        ],
    )
    def test_sample_data_produces_expected_sample_label(
        self,
        sample_fields: dict[tuple[str, str], dict[str, str | None]] | None,
        expected_sample: str | None,
    ) -> None:
        artifact_placement_container = {
            ("container-1", "Tube 1"): {"1:1": ("artifact-1", "Artifact 1")},
        }
        artifact_id_sample_fields = {} if sample_fields is None else {"artifact-1": sample_fields}

        labels = label_printer.get_labels_nunc_sample(artifact_placement_container, artifact_id_sample_fields)

        assert labels == [
            {
                "sample": expected_sample,
                "artifact_name": "Artifact 1",
                "container_name": "Tube 1",
                "placement": "1:1",
            }
        ]

    def test_empty_input_returns_no_labels(self) -> None:
        assert label_printer.get_labels_nunc_sample({}, {}) == []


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


def test_export_labels_nunc_uses_template_and_writes_rendered_labels(clarity_mock: MagicMock) -> None:
    output_file = StringIO()
    with (
        patch("clarity_epp.instruments.label_printer.ClarityFactory.get_instance", return_value=clarity_mock),
        patch("clarity_epp.instruments.label_printer.render_template", return_value="rendered labels") as render_template,
    ):
        label_printer.export_labels_nunc("process_id_lorem_ipsum", output_file=output_file)

    render_template.assert_called_once()
    assert render_template.call_args.args[0] == "instruments/label_printer_nunc_sample.tsv"
    assert output_file.getvalue() == "rendered labels"
