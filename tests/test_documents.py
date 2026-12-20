"""Real documents, and typed sample values, checked against the schema.

``doc_export_text.json`` is Doc Chipper's text parser output, unedited.
``doc_export_pdf.json`` is built on tokens Doc Chipper extracted from a PDF.
``corpus_export_v1_2022.json`` is cut down from an archive OpenContracts
wrote in 2022. See ``tests/fixtures/README.md``.
"""

import json
from collections.abc import Callable
from typing import Any

import pytest

from contract_data_model.validation import (
    DataModelValidationError,
    SchemaViolation,
    validate,
    violations,
)
from tests import samples

Load = Callable[[str], Any]


def as_json(value: Any) -> Any:
    """A Python value as it reads back from its JSON text (a tuple is an array)."""
    return json.loads(json.dumps(value))


@pytest.mark.parametrize(
    ("fixture", "type_name"),
    [
        ("doc_export_text.json", "OpenContractDocExport"),
        ("doc_export_pdf.json", "OpenContractDocExport"),
    ],
)
def test_parser_output_is_a_document_export(
    load_fixture: Load, fixture: str, type_name: str
) -> None:
    assert violations(load_fixture(fixture), type_name) == []


@pytest.mark.parametrize(
    ("sample", "type_name"),
    [
        (samples.PARAGRAPH_LABEL, "AnnotationLabelPythonType"),
        (samples.LABEL_SET, "OpenContractsLabelSetType"),
        (samples.LABEL_SET_WITHOUT_ICON, "OpenContractsLabelSetType"),
        (samples.TEXT_DOCUMENT, "OpenContractDocExport"),
        (samples.CORPUS_EXPORT_V3, "OpenContractsExportDataJsonPythonTypeV3"),
        (samples.CORPUS_EXPORT_V2, "OpenContractsExportDataJsonV2Type"),
        (samples.WORKER_UPLOAD, "WorkerDocumentUploadMetadataType"),
        (samples.ANALYZER_MANIFEST, "AnalyzerManifest"),
        (samples.GENERATED_CORPUS, "OpenContractsGeneratedCorpusPythonType"),
    ],
)
def test_a_value_mypy_accepts_is_valid_against_the_schema(sample: Any, type_name: str) -> None:
    assert violations(as_json(sample), type_name) == []


def test_funsd_boxes_are_four_numbers() -> None:
    page = as_json(samples.FUNSD_PAGE)
    assert violations(page, "PageFundsAnnotationsExportType") == []

    page["form"][0]["box"] = [72.0, 90.5, 310.25]
    assert [v.path for v in violations(page, "PageFundsAnnotationsExportType")] == ["/form/0/box"]


def test_pdf_export_uses_every_annotation_position_format(load_fixture: Load) -> None:
    """The fixture is only a useful check if it exercises each form."""
    export = load_fixture("doc_export_pdf.json")
    tokens = export["pawls_file_content"][0]["tokens"]
    by_id = {annotation["id"]: annotation for annotation in export["labelled_text"]}

    assert "tokensJsons" in by_id["pdf-0"]["annotation_json"]["0"]
    assert by_id["pdf-1"]["annotation_json"]["v"] == 2
    assert tokens[-1]["is_image"] is True
    assert by_id["pdf-2"]["content_modalities"] == ["IMAGE"]
    assert {"char_start", "char_end"} <= set(tokens[0])
    assert export["content"][tokens[0]["char_start"] : tokens[0]["char_end"]] == tokens[0]["text"]


def test_text_export_spans_index_into_the_content(load_fixture: Load) -> None:
    export = load_fixture("doc_export_text.json")

    for annotation in export["labelled_text"]:
        span = annotation["annotation_json"]
        assert export["content"][span["start"] : span["end"]] == span["text"]


def test_keys_the_types_do_not_declare_are_accepted(load_fixture: Load) -> None:
    """A newer producer may add optional keys; an older reader ignores them."""
    export = load_fixture("doc_export_pdf.json")
    export["added_in_a_later_release"] = {"anything": True}
    export["pawls_file_content"][0]["tokens"][0]["confidence"] = 0.98

    assert violations(export, "OpenContractDocExport") == []


def _drop(*path: Any) -> Callable[[Any], None]:
    def change(document: Any) -> None:
        for step in path[:-1]:
            document = document[step]
        del document[path[-1]]

    return change


def _set(value: Any, *path: Any) -> Callable[[Any], None]:
    def change(document: Any) -> None:
        for step in path[:-1]:
            document = document[step]
        document[path[-1]] = value

    return change


@pytest.mark.parametrize(
    ("change", "path", "message"),
    [
        pytest.param(_drop("content"), "", "'content' is a required property", id="no-content"),
        pytest.param(
            _drop("pawls_file_content", 0, "tokens", 3, "text"),
            "/pawls_file_content/0/tokens/3",
            "'text' is a required property",
            id="token-without-text",
        ),
        pytest.param(
            _set("612", "pawls_file_content", 0, "page", "width"),
            "/pawls_file_content/0/page/width",
            "'612' is not of type 'number'",
            id="page-width-as-string",
        ),
        pytest.param(
            _set("yes", "labelled_text", 0, "structural"),
            "/labelled_text/0/structural",
            "'yes' is not of type 'boolean'",
            id="structural-as-string",
        ),
        pytest.param(
            _set({"start": 0}, "labelled_text", 0, "annotation_json"),
            "/labelled_text/0/annotation_json",
            "is not valid under any of the given schemas",
            id="position-in-no-known-format",
        ),
        pytest.param(
            _set(3, "labelled_text", 1, "annotation_json", "v"),
            "/labelled_text/1/annotation_json",
            "is not valid under any of the given schemas",
            id="unknown-compact-version",
        ),
        pytest.param(
            _set("rel-0", "relationships", 0, "target_annotation_ids"),
            "/relationships/0/target_annotation_ids",
            "'rel-0' is not of type 'array'",
            id="relationship-target-not-a-list",
        ),
    ],
)
def test_a_malformed_document_export_is_reported_where_it_is_wrong(
    load_fixture: Load, change: Callable[[Any], None], path: str, message: str
) -> None:
    export = load_fixture("doc_export_pdf.json")
    change(export)

    found = violations(export, "OpenContractDocExport")

    assert [violation.path for violation in found] == [path]
    assert message in found[0].message


def test_a_label_type_outside_the_enum_is_rejected() -> None:
    label = {**as_json(samples.PARAGRAPH_LABEL), "label_type": "METADATA_LABEL"}

    found = violations(label, "AnnotationLabelPythonType")

    assert [violation.path for violation in found] == ["/label_type"]
    assert "'METADATA_LABEL' is not one of" in found[0].message


def test_validate_raises_with_every_violation(load_fixture: Load) -> None:
    export = load_fixture("doc_export_text.json")
    del export["title"]
    export["page_count"] = "one"

    with pytest.raises(DataModelValidationError) as raised:
        validate(export, "OpenContractDocExport")

    assert raised.value.type_name == "OpenContractDocExport"
    assert raised.value.violations == [
        SchemaViolation(path="", message="'title' is a required property"),
        SchemaViolation(path="/page_count", message="'one' is not of type 'integer'"),
    ]
    assert str(raised.value) == (
        "Not a valid OpenContractDocExport: <root>: 'title' is a required property; "
        "/page_count: 'one' is not of type 'integer'"
    )


def test_validate_accepts_a_conforming_value(load_fixture: Load) -> None:
    validate(load_fixture("doc_export_text.json"), "OpenContractDocExport")


def test_validating_against_an_unknown_type_is_an_error() -> None:
    with pytest.raises(KeyError, match="NotAType"):
        violations({}, "NotAType")


def test_an_archive_from_2022_lacks_keys_the_types_now_require(load_fixture: Load) -> None:
    """The types describe what is written today, not everything ever written.

    OpenContracts still imports this archive: its importer reads these keys
    with a default. A reader of old archives must do the same, and must not
    use the schema to reject them.
    """
    archive = load_fixture("corpus_export_v1_2022.json")
    document_name, archived = next(iter(archive["annotated_docs"].items()))
    assert len(archived["labelled_text"]) == 2

    found = violations(archive, "OpenContractsExportDataJsonPythonType")

    document = f"/annotated_docs/{document_name}"
    assert {(violation.path, violation.message) for violation in found} == {
        (document, "'description' is a required property"),
        (document, "'page_count' is a required property"),
        *(
            (f"{document}/labelled_text/{index}", f"'{key}' is a required property")
            for index in range(2)
            for key in ("parent_id", "annotation_type", "structural")
        ),
        ("/corpus/label_set", "1 is not of type 'string'"),
    }


def test_archive_filenames_are_escaped_as_json_pointer_segments() -> None:
    data = {
        **samples.CORPUS_EXPORT_V3,
        "annotated_docs": {"dir/a~1b.txt": {**samples.TEXT_DOCUMENT, "page_count": "one"}},
    }
    found = violations(data, "OpenContractsExportDataJsonPythonTypeV3")
    assert [v.path for v in found] == ["/annotated_docs/dir~1a~01b.txt/page_count"]


def test_mixed_python_ids_report_all_violations_before_serialization() -> None:
    data = {**samples.GENERATED_CORPUS, "annotated_docs": {10: None, "doc": None, 2: None}}
    found = violations(data, "OpenContractsGeneratedCorpusPythonType")
    assert [v.path for v in found] == [
        "/annotated_docs/2",
        "/annotated_docs/10",
        "/annotated_docs/doc",
    ]
