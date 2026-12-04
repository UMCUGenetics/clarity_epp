"""Action to export labels."""

from typing import Annotated

import typer

from clarity_epp.core.templates import render_template
from clarity_epp.services.clarity import ClarityFactory
from clarity_epp.utils.artifact import get_mix_sample_barcode
from clarity_epp.utils.process import get_artifact_containers_from_process, get_artifact_samples_from_process

cli = typer.Typer(no_args_is_help=True)


def get_container_labels(
    artifact_containers: dict[tuple[str, str], dict[str, tuple[str, str]]],
    with_artifacts: bool,
    description: str | None = None,
) -> list[dict[str, str]]:
    """Get container artifact labels for given containers.

    Args:
        artifact_containers:
            Dictionary with container IDs as keys and dictionaries of container positions and Artifact labels as values.
        with_artifacts: Whether output should include linked artifact labels.
        description: Custom description to include in the output. Defaults to None.

    Returns:
        List of dictionaries with artifact name, container name, and description.
    """
    descriptions = description.split(",") if description and "," in description else None

    artifact_container_labels = []
    containers_added = set()
    list_artifact_container_ids = list(artifact_containers)

    for index, (container_id, container_name) in enumerate(sorted(list_artifact_container_ids, reverse=True)):
        for artifact_labels in artifact_containers[(container_id, container_name)].values():
            if not with_artifacts and container_id in containers_added:
                continue
            containers_added.add(container_id)
            artifact_container_labels.append(
                {
                    "artifact_name": artifact_labels[1],
                    "container_name": container_name,
                    "description": (descriptions[index] if descriptions else description),
                }
            )
    return artifact_container_labels


def get_labels_nunc_sample(
    artifact_placement_container: dict[tuple[str, str], dict[str, tuple[str, str]]],
    artifact_id_sample_fields: dict[str, dict[tuple[str, str], dict[str, str | None]]],
) -> list[dict[str, str | None]]:
    """Build Nunc sample label data from native artifact and sample mappings."""
    artifact_container_labels = []
    list_artifact_container_ids = list(artifact_placement_container)

    for container_id, container_name in sorted(list_artifact_container_ids, reverse=True):
        for placement, artifact_labels in artifact_placement_container[(container_id, container_name)].items():
            artifact_id, artifact_name = artifact_labels

            artifact_samples = artifact_id_sample_fields.get(artifact_id, {})
            if len(artifact_samples) > 1:
                sample_name = get_mix_sample_barcode(artifact_samples)
            else:
                sample_fields = next(iter(artifact_samples.values()), {})
                sample_name = sample_fields.get("dx_fractienummer", None)

            artifact_container_labels.append(
                {
                    "sample": sample_name,
                    "artifact_name": artifact_name,
                    "container_name": container_name,
                    "placement": placement,
                }
            )

    return artifact_container_labels


@cli.command()
def export_labels_container(
    process_id: str,
    with_artifacts: bool = False,
    description: str | None = None,
    output_file: Annotated[typer.FileTextWrite, typer.Argument()] = "/dev/stdout",
) -> None:
    """Export container labels using predefined templates.

    Args:
        process_id: Clarity's Process ID to use
        with_artifacts (optional): Whether output should include linked artifact labels. Defaults to False.
        description (optional): Custom description to include in the output. Defaults to None.
        output_file (optional): Output file location to send rendered output to. Defaults to "/dev/stdout".
    """
    clarity = ClarityFactory.get_instance()
    process = clarity.processes.from_limsid(process_id)

    artifact_placement_container = get_artifact_containers_from_process(
        process,
        format_placement_to_position=True,
        artifact_labels_only=True,
    )
    artifact_container_labels = get_container_labels(artifact_placement_container, with_artifacts, description)

    if with_artifacts:
        template_to_use = "instruments/label_printer_container_sample.tsv"
    else:
        template_to_use = "instruments/label_printer_container.tsv"

    output_file.write(
        render_template(
            template_to_use,
            artifacts=artifact_container_labels,
            include_description=bool(description),
        )
    )


@cli.command()
def export_labels_nunc(
    process_id: str,
    output_file: Annotated[typer.FileTextWrite, typer.Argument()] = "/dev/stdout",
) -> None:
    """Export container labels using predefined templates.

    Args:
        process_id: Clarity's Process ID to use
        output_file (optional): Output file location to send rendered output to. Defaults to "/dev/stdout".
    """
    clarity = ClarityFactory.get_instance()
    process = clarity.processes.from_limsid(process_id)

    artifact_placement_container = get_artifact_containers_from_process(
        process,
        format_placement_to_position=True,
        artifact_labels_only=True,
    )
    artifact_id_sample_fields = get_artifact_samples_from_process(process)
    artifact_container_labels = get_labels_nunc_sample(artifact_placement_container, artifact_id_sample_fields)

    output_file.write(
        render_template(
            "instruments/label_printer_nunc_sample.tsv",
            artifacts=artifact_container_labels,
        )
    )
