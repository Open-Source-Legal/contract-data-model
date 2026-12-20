"""Standardized JSON representations of the OpenContracts data model.

Every type is importable from this package. The JSON Schema generated from
them is in :mod:`contract_data_model.schema`.
"""

from importlib.metadata import version

from contract_data_model.analyzers import (
    AnalyzerManifest,
    AnalyzerMetaDataType,
    OpenContractsAnalysisTaskResult,
    OpenContractsGeneratedCorpusPythonType,
)
from contract_data_model.annotations import (
    AnnotatedDocumentData,
    AnnotationGroup,
    BoundingBoxPythonType,
    CompactAnnotationJsonType,
    CompactPageAnnotationType,
    OpenContractsAnnotationPythonType,
    OpenContractsRelationshipPythonType,
    OpenContractsSinglePageAnnotationType,
    PageAwareTextSpan,
    SpanAnnotation,
    TextSpan,
    TextSpanData,
    TokenIdPythonType,
)
from contract_data_model.corpus_export import (
    ActionTrailExport,
    ActionTrailStatsExport,
    AgentConfigExport,
    ChatMessageExport,
    ConversationExport,
    CorpusActionExecutionExport,
    CorpusActionExport,
    CorpusFolderExport,
    DocumentPathExport,
    IngestionSourceExport,
    ManualColumnExport,
    ManualDatacellExport,
    MessageVoteExport,
    MetadataSchemaExport,
    OpenContractCorpusTemplateType,
    OpenContractCorpusType,
    OpenContractCorpusV2Type,
    OpenContractsExportDataJsonPythonType,
    OpenContractsExportDataJsonPythonTypeV3,
    OpenContractsExportDataJsonV2Type,
    StructuralAnnotationSetExport,
)
from contract_data_model.documents import (
    OpenContractDocExport,
    OpenContractsAnnotatedDocumentImportType,
    OpenContractsDocAnnotations,
)
from contract_data_model.enums import (
    ContentModality,
    LabelType,
)
from contract_data_model.funsd import (
    FunsdAnnotationLoaderMapType,
    FunsdAnnotationLoaderOutputType,
    FunsdAnnotationType,
    FunsdTokenType,
    PageFundsAnnotationsExportType,
)
from contract_data_model.labels import (
    AnnotationLabelPythonType,
    LabelLookupPythonType,
    OpenContractsLabelSetType,
)
from contract_data_model.pawls import (
    CompactPawlsImageType,
    CompactPawlsPageType,
    CompactPawlsType,
    PawlsPageBoundaryPythonType,
    PawlsPagePythonType,
    PawlsTokenPythonType,
)
from contract_data_model.worker_upload import (
    WorkerDocumentUploadMetadataType,
    WorkerEmbeddingsType,
    WorkerMetadataFieldType,
)

__version__ = version("contract-data-model")

__all__ = [
    "ActionTrailExport",
    "ActionTrailStatsExport",
    "AgentConfigExport",
    "AnalyzerManifest",
    "AnalyzerMetaDataType",
    "AnnotatedDocumentData",
    "AnnotationGroup",
    "AnnotationLabelPythonType",
    "BoundingBoxPythonType",
    "ChatMessageExport",
    "CompactAnnotationJsonType",
    "CompactPageAnnotationType",
    "CompactPawlsImageType",
    "CompactPawlsPageType",
    "CompactPawlsType",
    "ContentModality",
    "ConversationExport",
    "CorpusActionExecutionExport",
    "CorpusActionExport",
    "CorpusFolderExport",
    "DocumentPathExport",
    "FunsdAnnotationLoaderMapType",
    "FunsdAnnotationLoaderOutputType",
    "FunsdAnnotationType",
    "FunsdTokenType",
    "IngestionSourceExport",
    "LabelLookupPythonType",
    "LabelType",
    "ManualColumnExport",
    "ManualDatacellExport",
    "MessageVoteExport",
    "MetadataSchemaExport",
    "OpenContractCorpusTemplateType",
    "OpenContractCorpusType",
    "OpenContractCorpusV2Type",
    "OpenContractDocExport",
    "OpenContractsAnalysisTaskResult",
    "OpenContractsAnnotatedDocumentImportType",
    "OpenContractsAnnotationPythonType",
    "OpenContractsDocAnnotations",
    "OpenContractsExportDataJsonPythonType",
    "OpenContractsExportDataJsonPythonTypeV3",
    "OpenContractsExportDataJsonV2Type",
    "OpenContractsGeneratedCorpusPythonType",
    "OpenContractsLabelSetType",
    "OpenContractsRelationshipPythonType",
    "OpenContractsSinglePageAnnotationType",
    "PageAwareTextSpan",
    "PageFundsAnnotationsExportType",
    "PawlsPageBoundaryPythonType",
    "PawlsPagePythonType",
    "PawlsTokenPythonType",
    "SpanAnnotation",
    "StructuralAnnotationSetExport",
    "TextSpan",
    "TextSpanData",
    "TokenIdPythonType",
    "WorkerDocumentUploadMetadataType",
    "WorkerEmbeddingsType",
    "WorkerMetadataFieldType",
    "__version__",
]
