"""Exercise the native inputs without changing validation of the published shapes."""

import json
from collections.abc import Callable
from copy import deepcopy
from typing import Any

import pytest

from contract_data_model.interop import (
    normalize_archive,
    normalize_document,
    normalize_worker_upload,
    validate_compact_annotation,
    validate_worker_embeddings,
)
from contract_data_model.validation import validate, violations
from tests import samples

Load = Callable[[str], Any]


@pytest.mark.parametrize(
    ("sample", "name"),
    [
        (samples.CORPUS_EXPORT_V2, "OpenContractsExportDataJsonV2Type"),
        (samples.CORPUS_EXPORT_V3, "OpenContractsExportDataJsonPythonTypeV3"),
    ],
)
def test_real_conversation_fields_round_trip(load_fixture: Load, sample: Any, name: str) -> None:
    data = {**json.loads(json.dumps(sample)), **load_fixture("opencontracts_thread.json")}
    original = deepcopy(data)
    assert violations(data, name)
    result = normalize_archive(data)
    validate(result, name)
    assert result == normalize_archive(result)
    assert data == original
    assert result["conversations"][0]["chat_with_document_hash"] == samples.DOCUMENT_HASH
    question, reply = result["messages"]
    assert question["role"] == "user"
    assert reply["role"] == "assistant"
    assert reply["msg_type"] == reply["message_type"] == "LLM"
    assert reply["parent_message_id"] == question["id"]
    assert reply["data"] == {"source": "txt-1"}


def test_exporting_a_shared_message_preserves_the_type_on_server_import() -> None:
    message = {
        **samples.CORPUS_EXPORT_V3["messages"][0],
        "message_type": "LLM",
        "role": "assistant",
    }
    archive = normalize_archive({"messages": [message]})
    assert archive["messages"][0]["msg_type"] == "LLM"
    with pytest.raises(ValueError, match="Conflicting"):
        normalize_archive({"messages": [{**message, "msg_type": "HUMAN"}]})


def test_span_text_uses_the_covered_slice_and_preserves_existing_values() -> None:
    doc = json.loads(json.dumps(samples.TEXT_DOCUMENT))
    first, second = doc["labelled_text"]
    first["annotation_json"] = {"start": 0, "end": len(doc["content"]), "source": "tool"}
    second["annotation_json"]["text"] = "preserved"
    result = normalize_document(doc)
    validate(result, "OpenContractDocExport")
    assert result["labelled_text"][0]["annotation_json"]["text"] == doc["content"]
    assert result["labelled_text"][0]["annotation_json"]["source"] == "tool"
    assert result["labelled_text"][1] == second
    assert "text" not in first["annotation_json"]


def test_normalization_covers_document_and_structural_spans() -> None:
    data = json.loads(json.dumps(samples.CORPUS_EXPORT_V3))
    doc = data["annotated_docs"]["amendment-1.txt"]
    shared = data["structural_annotation_sets"][samples.STRUCTURAL_SET_HASH]
    del doc["labelled_text"][0]["annotation_json"]["text"]
    del shared["structural_annotations"][0]["annotation_json"]["text"]
    validate(normalize_archive(data), "OpenContractsExportDataJsonPythonTypeV3")


@pytest.mark.parametrize("start, end", [(-1, 5), (5, 4), (0, 999), (False, 4)])
def test_invalid_offsets_do_not_invent_span_text(start: int, end: int) -> None:
    doc = json.loads(json.dumps(samples.TEXT_DOCUMENT))
    doc["labelled_text"][0]["annotation_json"] = {"start": start, "end": end}
    assert violations(normalize_document(doc), "OpenContractDocExport")


def test_worker_definitions_have_local_ids_only_in_the_normalized_copy(load_fixture: Load) -> None:
    upload = load_fixture("opencontracts_worker.json")
    assert violations(upload, "WorkerDocumentUploadMetadataType")
    result = normalize_worker_upload(upload)
    validate(result, "WorkerDocumentUploadMetadataType")
    assert result["text_labels"]["Term"]["id"] == "Term"
    assert result["text_labels"]["Term"]["read_only"] is True
    assert result["doc_labels_definitions"]["Contract"]["id"] == "Contract"
    assert "id" not in upload["text_labels"]["Term"]
    assert normalize_worker_upload(samples.WORKER_UPLOAD) == samples.WORKER_UPLOAD


@pytest.mark.parametrize("key", ["ingestion_run_id", "preparation_identity"])
def test_worker_identity_fields_are_optional_strings(key: str) -> None:
    name = "WorkerDocumentUploadMetadataType"
    validate({**samples.WORKER_UPLOAD, key: "example"}, name)
    assert violations({**samples.WORKER_UPLOAD, key: 42}, name)


def test_embedding_checks_use_the_target_configuration() -> None:
    embeddings = samples.WORKER_UPLOAD["embeddings"]
    validate_worker_embeddings(embeddings, model_identity="example-revision", dimension=384)
    with pytest.raises(ValueError, match="model_identity"):
        validate_worker_embeddings(embeddings, model_identity="other", dimension=384)
    for bad in ([0.1] * 3, [0.0] * 384, [float("inf")] * 384):
        with pytest.raises(ValueError, match="annotation_embeddings"):
            validate_worker_embeddings(
                {**embeddings, "annotation_embeddings": {"txt-1": bad}},
                model_identity="example-revision",
                dimension=384,
            )


def test_compact_positions_check_coordinates_and_ranges() -> None:
    def check(t: str, count: int = 4) -> None:
        validate_compact_annotation({"v": 2, "p": {"0": {"b": [0] * count, "t": t}}})

    check("35-37,40")
    check("")
    with pytest.raises(ValueError, match="four"):
        check("1", 3)
    for invalid in ("9-2", "-1", "1,", "2-3-4", "x"):
        with pytest.raises(ValueError, match="range"):
            check(invalid)


def test_unknown_message_type_does_not_get_a_guessed_role(load_fixture: Load) -> None:
    thread = load_fixture("opencontracts_thread.json")
    thread["messages"][1]["msg_type"] = "FUTURE"
    message = normalize_archive(thread)["messages"][1]
    assert "role" not in message
    assert violations(message, "ChatMessageExport")
    validate({**message, "role": "custom"}, "ChatMessageExport")


def test_legacy_embeddings_still_validate_as_a_shape() -> None:
    legacy = {"embedder_path": "example", "document_embedding": [0.1] * 384}
    validate(legacy, "WorkerEmbeddingsType")
    with pytest.raises(ValueError, match="model_identity"):
        validate_worker_embeddings(legacy, model_identity="configured", dimension=384)
    with pytest.raises(ValueError, match="at least one"):
        validate_worker_embeddings(
            {"embedder_path": "example", "model_identity": "configured"},
            model_identity="configured",
            dimension=384,
        )
