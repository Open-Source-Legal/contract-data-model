"""Adapt decoded OpenContracts JSON without modifying the producer's records.

Unchanged nested data may be shared. Call validation.validate on the result to
check the complete shape. Unknown keys pass through for forward compatibility.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

from contract_data_model.validation import validate


def _with_span_text(annotation: Any, content: str) -> Any:
    if not isinstance(annotation, dict):
        return annotation
    span = annotation.get("annotation_json")
    if not isinstance(span, dict) or "text" in span:
        return annotation
    start, end = span.get("start"), span.get("end")
    if type(start) is not int or type(end) is not int or not 0 <= start <= end <= len(content):
        return annotation
    # A section's rawText can be just its heading. Use the exact covered text.
    return {**annotation, "annotation_json": {**span, "text": content[start:end]}}


def _with_spans(
    record: Mapping[str, Any], content_key: str, annotations_key: str
) -> dict[str, Any]:
    content = record.get(content_key)
    annotations = record.get(annotations_key)
    if not isinstance(content, str) or not isinstance(annotations, list):
        return dict(record)
    return {**record, annotations_key: [_with_span_text(a, content) for a in annotations]}


def normalize_document(document: Mapping[str, Any]) -> dict[str, Any]:
    """Fill missing span text from valid, end-exclusive offsets into content."""
    return _with_spans(document, "content", "labelled_text")


_ROLES = {"HUMAN": "user", "LLM": "assistant", "SYSTEM": "system"}


def _message(message: Any) -> Any:
    if not isinstance(message, dict):
        return message
    result = message.copy()
    if "message_type" in result:
        # OpenContracts defaults a missing msg_type to HUMAN on import.
        if "msg_type" in result and result["msg_type"] != result["message_type"]:
            raise ValueError("Conflicting msg_type and message_type")
        result["msg_type"] = result["message_type"]
    native = result.get("msg_type")
    if isinstance(native, str):
        result.setdefault("message_type", native)
        if native in _ROLES:
            result.setdefault("role", _ROLES[native])
        result.setdefault("tool_name", None)
        result.setdefault("approved_by_email", None)
    return result


def normalize_archive(archive: Mapping[str, Any]) -> dict[str, Any]:
    """Preserve native message fields while filling their shared equivalents."""
    result = dict(archive)
    for key, content, annotation_key in (
        ("annotated_docs", "content", "labelled_text"),
        ("structural_annotation_sets", "txt_content", "structural_annotations"),
    ):
        entries = archive.get(key)
        if isinstance(entries, dict):
            result[key] = {
                k: _with_spans(v, content, annotation_key) if isinstance(v, dict) else v
                for k, v in entries.items()
            }
    conversations = archive.get("conversations")
    if isinstance(conversations, list):
        result["conversations"] = [
            {"agent_type": None, **c} if isinstance(c, dict) else c for c in conversations
        ]
    messages = archive.get("messages")
    if isinstance(messages, list):
        result["messages"] = [_message(message) for message in messages]
    return result


def normalize_worker_upload(metadata: Mapping[str, Any]) -> dict[str, Any]:
    """Use each worker label's local map key where the server assigns its ID."""
    result = normalize_document(metadata)
    for key in ("text_labels", "doc_labels_definitions"):
        labels = metadata.get(key)
        if isinstance(labels, dict):
            result[key] = {
                name: {"id": name, **label} if isinstance(label, dict) else label
                for name, label in labels.items()
            }
    return result


def validate_compact_annotation(position: Any) -> None:
    """Check compact bounds and range syntax without expanding token ranges."""
    validate(position, "CompactAnnotationJsonType")
    for page, entry in position["p"].items():
        if len(entry["b"]) != 4:
            raise ValueError(f"Page {page}: expected four bounding coordinates")
        if not entry["t"]:
            continue  # Bounds-only annotations have no selected tokens.
        for part in entry["t"].split(","):
            first, separator, last = part.partition("-")
            if not first.isdecimal() or (
                separator and (not last.isdecimal() or int(last) < int(first))
            ):
                raise ValueError(f"Page {page}: invalid token range {part!r}")


def validate_worker_embeddings(embeddings: Any, *, model_identity: str, dimension: int) -> None:
    """Check precomputed vectors against the receiving server's model revision and size."""
    validate(embeddings, "WorkerEmbeddingsType")
    if not model_identity.strip() or embeddings.get("model_identity") != model_identity:
        raise ValueError("Expected the configured model_identity")
    if not embeddings["embedder_path"].strip():
        raise ValueError("Missing embedder_path")
    document = embeddings.get("document_embedding")
    annotations = embeddings.get("annotation_embeddings", {})
    if document is None and not annotations:
        raise ValueError("Expected at least one embedding")

    def check(vector: list[float], name: str) -> None:
        if len(vector) != dimension:
            raise ValueError(f"{name}: expected {dimension} dimensions, got {len(vector)}")
        try:
            finite = all(math.isfinite(x) for x in vector)
        except OverflowError:
            finite = False  # An integer outside the floating-point range.
        if not finite or not any(vector):
            raise ValueError(f"{name}: expected a finite, nonzero vector")

    if document is not None:
        check(document, "document_embedding")
    for key, vector in annotations.items():
        check(vector, f"annotation_embeddings[{key!r}]")
