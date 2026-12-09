"""The types constrain code that uses them: mypy run on small programs."""

from pathlib import Path

import pytest
from mypy import api

PRELUDE = "from contract_data_model import LabelType, PawlsTokenPythonType, TextSpanData\n"


def _mypy(tmp_path: Path, body: str) -> tuple[str, int]:
    program = tmp_path / "program.py"
    program.write_text(PRELUDE + body, encoding="utf-8")
    out, _err, status = api.run(["--strict", "--no-incremental", str(program)])
    return out, status


def test_the_package_is_typed_for_code_that_imports_it(tmp_path: Path) -> None:
    out, status = _mypy(
        tmp_path,
        'token: PawlsTokenPythonType = {"x": 1.0, "y": 2.0, "width": 3.0, "height": 4.0, "text": "a"}\n'
        'token["char_start"] = 0\n'
        'span: TextSpanData = {"start": 0, "end": 1, "text": "a"}\n'
        "label: LabelType = LabelType.SPAN_LABEL\n",
    )

    assert status == 0, out


@pytest.mark.parametrize(
    ("body", "error"),
    [
        pytest.param(
            'token: PawlsTokenPythonType = {"x": 1.0, "y": 2.0, "width": 3.0, "height": 4.0}\n',
            'Missing key "text" for TypedDict "PawlsTokenPythonType"',
            id="missing-required-key",
        ),
        pytest.param(
            'span: TextSpanData = {"start": "0", "end": 1, "text": "a"}\n',
            'Incompatible types (expression has type "str", TypedDict item "start" has type "int")',
            id="wrong-value-type",
        ),
        pytest.param(
            'span: TextSpanData = {"start": 0, "end": 1, "text": "a", "page": 2}\n',
            'Extra key "page" for TypedDict "TextSpanData"',
            id="undeclared-key",
        ),
    ],
)
def test_mypy_rejects_a_value_that_does_not_fit_its_type(
    tmp_path: Path, body: str, error: str
) -> None:
    out, status = _mypy(tmp_path, body)

    assert status == 1
    assert error in out
