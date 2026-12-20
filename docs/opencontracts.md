# Reading OpenContracts exports and worker uploads

Some producers omit fields a reader of the shared 0.1 types expects.
The helpers in `contract_data_model.interop` adapt decoded JSON before
validation. They leave the input untouched and retain unknown keys.
Unchanged nested data such as page lists can be shared with the input.

```python
from contract_data_model.interop import (
    normalize_archive,
    normalize_document,
    normalize_worker_upload,
)
from contract_data_model.validation import validate

archive = normalize_archive(raw_v3)
validate(archive, "OpenContractsExportDataJsonPythonTypeV3")

document = normalize_document(raw_document)
validate(document, "OpenContractDocExport")

metadata = normalize_worker_upload(raw_upload)
validate(metadata, "WorkerDocumentUploadMetadataType")
```

## What normalization supplies

- **Spans.** When a span omits `text`, valid character offsets select
  `content[start:end]`, or `txt_content[start:end]` in a structural set.
  The end is exclusive. A section's `rawText` can contain only the heading.
  Explicit text is preserved. Invalid offsets leave the missing field for
  validation to report.
- **Conversations.** Missing `agent_type` becomes null on a conversation.
  Document hashes, thread state, reply IDs and message data survive.
- **Messages.** OpenContracts reads `msg_type` and defaults an absent value
  to `HUMAN`. Run `normalize_archive` before sending an archive back as well.
  It copies the available spelling to both `msg_type` and `message_type`.
  Conflicting values raise `ValueError`. Missing roles are inferred for
  `HUMAN` (user), `LLM` (assistant) and `SYSTEM` (system). An unknown type
  needs an explicit role. Missing `tool_name` and `approved_by_email` become null.
- **Worker labels.** The worker sends definitions before the server assigns
  database IDs. A missing `id` in `text_labels` or `doc_labels_definitions`
  gets the local map key for validation. Existing IDs are preserved. Keep
  these local identifiers separate from persisted label IDs.

These helpers require no extra dependencies. Validating the result requires
the `validate` extra. Normalization leaves unrelated missing fields alone.

## Additional checks before upload

These checks are opt-in and raise `ValueError` for invalid input.

```python
from contract_data_model.interop import (
    validate_compact_annotation,
    validate_worker_embeddings,
)

validate_compact_annotation({"v": 2, "p": {"0": {"b": [10, 20, 80, 30], "t": "3-5,7"}}})
validate_worker_embeddings(
    metadata["embeddings"], model_identity=configured_revision, dimension=384
)
```

The compact position check verifies four coordinates and ascending token
ranges without allocating the selected tokens. It allows an empty token
string for a bounds-only selection. A check against page content still
requires the document.

Use the receiving server's configured model revision and vector dimension.
Each supplied vector must be finite, nonzero and the requested length.
Servers verifying a revision require `model_identity`. Older uploads without
it still pass ordinary shape validation. The server remains responsible for
checking its available models, supported dimensions and ingestion policy.
