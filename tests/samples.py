"""Values written as typed literals.

mypy checks each against its TypedDict and the tests check the same value
against the JSON Schema, so the two descriptions of a type cannot disagree
about it.
"""

from contract_data_model import (
    AnalyzerManifest,
    AnnotationLabelPythonType,
    CompactPawlsType,
    LabelType,
    OpenContractCorpusV2Type,
    OpenContractDocExport,
    OpenContractsExportDataJsonPythonTypeV3,
    OpenContractsExportDataJsonV2Type,
    OpenContractsGeneratedCorpusPythonType,
    OpenContractsLabelSetType,
    PageFundsAnnotationsExportType,
    WorkerDocumentUploadMetadataType,
)

DOCUMENT_HASH = "9f2c1d6a4b7e8035c1a9d2e4f60718293a4b5c6d7e8f90a1b2c3d4e5f6071829"
STRUCTURAL_SET_HASH = "0b1c2d3e4f5061728394a5b6c7d8e9f00112233445566778899aabbccddeeff0"

PARAGRAPH_LABEL: AnnotationLabelPythonType = {
    "id": "12",
    "color": "#4a5568",
    "description": "A paragraph of body text.",
    "icon": "paragraph",
    "text": "PARAGRAPH",
    "label_type": LabelType.SPAN_LABEL,
}

CONTRACT_LABEL: AnnotationLabelPythonType = {
    "id": "3",
    "color": "#e9785f",
    "description": "The document is a contract.",
    "icon": "file",
    "text": "Contract",
    "label_type": LabelType.DOC_TYPE_LABEL,
}

LABEL_SET: OpenContractsLabelSetType = {
    "id": 7,
    "title": "Commercial agreements",
    "description": "Labels for commercial agreements.",
    "icon_data": None,
    "icon_name": "labels.png",
    "creator": "user@example.com",
}

# What an analyzer suggests when it has no icon: PlasmaPDF's packaging helper
# and OpenContracts' analyzer importer both take a null name with null data.
LABEL_SET_WITHOUT_ICON: OpenContractsLabelSetType = {
    "id": "clause-classifier-labels",
    "title": "Clause classifier labels",
    "description": "Labels the clause classifier applies.",
    "icon_data": None,
    "icon_name": None,
    "creator": "user@example.com",
}

CORPUS: OpenContractCorpusV2Type = {
    "id": 21,
    "title": "Supplier agreements",
    "description": "Master service agreements and their amendments.",
    "icon_data": None,
    "icon_name": None,
    "creator": "user@example.com",
    "label_set": "7",
    "slug": "supplier-agreements",
    "post_processors": [],
    "preferred_embedder": None,
    "corpus_agent_instructions": None,
    "document_agent_instructions": None,
    "allow_comments": True,
}

TEXT_DOCUMENT: OpenContractDocExport = {
    "title": "Amendment No. 1",
    "content": "Amendment No. 1\n\nThe Term is extended by twelve (12) months.",
    "description": None,
    "pawls_file_content": [],
    "page_count": 1,
    "doc_labels": ["Contract"],
    "labelled_text": [
        {
            "id": "txt-0",
            "annotationLabel": "PARAGRAPH",
            "rawText": "Amendment No. 1",
            "page": 1,
            "annotation_json": {"start": 0, "end": 15, "text": "Amendment No. 1"},
            "parent_id": None,
            "annotation_type": "SPAN_LABEL",
            "structural": False,
            "content_modalities": ["TEXT"],
        },
        {
            "id": "txt-1",
            "annotationLabel": "PARAGRAPH",
            "rawText": "The Term is extended by twelve (12) months.",
            "page": 1,
            "annotation_json": {
                "start": 17,
                "end": 60,
                "text": "The Term is extended by twelve (12) months.",
            },
            "parent_id": "txt-0",
            "annotation_type": "SPAN_LABEL",
            "structural": False,
        },
    ],
    "relationships": [],
    "file_type": "text/plain",
    "structural_set_hash": STRUCTURAL_SET_HASH,
    "pdf_file_hash": DOCUMENT_HASH,
}

# Archive document annotations reference the label ID. Parser/worker
# annotations in TEXT_DOCUMENT and shared structural annotations use its name.
ARCHIVE_DOCUMENT: OpenContractDocExport = {
    **TEXT_DOCUMENT,
    "labelled_text": [
        {**annotation, "annotationLabel": PARAGRAPH_LABEL["id"]}
        for annotation in TEXT_DOCUMENT["labelled_text"]
    ],
}

AGREEMENT: OpenContractDocExport = {
    "title": "Agreement",
    "content": "One year.",
    "description": None,
    "pawls_file_content": [],
    "page_count": 1,
    "doc_labels": ["Contract"],
    "labelled_text": [
        {
            "id": "4410",
            "annotationLabel": PARAGRAPH_LABEL["id"],
            "rawText": "One year.",
            "page": 1,
            "annotation_json": {"start": 0, "end": 9, "text": "One year."},
            "parent_id": None,
            "annotation_type": "SPAN_LABEL",
            "structural": False,
        }
    ],
}

AMENDS_LABEL: AnnotationLabelPythonType = {
    "id": "14",
    "text": "Amends",
    "label_type": LabelType.RELATIONSHIP_LABEL,
    "color": "#e9785f",
    "description": "Amendment affecting an existing agreement.",
    "icon": "link",
}

CORPUS_EXPORT_V3: OpenContractsExportDataJsonPythonTypeV3 = {
    "version": "3.0",
    "annotated_docs": {"amendment-1.txt": ARCHIVE_DOCUMENT, "agreement.txt": AGREEMENT},
    "doc_labels": {CONTRACT_LABEL["id"]: CONTRACT_LABEL},
    "text_labels": {PARAGRAPH_LABEL["id"]: PARAGRAPH_LABEL, AMENDS_LABEL["id"]: AMENDS_LABEL},
    "corpus": CORPUS,
    "label_set": LABEL_SET,
    "structural_annotation_sets": {
        STRUCTURAL_SET_HASH: {
            "content_hash": STRUCTURAL_SET_HASH,
            "parser_name": "TxtParser",
            "parser_version": None,
            "page_count": 1,
            "token_count": 0,
            "pawls_file_content": [],
            "txt_content": TEXT_DOCUMENT["content"],
            "structural_annotations": [
                {
                    "id": "s-0",
                    "annotationLabel": "PARAGRAPH",
                    "rawText": "Amendment No. 1",
                    "page": 1,
                    "annotation_json": {"start": 0, "end": 15, "text": "Amendment No. 1"},
                    "parent_id": None,
                    "annotation_type": "SPAN_LABEL",
                    "structural": True,
                }
            ],
            "structural_relationships": [],
        }
    },
    "folders": [
        {
            "id": "4",
            "name": "Amendments",
            "description": "",
            "color": "#e9785f",
            "icon": "folder",
            "tags": ["2025"],
            "is_public": False,
            "parent_id": None,
            "path": "Amendments",
        }
    ],
    "document_paths": [
        {
            "document_ref": DOCUMENT_HASH,
            "folder_path": "Amendments",
            "path": "Amendments/amendment-1.txt",
            "version_number": 2,
            "parent_version_number": 1,
            "is_current": True,
            "is_deleted": False,
            "created": "2025-03-03T14:07:11.482913+00:00",
            "ingestion_source_name": "sharepoint",
            "external_id": "sp-8841",
        }
    ],
    "relationships": [
        {
            "id": "91",
            "relationshipLabel": "Amends",
            "source_annotation_ids": ["txt-1"],
            "target_annotation_ids": [4410],
            "structural": False,
        }
    ],
    "agent_config": {
        "corpus_agent_instructions": None,
        "document_agent_instructions": "Answer from the document only.",
    },
    "post_processors": [],
    "ingestion_sources": [
        {"name": "sharepoint", "source_type": "sharepoint", "config": {}, "active": True}
    ],
    "metadata_schema": {
        "fieldset_name": "Supplier agreements metadata",
        "fieldset_description": "",
        "columns": [
            {
                "id": "55",
                "name": "Effective date",
                "output_type": "str",
                "data_type": "DATE",
                "validation_config": None,
                "default_value": None,
                "help_text": "The date the amendment takes effect.",
                "display_order": 0,
            }
        ],
        "datacells": [
            {
                "column_id": "55",
                "document_ref": DOCUMENT_HASH,
                "data": {"value": "2025-03-03"},
                "data_definition": "str",
            }
        ],
    },
    "conversations": [
        {
            "id": "c-1",
            "title": "Renewal terms",
            "conversation_type": "thread",
            "agent_type": None,
            "is_public": False,
            "creator_email": "user@example.com",
            "created": "2025-03-04T09:00:00+00:00",
            "modified": "2025-03-04T09:05:00+00:00",
        }
    ],
    "messages": [
        {
            "id": "m-1",
            "conversation_id": "c-1",
            "content": "Does the extension change the notice period?",
            "message_type": "HUMAN",
            "state": "completed",
            "role": "user",
            "tool_name": None,
            "approved_by_email": None,
            "creator_email": "user@example.com",
            "created": "2025-03-04T09:00:00+00:00",
        }
    ],
    "message_votes": [
        {
            "message_id": "m-1",
            "vote_type": "upvote",
            "creator_email": "user@example.com",
            "created": "2025-03-04T09:01:00+00:00",
        }
    ],
    "action_trail": {
        "actions": [
            {
                "id": "a-1",
                "name": "Extract effective date",
                "action_type": "fieldset",
                "trigger": "add_document",
                "disabled": False,
                "fieldset_id": "55",
                "analyzer_id": None,
                "agent_config_id": None,
                "task_instructions": "",
                "pre_authorized_tools": [],
            }
        ],
        "executions": [
            {
                "id": "e-1",
                "action_name": "Extract effective date",
                "action_type": "fieldset",
                "document_id": "311",
                "status": "completed",
                "trigger": "add_document",
                "queued_at": "2025-03-03T14:07:12+00:00",
                "started_at": "2025-03-03T14:07:13+00:00",
                "completed_at": "2025-03-03T14:07:20+00:00",
                "duration_seconds": 7.0,
                "affected_objects": [{"type": "datacell", "id": 9001}],
                "error_message": "",
                "execution_metadata": {},
            }
        ],
        "stats": {"total_executions": 1, "completed": 1, "failed": 0, "exported_count": 1},
    },
}

# V2 keeps the corpus description at the top level; V3 moved it into a document.
CORPUS_EXPORT_V2: OpenContractsExportDataJsonV2Type = {
    "version": "2.0",
    "annotated_docs": CORPUS_EXPORT_V3["annotated_docs"],
    "doc_labels": CORPUS_EXPORT_V3["doc_labels"],
    "text_labels": CORPUS_EXPORT_V3["text_labels"],
    "corpus": CORPUS,
    "label_set": LABEL_SET,
    "structural_annotation_sets": CORPUS_EXPORT_V3["structural_annotation_sets"],
    "folders": CORPUS_EXPORT_V3["folders"],
    "document_paths": CORPUS_EXPORT_V3["document_paths"],
    "relationships": CORPUS_EXPORT_V3["relationships"],
    "agent_config": CORPUS_EXPORT_V3["agent_config"],
    "md_description": "# Supplier agreements\n",
    "md_description_revisions": [
        {
            "version": 1,
            "snapshot": "# Supplier agreements\n",
            "created": "2025-03-01T08:00:00+00:00",
            "author_email": "user@example.com",
        }
    ],
    "post_processors": [],
}

WORKER_UPLOAD: WorkerDocumentUploadMetadataType = {
    "title": "Amendment No. 1",
    "content": TEXT_DOCUMENT["content"],
    "page_count": 1,
    "file_type": "text/plain",
    "pawls_file_content": [],
    "target_path": "Amendments/amendment-1.txt",
    "target_folder_path": "Amendments",
    "doc_labels": ["Contract"],
    "labelled_text": TEXT_DOCUMENT["labelled_text"],
    "relationships": [],
    "text_labels": {"PARAGRAPH": PARAGRAPH_LABEL},
    "doc_labels_definitions": {"Contract": CONTRACT_LABEL},
    "embeddings": {
        "embedder_path": "sentence-transformers/all-MiniLM-L6-v2",
        "model_identity": "example-revision",
        "document_embedding": [0.012, -0.048, 0.33] * 128,
        "annotation_embeddings": {
            "txt-0": [0.2, 0.1, -0.05] * 128,
            "txt-1": [0.1, -0.2, 0.04] * 128,
        },
    },
    "parser_name": "TxtParser",
    "parser_version": "0.3.1",
    "custom_meta": {"language": "en"},
    "metadata": [
        {"column_name": "Effective date", "data_type": "DATE", "value": "2025-03-03"},
        {
            "column_name": "Governing law",
            "data_type": "CHOICE",
            "value": "New York",
            "validation_config": {"choices": ["New York", "Delaware"]},
        },
    ],
}

ANALYZER_MANIFEST: AnalyzerManifest = {
    "metadata": {
        "id": "clause.classifier.v1",
        "description": "Labels common commercial clauses.",
        "title": "Clause classifier",
        "dependencies": [],
        "author_name": "Open Source Legal",
        "author_email": "user@example.com",
        "more_details_url": "https://example.com/clause-classifier",
        "icon_base_64_data": "",
        "icon_name": "classifier.png",
    },
    "doc_labels": [CONTRACT_LABEL],
    "text_labels": [PARAGRAPH_LABEL],
    "label_set": LABEL_SET,
}

GENERATED_CORPUS: OpenContractsGeneratedCorpusPythonType = {
    "annotated_docs": {
        "311": {
            "doc_labels": [CONTRACT_LABEL["id"]],
            "labelled_text": ARCHIVE_DOCUMENT["labelled_text"],
        }
    },
    "doc_labels": {CONTRACT_LABEL["id"]: CONTRACT_LABEL},
    "text_labels": {PARAGRAPH_LABEL["id"]: PARAGRAPH_LABEL},
    "label_set": LABEL_SET_WITHOUT_ICON,
}

FUNSD_PAGE: PageFundsAnnotationsExportType = {
    "form": [
        {
            "box": (72.0, 90.5, 310.25, 104.0),
            "text": "Amendment No. 1",
            "label": "header",
            "words": [
                {"box": (72.0, 90.5, 168.0, 104.0), "text": "Amendment"},
                {"box": (172.0, 90.5, 196.0, 104.0), "text": "No."},
                {"box": (200.0, 90.5, 310.25, 104.0), "text": "1"},
            ],
            "linking": [],
            "id": 0,
            "parent_id": None,
        }
    ]
}


COMPACT_PAWLS: CompactPawlsType = {
    "v": 2,
    "p": [
        {
            "w": 612,
            "h": 792,
            "t": [
                (72, 90.5, 34, 12, "Term"),
                (72, 110, 200, 120, "", {"p": "scan.png", "f": "png", "ow": 800, "oh": 480}),
            ],
            "o": [0, None],
        },
        {"w": 612, "h": 792, "t": []},
    ],
}
