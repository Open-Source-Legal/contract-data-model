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
