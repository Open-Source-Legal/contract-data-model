"""The metadata payload a remote ingest worker uploads with a document."""

from typing import Any, Optional

from typing_extensions import NotRequired, TypedDict

from contract_data_model.annotations import (
    OpenContractsAnnotationPythonType,
    OpenContractsRelationshipPythonType,
)
from contract_data_model.labels import AnnotationLabelPythonType
from contract_data_model.pawls import PawlsPagePythonType


class WorkerEmbeddingsType(TypedDict):
    """
    Embedding data included in a worker document upload.

    External workers pre-compute embeddings and include them so that the server
    can store them directly without re-running an embedder. The embedder_path
    must match one of the supported embedding dimensions (384–4096).
    """

    # Identifies the model/pipeline that produced these embeddings
    embedder_path: str  # e.g. "sentence-transformers/all-MiniLM-L6-v2"

    # Model revision required by servers that verify precomputed embeddings.
    model_identity: NotRequired[str]

    # Document-level embedding (optional)
    document_embedding: NotRequired[Optional[list[float]]]

    # Annotation embeddings keyed by the annotation's local ID from labelled_text
    annotation_embeddings: NotRequired[dict[str, list[float]]]


class WorkerMetadataFieldType(TypedDict):
    """One typed metadata value to set on a worker-uploaded document."""

    column_name: str  # metadata column name (created on demand in the corpus)
    data_type: str  # STRING / TEXT / BOOLEAN / INTEGER / FLOAT / DATE / DATETIME /
    #                 URL / EMAIL / CHOICE / MULTI_CHOICE / JSON
    value: Any  # the value (must match data_type; wrapped as {"value": value})
    validation_config: NotRequired[Optional[dict[str, Any]]]  # e.g. {"choices": [...]}


class WorkerDocumentUploadMetadataType(TypedDict):
    """
    JSON metadata payload for a single-document worker upload.

    Extends the V2 document export format with:
    - Pre-computed embeddings
    - Target path / folder placement
    - Label definitions (so missing labels can be auto-created)

    The document file itself is sent as a separate multipart field.
    """

    # Document metadata
    title: str
    description: NotRequired[Optional[str]]
    content: str  # Full extracted text
    page_count: int
    file_type: NotRequired[Optional[str]]  # MIME type

    # PAWLs token data (required for PDF annotations)
    pawls_file_content: list[PawlsPagePythonType]

    # Target placement within the corpus
    target_path: NotRequired[Optional[str]]  # e.g. "contracts/2024/nda.pdf"
    target_folder_path: NotRequired[Optional[str]]  # e.g. "contracts/2024"

    # Document-level labels (list of label names)
    doc_labels: NotRequired[list[str]]

    # Text / token-level annotations
    labelled_text: NotRequired[list[OpenContractsAnnotationPythonType]]

    # Intra-document relationships
    relationships: NotRequired[list[OpenContractsRelationshipPythonType]]

    # Label definitions — allows the server to auto-create any that don't exist
    text_labels: NotRequired[dict[str, AnnotationLabelPythonType]]
    doc_labels_definitions: NotRequired[dict[str, AnnotationLabelPythonType]]

    # Pre-computed embeddings from the external worker
    embeddings: NotRequired[WorkerEmbeddingsType]

    # Provenance of the parser that produced the structural layer on the remote
    # worker. Recorded on the document's StructuralAnnotationSet so a remotely
    # parsed document carries the same provenance as one parsed in-cluster.
    parser_name: NotRequired[Optional[str]]
    parser_version: NotRequired[Optional[str]]
    preparation_identity: NotRequired[str]  # Fingerprint of the worker's preparation settings
    ingestion_run_id: NotRequired[str]  # UUID for an upload bound to an ingestion run

    # Arbitrary structured document metadata calculated by the remote worker's
    # pre-processing/enrichment stage. Stored verbatim on Document.custom_meta.
    custom_meta: NotRequired[Optional[dict[str, Any]]]

    # Typed corpus metadata (the Column/Datacell metadata system — the UI's
    # "document metadata", successor to legacy metadata annotations). Each entry
    # get-or-creates a manual-entry Column in the corpus metadata schema and sets
    # the document's value.
    metadata: NotRequired[list[WorkerMetadataFieldType]]
