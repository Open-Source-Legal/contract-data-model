"""The data model as JSON Schema (draft 2020-12).

The schema is generated from the types and shipped with the package, so
reading it needs nothing beyond the standard library. Every exported type is
a definition in one document; :func:`schema_for` gives a schema that
validates a single type.

Regenerate the shipped file after changing a type (needs the ``schema``
extra)::

    python -m contract_data_model.schema --write
"""

from __future__ import annotations

import argparse
import enum
import json
import sys
from functools import cache
from importlib import resources
from typing import Any

from typing_extensions import is_typeddict

import contract_data_model

SCHEMA_DIALECT = "https://json-schema.org/draft/2020-12/schema"
SCHEMA_ID = "https://github.com/Open-Source-Legal/contract-data-model/schema"
SCHEMA_TITLE = "OpenContracts contract data model"
SCHEMA_FILENAME = "contract-data-model.schema.json"


def exported_types() -> dict[str, Any]:
    """Every TypedDict and enum the package exports, by name."""
    exported = {name: getattr(contract_data_model, name) for name in contract_data_model.__all__}
    return {
        name: value
        for name, value in sorted(exported.items())
        if is_typeddict(value) or (isinstance(value, type) and issubclass(value, enum.Enum))
    }


def build_schema() -> dict[str, Any]:
    """Generate the schema from the types. Needs pydantic (the ``schema`` extra)."""
    from pydantic import TypeAdapter
    from pydantic.json_schema import GenerateJsonSchema

    class _Generator(GenerateJsonSchema):
        # Only a type carries a title (its name). A title on every key would
        # make code generators emit a named type per key.
        def field_title_should_be_set(self, schema: Any) -> bool:
            return False

    types = exported_types()
    _refs, definitions = TypeAdapter.json_schemas(
        [(name, "validation", TypeAdapter(tp)) for name, tp in types.items()],
        ref_template="#/$defs/{model}",
        schema_generator=_Generator,
    )
    return {
        "$schema": SCHEMA_DIALECT,
        "$id": SCHEMA_ID,
        "title": SCHEMA_TITLE,
        "$defs": dict(sorted(definitions["$defs"].items())),
    }


def render_schema(schema: dict[str, Any]) -> str:
    """The schema as the text of the shipped file."""
    return json.dumps(schema, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


@cache
def _shipped_text() -> str:
    path = resources.files(contract_data_model) / "schemas" / SCHEMA_FILENAME
    return path.read_text(encoding="utf-8")


def json_schema() -> dict[str, Any]:
    """The shipped schema: one document with a definition for each type."""
    schema: dict[str, Any] = json.loads(_shipped_text())
    return schema


def schema_for(type_name: str) -> dict[str, Any]:
    """A schema that validates one type, e.g. ``schema_for("OpenContractDocExport")``."""
    schema = json_schema()
    if type_name not in schema["$defs"]:
        raise KeyError(f"{type_name!r} is not a type in the contract data model.")
    return {
        "$schema": schema["$schema"],
        "$id": f"{schema['$id']}/{type_name}",
        "$ref": f"#/$defs/{type_name}",
        "$defs": schema["$defs"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m contract_data_model.schema",
        description="Regenerate or check the shipped JSON Schema.",
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="rewrite the shipped schema file")
    mode.add_argument(
        "--check", action="store_true", help="fail if the shipped schema file is out of date"
    )
    mode.add_argument("--print", action="store_true", help="print the generated schema")
    args = parser.parse_args(argv)

    generated = render_schema(build_schema())
    if args.print:
        sys.stdout.write(generated)
        return 0
    path = resources.files(contract_data_model) / "schemas" / SCHEMA_FILENAME
    if args.write:
        with resources.as_file(path) as target:
            target.write_text(generated, encoding="utf-8")
        print(f"Wrote {path}")
        return 0
    if not path.is_file() or path.read_text(encoding="utf-8") != generated:
        print(
            f"{path} does not match the types. Run: python -m contract_data_model.schema --write",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
