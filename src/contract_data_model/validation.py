"""Check a JSON value against a type in the data model.

Needs ``jsonschema`` (the ``validate`` extra). Keys a type does not declare
are accepted: a newer producer may add optional keys.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from typing import Any

from contract_data_model.schema import schema_for


@dataclass(frozen=True)
class SchemaViolation:
    """One way a value differs from its type."""

    path: str
    """Where in the value, as a JSON pointer ("" is the value itself)."""
    message: str

    def __str__(self) -> str:
        return f"{self.path or '<root>'}: {self.message}"


class DataModelValidationError(ValueError):
    """A value does not match the type it was checked against."""

    def __init__(self, type_name: str, violations: list[SchemaViolation]) -> None:
        self.type_name = type_name
        self.violations = violations
        details = "; ".join(str(violation) for violation in violations)
        super().__init__(f"Not a valid {type_name}: {details}")


@cache
def _validator(type_name: str) -> Any:
    from jsonschema import Draft202012Validator

    return Draft202012Validator(schema_for(type_name))


def violations(instance: Any, type_name: str) -> list[SchemaViolation]:
    """Every way ``instance`` differs from ``type_name``; empty when it conforms."""
    # Python maps can mix integer and string IDs before JSON serialization.
    errors = sorted(
        _validator(type_name).iter_errors(instance),
        key=lambda error: [(isinstance(part, str), part) for part in error.path],
    )
    return [
        SchemaViolation(
            # RFC 6901 escapes each key before joining the path segments.
            path="".join(
                "/" + str(part).replace("~", "~0").replace("/", "~1") for part in error.path
            ),
            message=error.message,
        )
        for error in errors
    ]


def validate(instance: Any, type_name: str) -> None:
    """Raise :class:`DataModelValidationError` unless ``instance`` is a ``type_name``."""
    found = violations(instance, type_name)
    if found:
        raise DataModelValidationError(type_name, found)


_ARCHIVE_TYPES = {
    "1.0": "OpenContractsExportDataJsonPythonType",
    "2.0": "OpenContractsExportDataJsonV2Type",
    "3.0": "OpenContractsExportDataJsonPythonTypeV3",
}


def validate_archive(
    instance: Any, *, expected_version: str | None = None, check_relationships: bool = False
) -> None:
    """Check an archive's version and shape, optionally requiring a complete corpus.

    The schemas allow extra keys, so matching a schema alone cannot determine
    the archive version. Older V1 archives may need defaults before validation.
    """
    if not isinstance(instance, dict):
        raise DataModelValidationError("archive", [SchemaViolation("", "Expected an object")])
    version = instance.get("version", "1.0")
    if not isinstance(version, str) or version not in _ARCHIVE_TYPES:
        error = SchemaViolation("/version", f"Unsupported archive version {version!r}")
        raise DataModelValidationError("archive", [error])
    if expected_version is not None and version != expected_version:
        error = SchemaViolation("/version", f"Expected {expected_version!r}, got {version!r}")
        raise DataModelValidationError("archive", [error])

    type_name = _ARCHIVE_TYPES[version]
    validate(instance, type_name)
    if not check_relationships or version == "1.0" or not instance["relationships"]:
        return

    # OpenContracts combines document maps for cross-document relationships.
    # JSON keys collapse integer and string spellings of the same ID.
    groups = [doc["labelled_text"] for doc in instance["annotated_docs"].values()]
    groups.extend(
        shared["structural_annotations"]
        for shared in instance["structural_annotation_sets"].values()
    )
    counts: dict[str, int] = {}
    for group in groups:
        for annotation in group:
            if annotation["id"] is not None:
                key = str(annotation["id"])
                counts[key] = counts.get(key, 0) + 1

    errors = []
    for i, rel in enumerate(instance["relationships"]):
        for field in ("source_annotation_ids", "target_annotation_ids"):
            for j, ref in enumerate(rel[field]):
                count = counts.get(str(ref), 0)
                if count != 1:
                    errors.append(
                        SchemaViolation(
                            f"/relationships/{i}/{field}/{j}",
                            f"Annotation ID {ref!r} resolves to {count} annotations",
                        )
                    )
    if errors:
        raise DataModelValidationError(type_name, errors)
