"""Archive version dispatch, relationship endpoints and reference conventions."""

import json
from typing import Any

import pytest

from contract_data_model.validation import DataModelValidationError, validate, validate_archive
from tests import samples


def archive() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(json.dumps(samples.CORPUS_EXPORT_V3))
    return data


def test_archive_versions() -> None:
    data = archive()
    v1 = {
        k: data[k] for k in ("annotated_docs", "doc_labels", "text_labels", "corpus", "label_set")
    }
    validate_archive(v1, expected_version="1.0")
    validate_archive({**v1, "version": "1.0"})
    validate_archive(samples.CORPUS_EXPORT_V2, expected_version="2.0")
    validate_archive(archive(), expected_version="3.0")
    # Open shapes overlap. Checking the marker is opt-in.
    validate(samples.CORPUS_EXPORT_V2, "OpenContractsExportDataJsonPythonTypeV3")
    with pytest.raises(DataModelValidationError, match="/version"):
        validate_archive(samples.CORPUS_EXPORT_V2, expected_version="3.0")
    with pytest.raises(DataModelValidationError, match="md_description"):
        validate_archive({**archive(), "version": "2.0"})


@pytest.mark.parametrize("marker", ["4.0", 3, None, [], {}])
def test_unknown_markers_never_fall_back_to_v1(marker: Any) -> None:
    with pytest.raises(DataModelValidationError, match="/version"):
        validate_archive({**archive(), "version": marker})


def test_corpus_references_resolve_across_documents_and_structural_sets() -> None:
    data = archive()
    rel = data["relationships"][0]
    rel["target_annotation_ids"].append("s-0")
    validate_archive(data, check_relationships=True)
    docs = data["annotated_docs"]
    docs["agreement.txt"]["labelled_text"][0]["id"] = None
    docs["amendment-1.txt"]["labelled_text"][0]["id"] = "s-0"
    validate_archive(data)  # A partial export can still be read.
    with pytest.raises(DataModelValidationError) as error:
        validate_archive(data, check_relationships=True)
    assert [v.path for v in error.value.violations] == [
        "/relationships/0/target_annotation_ids/0",
        "/relationships/0/target_annotation_ids/1",
    ]


def test_examples_use_the_label_lookup_of_each_consumer() -> None:
    data = archive()
    for doc in data["annotated_docs"].values():
        assert set(doc["doc_labels"]) <= {label["text"] for label in data["doc_labels"].values()}
        for annotation in doc["labelled_text"]:
            label = data["text_labels"][annotation["annotationLabel"]]
            assert label["id"] == annotation["annotationLabel"]
    by_name = {(label["text"], label["label_type"]) for label in data["text_labels"].values()}
    for shared in data["structural_annotation_sets"].values():
        for annotation in shared["structural_annotations"]:
            assert (annotation["annotationLabel"], annotation["annotation_type"]) in by_name
    for rel in data["relationships"]:
        assert (rel["relationshipLabel"], "RELATIONSHIP_LABEL") in by_name

    results = samples.GENERATED_CORPUS
    for result in results["annotated_docs"].values():
        assert set(result["doc_labels"]) <= {d["id"] for d in results["doc_labels"].values()}
        assert {a["annotationLabel"] for a in result["labelled_text"]} <= {
            d["id"] for d in results["text_labels"].values()
        }
    worker = samples.WORKER_UPLOAD
    assert set(worker["doc_labels"]) <= worker["doc_labels_definitions"].keys()
    assert {a["annotationLabel"] for a in worker["labelled_text"]} <= worker["text_labels"].keys()
