"""A parsed document with its annotations: what parsers emit and exports carry."""

from typing import Any, Optional

from typing_extensions import NotRequired, TypedDict

from contract_data_model.annotations import (
    OpenContractsAnnotationPythonType,
    OpenContractsRelationshipPythonType,
)
from contract_data_model.labels import AnnotationLabelPythonType
from contract_data_model.pawls import PawlsPagePythonType


class OpenContractsDocAnnotations(TypedDict):
    # Can have multiple doc labels. Want array of doc label ids, which will be
    # mapped to proper objects after import.
    doc_labels: list[str]

    # The annotations are stored in a list of JSONS matching OpenContractsAnnotationPythonType
    labelled_text: list[OpenContractsAnnotationPythonType]

    # Relationships are stored in a list of JSONS matching OpenContractsRelationshipPythonType.
    # These in the OpenContractsDocAnnotations should only be for the annotations that are
    # contained WITHIN document. Plan to add a separate attr at corpus level for cross-doc
    # relationships.
    relationships: NotRequired[list[OpenContractsRelationshipPythonType]]


class OpenContractDocExport(OpenContractsDocAnnotations):
    """
    Each individual document's annotations are exported and imported into
    and out of jsons with this form. Inherits doc_labels and labelled_text
    from OpenContractsDocAnnotations
    """

    # Document title
    title: str

    # Document text
    content: str

    # Document description
    description: Optional[str]

    # Arbitrary structured document metadata. Optional for backward
    # compatibility; authority imports use it for stable canonical identity and
    # provenance, while ordinary corpus exports now round-trip it as well.
    custom_meta: NotRequired[Optional[dict[str, Any]]]

    # Documents PAWLS parse file contents (serialized)
    pawls_file_content: list[PawlsPagePythonType]

    # We need to have a page count for certain analyses
    page_count: int

    # V2: MIME type of original file (e.g., "application/pdf", "text/plain")
    file_type: NotRequired[Optional[str]]

    # V2: Reference to structural annotation set (if any)
    structural_set_hash: NotRequired[Optional[str]]

    # V2: SHA-256 hash of the source file content.  Required for
    # roundtrip-safety of DocumentPath reconstruction (path/folder/ingestion
    # lineage lookup keys off this hash) and document-level conversation
    # relinking (``chat_with_document_hash`` resolves through this).
    pdf_file_hash: NotRequired[Optional[str]]


class OpenContractsAnnotatedDocumentImportType(TypedDict):
    """
    This is the type of the data.json that goes into our import for a single
    document with its annotations and labels.
    """

    # Document title
    doc_data: OpenContractDocExport

    # Document pdf as base64 string
    pdf_base64: str

    # Document name
    pdf_name: str

    # Lookup of pdf filename to the corresponding Annotation data
    doc_labels: dict[str, AnnotationLabelPythonType]

    # Requisite text labels, mapped from label name to label data
    text_labels: dict[str, AnnotationLabelPythonType]
