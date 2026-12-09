"""Check an installed wheel from outside the source tree, with no extras.

Importing the package and reading the schema must need nothing beyond
``typing_extensions``, and the wheel must carry the schema and ``py.typed``.
"""

from __future__ import annotations

import sys
from importlib import resources
from importlib.util import find_spec

import contract_data_model
from contract_data_model.schema import exported_types, json_schema, schema_for


def main() -> int:
    for extra in ("pydantic", "jsonschema"):
        if find_spec(extra) is not None:
            print(f"{extra} is installed: this must run in an environment without the extras.")
            return 1
    package = resources.files(contract_data_model)
    if "site-packages" not in str(package):
        print(f"The package was imported from {package}, not from an installed wheel.")
        return 1
    if not (package / "py.typed").is_file():
        print("The wheel has no py.typed.")
        return 1
    schema = json_schema()
    if set(schema["$defs"]) != set(exported_types()):
        print("The shipped schema does not define every exported type.")
        return 1
    if schema_for("OpenContractDocExport")["$ref"] != "#/$defs/OpenContractDocExport":
        print("schema_for() did not return a schema for the type.")
        return 1
    print(
        f"contract-data-model {contract_data_model.__version__}: "
        f"{len(schema['$defs'])} types, schema and py.typed shipped."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
