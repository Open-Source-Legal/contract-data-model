"""What counts as a breaking change to the schema, and when one is allowed."""

import copy
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from contract_data_model.compat import breaking_changes, main, release_series
from contract_data_model.schema import json_schema


def _changed(change: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    schema = copy.deepcopy(json_schema())
    change(schema["$defs"])
    return schema


def _add_optional_key(defs: dict[str, Any]) -> None:
    defs["PawlsTokenPythonType"]["properties"]["confidence"] = {"type": "number"}


def _add_type(defs: dict[str, Any]) -> None:
    defs["PageSize"] = {"type": "object", "title": "PageSize", "properties": {}}


def _add_enum_value(defs: dict[str, Any]) -> None:
    defs["LabelType"]["enum"].append("METADATA_LABEL")


def _reword(defs: dict[str, Any]) -> None:
    defs["TextSpan"]["description"] = "A span of text with an id."


@pytest.mark.parametrize("change", [_add_optional_key, _add_type, _add_enum_value, _reword])
def test_additions_and_rewording_are_not_breaking(change: Callable[[dict[str, Any]], None]) -> None:
    assert breaking_changes(json_schema(), _changed(change)) == []


def _remove_type(defs: dict[str, Any]) -> None:
    del defs["FunsdTokenType"]


def _remove_key(defs: dict[str, Any]) -> None:
    del defs["PawlsTokenPythonType"]["properties"]["char_start"]


def _retype_key(defs: dict[str, Any]) -> None:
    defs["TextSpanData"]["properties"]["start"] = {"type": "string"}


def _require_optional_key(defs: dict[str, Any]) -> None:
    defs["PawlsTokenPythonType"]["required"].append("is_image")


def _relax_required_key(defs: dict[str, Any]) -> None:
    defs["TextSpanData"]["required"].remove("text")


def _add_required_key(defs: dict[str, Any]) -> None:
    defs["TextSpanData"]["properties"]["page"] = {"type": "integer"}
    defs["TextSpanData"]["required"].append("page")


def _remove_enum_value(defs: dict[str, Any]) -> None:
    defs["LabelType"]["enum"].remove("SPAN_LABEL")


def _enum_becomes_object(defs: dict[str, Any]) -> None:
    defs["LabelType"] = {"type": "object", "title": "LabelType", "properties": {}}


def _forbid_extra_keys(defs: dict[str, Any]) -> None:
    defs["TextSpanData"]["additionalProperties"] = False


def _retype_alias(defs: dict[str, Any]) -> None:
    defs["PageNumber"] = {"type": "string", "title": "PageNumber"}


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        (_remove_type, "FunsdTokenType: the type was removed"),
        (_remove_key, "PawlsTokenPythonType.char_start: the key was removed"),
        (_retype_key, "TextSpanData.start: the key's type changed"),
        (
            _require_optional_key,
            "PawlsTokenPythonType.is_image: the key was optional and is now required",
        ),
        (_relax_required_key, "TextSpanData.text: the key was required and is now optional"),
        (_add_required_key, "TextSpanData.page: a required key was added"),
        (_remove_enum_value, "LabelType: the value 'SPAN_LABEL' was removed"),
        (_enum_becomes_object, "LabelType: the type changed"),
        (_forbid_extra_keys, "TextSpanData: the type changed"),
    ],
)
def test_a_change_a_reader_or_writer_would_notice_is_breaking(
    change: Callable[[dict[str, Any]], None], problem: str
) -> None:
    assert breaking_changes(json_schema(), _changed(change)) == [problem]


def test_a_type_that_is_neither_object_nor_enum_is_compared_whole() -> None:
    old = _changed(lambda defs: defs.update(PageNumber={"type": "integer", "title": "PageNumber"}))
    new = _changed(_retype_alias)

    assert breaking_changes(old, new) == ["PageNumber: the type changed"]
    assert breaking_changes(old, old) == []


def test_the_shipped_schema_does_not_break_itself() -> None:
    assert breaking_changes(json_schema(), json_schema()) == []


@pytest.mark.parametrize(
    ("version", "series"),
    [("0.1.0", "0.1"), ("v0.1.7", "0.1"), ("0.2.0", "0.2"), ("1.4.2", "1"), ("2.0.0", "2")],
)
def test_release_series(version: str, series: str) -> None:
    assert release_series(version) == series


def test_release_series_rejects_something_that_is_not_a_version() -> None:
    with pytest.raises(ValueError, match="Not a release version"):
        release_series("main")


@pytest.fixture
def schema_files(tmp_path: Path) -> Callable[[Callable[[dict[str, Any]], None]], list[str]]:
    """Write the shipped schema and a changed copy; give their paths."""

    def write(change: Callable[[dict[str, Any]], None]) -> list[str]:
        old, new = tmp_path / "old.json", tmp_path / "new.json"
        old.write_text(json.dumps(json_schema()), encoding="utf-8")
        new.write_text(json.dumps(_changed(change)), encoding="utf-8")
        return [str(old), str(new)]

    return write


def test_an_additive_patch_release_passes(
    schema_files: Callable[..., list[str]], capsys: pytest.CaptureFixture[str]
) -> None:
    args = [*schema_files(_add_optional_key), "--old-version", "0.1.0", "--new-version", "0.1.1"]

    assert main(args) == 0
    assert "No breaking changes since 0.1.0." in capsys.readouterr().out


def test_a_breaking_change_in_the_same_series_fails(
    schema_files: Callable[..., list[str]], capsys: pytest.CaptureFixture[str]
) -> None:
    args = [*schema_files(_remove_key), "--old-version", "0.1.0", "--new-version", "0.1.1"]

    assert main(args) == 1
    error = capsys.readouterr().err
    assert "0.1.1 is in the same series as 0.1.0 (0.1.x) but breaks it" in error
    assert "PawlsTokenPythonType.char_start: the key was removed" in error


def test_a_breaking_change_is_allowed_in_a_new_series(
    schema_files: Callable[..., list[str]], capsys: pytest.CaptureFixture[str]
) -> None:
    args = [*schema_files(_remove_key), "--old-version", "0.1.3", "--new-version", "0.2.0"]

    assert main(args) == 0
    assert "released as a new series (0.1 -> 0.2)" in capsys.readouterr().out


def test_added_enum_values_pass_with_a_rollout_reminder(
    schema_files: Callable[..., list[str]], capsys: pytest.CaptureFixture[str]
) -> None:
    args = [*schema_files(_add_enum_value), "--old-version", "0.1.0", "--new-version", "0.1.1"]
    assert main(args) == 0
    output = capsys.readouterr().out
    assert "LabelType gained 'METADATA_LABEL'" in output
    assert "Upgrade readers before emitting" in output
