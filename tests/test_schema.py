"""The shipped JSON Schema is generated from the types and describes all of them."""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from contract_data_model import OpenContractDocExport, PawlsTokenPythonType
from contract_data_model.schema import (
    SCHEMA_DIALECT,
    SCHEMA_FILENAME,
    build_schema,
    exported_types,
    json_schema,
    main,
    render_schema,
    schema_for,
)


def test_shipped_schema_matches_the_types() -> None:
    """A type changed without `python -m contract_data_model.schema --write`."""
    assert json_schema() == build_schema()


def test_shipped_schema_is_valid_draft_2020_12() -> None:
    schema = json_schema()

    assert schema["$schema"] == SCHEMA_DIALECT
    Draft202012Validator.check_schema(schema)


def test_every_exported_type_has_a_definition() -> None:
    assert set(json_schema()["$defs"]) == set(exported_types())


def test_required_and_optional_keys_follow_the_typeddict() -> None:
    defs = json_schema()["$defs"]

    for name, typed_dict in (
        ("OpenContractDocExport", OpenContractDocExport),
        ("PawlsTokenPythonType", PawlsTokenPythonType),
    ):
        assert set(defs[name]["required"]) == typed_dict.__required_keys__
        assert set(defs[name]["properties"]) == (
            typed_dict.__required_keys__ | typed_dict.__optional_keys__
        )


def test_inherited_keys_are_part_of_the_subtype() -> None:
    """OpenContractDocExport extends OpenContractsDocAnnotations."""
    properties = json_schema()["$defs"]["OpenContractDocExport"]["properties"]

    assert {"doc_labels", "labelled_text", "relationships"} <= set(properties)


def test_only_types_carry_a_title() -> None:
    """A title on a key makes code generators emit a named type for the key."""
    for name, definition in json_schema()["$defs"].items():
        assert definition["title"] == name
        for key, key_schema in definition.get("properties", {}).items():
            assert "title" not in key_schema, f"{name}.{key}"


def test_schema_for_points_at_one_type_and_carries_its_dependencies() -> None:
    schema = schema_for("OpenContractDocExport")

    assert schema["$ref"] == "#/$defs/OpenContractDocExport"
    assert "PawlsPagePythonType" in schema["$defs"]
    Draft202012Validator.check_schema(schema)


def test_schema_for_rejects_an_unknown_type() -> None:
    with pytest.raises(KeyError, match="NotAType"):
        schema_for("NotAType")


def test_json_schema_returns_a_copy_callers_may_change() -> None:
    json_schema()["$defs"].clear()

    assert json_schema()["$defs"]


def test_check_passes_on_the_shipped_schema(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--check"]) == 0
    assert capsys.readouterr().err == ""


def test_print_writes_the_generated_schema(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--print"]) == 0

    printed = capsys.readouterr().out
    assert printed == render_schema(build_schema())
    assert json.loads(printed) == json_schema()


def test_write_regenerates_the_file_check_then_accepts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Run against a copy of the package data, so the source tree is not written."""
    (tmp_path / "schemas").mkdir()
    target = tmp_path / "schemas" / SCHEMA_FILENAME
    target.write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr("contract_data_model.schema.resources.files", lambda _package: tmp_path)

    assert main(["--check"]) == 1
    assert main(["--write"]) == 0
    assert main(["--check"]) == 0
    assert json.loads(target.read_text(encoding="utf-8")) == build_schema()
    assert f"Wrote {target}" in capsys.readouterr().out


def test_check_fails_when_the_shipped_schema_is_stale(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    stale = build_schema()
    del stale["$defs"]["TextSpan"]["properties"]["id"]
    monkeypatch.setattr("contract_data_model.schema.build_schema", lambda: stale)

    assert main(["--check"]) == 1
    assert "python -m contract_data_model.schema --write" in capsys.readouterr().err
