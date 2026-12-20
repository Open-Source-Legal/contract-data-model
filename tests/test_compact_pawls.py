"""Compact PAWLS is a separate wire format from the expanded document layer."""

import json
from typing import Any

import pytest

from contract_data_model.validation import validate, violations
from tests.samples import COMPACT_PAWLS, TEXT_DOCUMENT


def test_compact_pawls_is_a_standalone_layer() -> None:
    layer = json.loads(json.dumps(COMPACT_PAWLS))
    validate(layer, "CompactPawlsType")
    assert violations(layer, "CompactAnnotationJsonType")
    doc = {**TEXT_DOCUMENT, "pawls_file_content": layer}
    assert [v.path for v in violations(doc, "OpenContractDocExport")] == ["/pawls_file_content"]


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("t", [[1, 2, 3, "Term"]]),
        ("t", [[1, 2, 3, 4, "Term", {}]]),
        ("t", [[1, 2, 3, 4, "", {"ow": "800"}]]),
        ("t", [[1, 2, 3, 4, "", {}, "extra"]]),
        ("o", ["0"]),
    ],
)
def test_invalid_compact_page(key: str, value: Any) -> None:
    page = {"w": 612, "h": 792, "t": [[1, 2, 3, 4, "Term"]], key: value}
    assert violations({"v": 2, "p": [page]}, "CompactPawlsType")


def test_compact_pawls_requires_v2_and_an_ordered_page_list() -> None:
    assert violations({"v": 3, "p": []}, "CompactPawlsType")
    assert violations({"v": 2, "p": {}}, "CompactPawlsType")
