"""Utilities related to Process.

A process is defined as a lab procedure that has been configured and included as part of a protocol.
The Clarity LIMS terminology equivalent is 'Step'. All steps have a master step as their foundation.
"""

from s4.clarity.artifact import Artifact
from s4.clarity.process import Process


def get_well_plate_from_process(process: Process) -> dict[str, Artifact]:
    """Get well plate artifacts for a given process.

    Args:
        process: Clarity process object.

    Returns:
        Dictionary with well positions as keys and Artifacts as values.

    """
    well_plate = get_artifact_containers_from_process(process, format_placement_to_position=True)
    if len(well_plate) != 1:
        raise ValueError(f"Expected one container, but found {len(well_plate)} containers in process {process.limsid}.")
    return well_plate.values()


def get_artifact_containers_from_process(
    process: Process, format_placement_to_position: bool = False, artifact_labels_only: bool = False
) -> dict[tuple[str, str], dict[str, Artifact | tuple[str, str]]]:
    """Get containers from artifacts in a given process.

    Args:
        process: Clarity process object.
        format_placement_to_position: Format placement to well  well position "A1" (True) or keep original placement format
        "A:1" (False).
        artifact_labels_only: Return artifact ID and name tuples instead of Artifact objects.

    Returns:
        Dictionary keyed by container ID and name, with placements mapped to Artifacts or (artifact ID, artifact name) tuples.
    """
    artifact_containers = {}
    for artifact in process.outputs:
        container_id = artifact.container.limsid
        container_name = artifact.container.name
        if (container_id, container_name) not in artifact_containers:
            artifact_containers[(container_id, container_name)] = {}

        if format_placement_to_position:
            placement = "".join(artifact.location_value.split(":"))
        else:
            placement = artifact.location_value
        if artifact_labels_only:
            artifact_containers[(container_id, container_name)][placement] = (artifact.limsid, artifact.name)
        else:
            artifact_containers[(container_id, container_name)][placement] = artifact

    return artifact_containers


def get_artifact_samples_from_process(
    process: Process, fields: list[str] | None = None
) -> dict[str, dict[tuple[str, str], dict[str, str | None]]]:
    """Get selected sample fields for each artifact in a process."""
    if fields is None:
        fields = ["Dx Monsternummer", "Dx Fractienummer", "name"]

    artifact_samples = {}
    for artifact in process.outputs:
        sample_fields = {}
        for sample in artifact.samples:
            sample_field_values = {}
            for field in fields:
                field_name = field.replace(" ", "_").lower()
                sample_field_values[field_name] = sample.get(field, None)
            sample_fields[(sample.limsid, sample.name)] = sample_field_values
        artifact_samples[artifact.limsid] = sample_fields

    return artifact_samples
