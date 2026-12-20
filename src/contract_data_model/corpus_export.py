"""The ``data.json`` of a corpus export archive, formats V1, V2 and V3."""

from typing import Any, Optional

from typing_extensions import NotRequired, TypedDict

from contract_data_model.annotations import (
    OpenContractsAnnotationPythonType,
    OpenContractsRelationshipPythonType,
)
from contract_data_model.documents import OpenContractDocExport
from contract_data_model.labels import AnnotationLabelPythonType, OpenContractsLabelSetType
from contract_data_model.pawls import PawlsPagePythonType


class OpenContractCorpusTemplateType(TypedDict):
    title: str
    description: str
    icon_data: Optional[str]
    icon_name: Optional[str]
    creator: str


class OpenContractCorpusType(OpenContractCorpusTemplateType):
    id: int
    label_set: str


class OpenContractCorpusV2Type(OpenContractCorpusType):
    """
    Extended corpus type for V2 exports that includes additional configuration.
    Backward compatible with V1 by inheriting from OpenContractCorpusType.
    """

    slug: NotRequired[Optional[str]]
    post_processors: NotRequired[list[str]]
    preferred_embedder: NotRequired[Optional[str]]
    corpus_agent_instructions: NotRequired[Optional[str]]
    document_agent_instructions: NotRequired[Optional[str]]
    allow_comments: NotRequired[bool]


class OpenContractsExportDataJsonPythonType(TypedDict):
    """
    This is the type of the data.json that goes into our export zips and
    carries the annotations and annotation information
    """

    # Lookup of pdf filename to the corresponding Annotation data
    annotated_docs: dict[str, OpenContractDocExport]

    # Document label definitions keyed by stringified label ID.
    doc_labels: dict[str, AnnotationLabelPythonType]

    # Token, span and relationship definitions keyed by stringified label ID.
    text_labels: dict[str, AnnotationLabelPythonType]

    # Stores the corpus (todo - make sure the icon gets stored as base64)
    corpus: OpenContractCorpusType

    # Stores the label set (todo - make sure the icon gets stored as base64)
    label_set: OpenContractsLabelSetType


class StructuralAnnotationSetExport(TypedDict):
    """
    Export format for StructuralAnnotationSet - shared structural annotations
    across document copies.
    """

    content_hash: str
    parser_name: Optional[str]
    parser_version: Optional[str]
    page_count: Optional[int]
    token_count: Optional[int]
    pawls_file_content: list[PawlsPagePythonType]
    txt_content: str
    structural_annotations: list[OpenContractsAnnotationPythonType]
    structural_relationships: list[OpenContractsRelationshipPythonType]


class CorpusFolderExport(TypedDict):
    """
    Export format for CorpusFolder - hierarchical folder structure.
    Stores full path for easier reconstruction.
    """

    id: str  # Temporary export ID
    name: str
    description: str
    color: str
    icon: str
    tags: list[str]
    is_public: bool
    parent_id: Optional[str]  # Reference to parent folder export ID
    path: str  # Full path from root for easier reconstruction


class DocumentPathExport(TypedDict):
    """
    Export format for DocumentPath - version tree for document paths.
    Preserves full version history within corpus.
    """

    document_ref: str  # Reference to document in export (filename or hash)
    folder_path: Optional[str]  # Full folder path if assigned to folder
    path: str
    version_number: int
    parent_version_number: Optional[int]  # Reference to parent version
    is_current: bool
    is_deleted: bool
    created: str  # ISO format timestamp

    # Ingestion lineage (optional - not present in older exports)
    ingestion_source_name: NotRequired[Optional[str]]  # IngestionSource.name reference
    external_id: NotRequired[str]
    ingestion_metadata: NotRequired[Optional[dict[str, Any]]]


class IngestionSourceExport(TypedDict):
    """
    Export format for IngestionSource - a named integration that produces documents.

    Note: config is always exported as an empty dict ``{}`` because it may
    contain credentials. Importers should reconfigure sources after import.
    """

    name: str
    source_type: str
    config: dict[str, Any]
    active: bool


class AgentConfigExport(TypedDict):
    """
    Export format for corpus and document agent configurations.
    """

    corpus_agent_instructions: Optional[str]
    document_agent_instructions: Optional[str]


class ConversationExport(TypedDict):
    """
    Export format for Conversation (discussion threads).
    Optional - only included if include_conversations=True.
    """

    id: str  # Temporary export ID
    title: str
    conversation_type: str  # 'chat' or 'thread'
    agent_type: Optional[str]
    is_public: bool
    creator_email: str
    created: str
    modified: str

    # Document linkage and thread state carried by the OpenContracts exporter.
    description: NotRequired[str]
    is_locked: NotRequired[bool]
    is_pinned: NotRequired[bool]
    chat_with_document_id: NotRequired[str | None]
    chat_with_document_hash: NotRequired[str | None]
    chat_with_corpus: NotRequired[bool]


class ChatMessageExport(TypedDict):
    """
    Export format for ChatMessage.
    Optional - only included if include_conversations=True.
    """

    id: str  # Temporary export ID
    conversation_id: str  # Reference to ConversationExport id
    content: str
    message_type: str
    state: str
    role: str
    tool_name: Optional[str]
    approved_by_email: Optional[str]
    creator_email: str
    created: str

    # The server reads msg_type on import, and links replies by exported ID.
    msg_type: NotRequired[str]
    agent_type: NotRequired[str | None]
    parent_message_id: NotRequired[str | None]
    data: NotRequired[Any]


class MessageVoteExport(TypedDict):
    """
    Export format for MessageVote.
    Optional - only included if include_conversations=True.
    """

    message_id: str  # Reference to ChatMessageExport id
    vote_type: str
    creator_email: str
    created: str


class ManualColumnExport(TypedDict):
    """
    Export format for a manual-entry Column inside a corpus's metadata
    Fieldset.  Extraction-only fields (``query``, ``match_text``) are
    intentionally omitted — only manual-entry columns are exported.

    ``id`` is the source Column pk as a string, used to remap Datacells
    on import.
    """

    id: str
    name: str
    output_type: str
    data_type: Optional[str]
    validation_config: Optional[dict[str, Any]]
    default_value: Optional[object]
    help_text: Optional[str]
    display_order: int


class ManualDatacellExport(TypedDict):
    """
    Export format for a manual-entry Datacell (a value entered against a
    manual Column on a specific document).  Only non-extract datacells
    are exported (``extract__isnull=True``).

    ``column_id`` references a ``ManualColumnExport.id``.  ``document_ref``
    matches the ``document_ref`` field on ``DocumentPathExport`` — the
    document hash when available, otherwise the in-zip filename — so the
    importer can re-link via the same lookup map.
    """

    column_id: str
    document_ref: str
    data: Optional[dict[str, Any]]
    data_definition: str


class MetadataSchemaExport(TypedDict):
    """
    Export format for a corpus's manual-metadata schema.  Mirrors the
    OneToOneField ``Corpus.metadata_schema`` -> ``Fieldset`` relation,
    plus the manual subset of its Columns and the user-entered
    Datacell values.
    """

    fieldset_name: str
    fieldset_description: str
    columns: list[ManualColumnExport]
    datacells: list[ManualDatacellExport]


class CorpusActionExecutionExport(TypedDict):
    """Export format for a single action execution."""

    id: str
    action_name: str
    action_type: str  # fieldset, analyzer, agent
    document_id: str
    status: str
    trigger: str
    queued_at: Optional[str]  # ISO format
    started_at: Optional[str]
    completed_at: Optional[str]
    duration_seconds: Optional[float]
    affected_objects: list[dict[str, Any]]
    error_message: str
    execution_metadata: dict[str, Any]


class CorpusActionExport(TypedDict):
    """Export format for a corpus action configuration."""

    id: str
    name: str
    action_type: str
    trigger: str
    disabled: bool
    # Type-specific config
    fieldset_id: Optional[str]
    analyzer_id: Optional[str]
    agent_config_id: Optional[str]
    task_instructions: str
    pre_authorized_tools: list[str]


class ActionTrailStatsExport(TypedDict):
    """Statistics for action trail export."""

    total_executions: int
    completed: int
    failed: int
    exported_count: int


class ActionTrailExport(TypedDict):
    """Complete action trail for export."""

    actions: list[CorpusActionExport]
    executions: list[CorpusActionExecutionExport]
    stats: ActionTrailStatsExport


class OpenContractsExportDataJsonV2Type(TypedDict):
    """
    Export format V2.0 - Comprehensive corpus export including all new features
    added since original export design.

    Backward compatible: Old importers will ignore new fields.
    New importers check 'version' field to determine format.
    """

    # Version marker for format detection
    version: str  # "2.0"

    # ===== EXISTING V1 FIELDS (maintained for backward compatibility) =====
    annotated_docs: dict[str, OpenContractDocExport]
    doc_labels: dict[str, AnnotationLabelPythonType]
    text_labels: dict[str, AnnotationLabelPythonType]
    corpus: OpenContractCorpusV2Type  # Enhanced with V2 fields
    label_set: OpenContractsLabelSetType

    # ===== NEW V2 FIELDS =====

    # Structural annotations (shared across document copies)
    structural_annotation_sets: dict[str, StructuralAnnotationSetExport]  # Keyed by content_hash

    # Corpus folder hierarchy
    folders: list[CorpusFolderExport]

    # Document version trees (DocumentPath history)
    document_paths: list[DocumentPathExport]

    # Cross-document relationships
    relationships: list[OpenContractsRelationshipPythonType]

    # Agent configuration
    agent_config: AgentConfigExport

    # Markdown description and revision history (V2 legacy fields).
    # The revision dict shape is intentionally loose — V2 import only
    # reads ``version``, ``snapshot``, ``created``, ``author_email`` via
    # ``.get()`` in ``utils/import_v2.py::import_md_description_revisions``,
    # and V3 archives omit both fields entirely.
    md_description: Optional[str]
    md_description_revisions: list[dict[str, Any]]

    # Post-processors configuration
    post_processors: list[str]

    # Ingestion sources (lineage tracking)
    ingestion_sources: NotRequired[list[IngestionSourceExport]]

    # Manual metadata schema (Fieldset + manual Columns + non-extract Datacells).
    # Key is omitted entirely when the corpus has no attached Fieldset
    # (see ``package_metadata_schema``); never serialized as ``None``.
    metadata_schema: NotRequired[MetadataSchemaExport]

    # ===== OPTIONAL V2 FIELDS (based on export flags) =====

    # Conversations/messages (only if include_conversations=True)
    conversations: NotRequired[list[ConversationExport]]
    messages: NotRequired[list[ChatMessageExport]]
    message_votes: NotRequired[list[MessageVoteExport]]

    # Action trail (only if include_action_trail=True)
    action_trail: NotRequired[ActionTrailExport]


class OpenContractsExportDataJsonPythonTypeV3(TypedDict):
    """
    Export format V3.0 — canonical-CAML corpus export.

    Identical to V2 minus the two top-level fields ``md_description`` and
    ``md_description_revisions``. Under V3 the corpus description is the
    Readme.CAML Document, which ships in ``annotated_docs`` like every
    other Document; description revisions are version-tree siblings on
    the Readme.CAML DocumentPath chain. See the Canonical-CAML
    Description Refactor design doc §4.8.

    The V2 TypedDict (``OpenContractsExportDataJsonV2Type``) is preserved
    so the V2 import shim can still type-check legacy archives.
    """

    # Version marker for format detection — always "3.0".
    version: str

    # ===== V1-compatible top-level fields =====
    annotated_docs: dict[str, OpenContractDocExport]
    doc_labels: dict[str, AnnotationLabelPythonType]
    text_labels: dict[str, AnnotationLabelPythonType]
    corpus: OpenContractCorpusV2Type
    label_set: OpenContractsLabelSetType

    # ===== V2 fields (carried forward in V3) =====
    structural_annotation_sets: dict[str, StructuralAnnotationSetExport]
    folders: list[CorpusFolderExport]
    document_paths: list[DocumentPathExport]
    relationships: list[OpenContractsRelationshipPythonType]
    agent_config: AgentConfigExport
    post_processors: list[str]

    # Lineage tracking; omitted entirely when the corpus has no ingestion
    # sources to record.
    ingestion_sources: NotRequired[list[IngestionSourceExport]]

    # Manual metadata schema (Fieldset + manual Columns + non-extract
    # Datacells). Omitted when the corpus has no attached Fieldset.
    metadata_schema: NotRequired[MetadataSchemaExport]

    # ===== Optional V2/V3 fields (driven by export flags) =====
    conversations: NotRequired[list[ConversationExport]]
    messages: NotRequired[list[ChatMessageExport]]
    message_votes: NotRequired[list[MessageVoteExport]]
    action_trail: NotRequired[ActionTrailExport]
