# Fixtures

| File | What it is |
|---|---|
| `doc_export_text.json` | Doc Chipper 0.3.1 text parser output (paragraph chunker) for a short agreement, unedited. |
| `doc_export_pdf.json` | Tokens Doc Chipper 0.3.1 extracted from the first page of its `sample_contract.pdf` (first 24), with its token offsets. The annotations over them were assembled by hand in the three position formats: v1 tokens, compact v2 (from Doc Chipper's encoder) and an image token. |
| `corpus_export_v1_2022.json` | `data.json` from an archive OpenContracts wrote in 2022, cut down to one page and two annotations. Email addresses replaced. It predates keys the types now require; `test_documents.py` pins which. |

Typed sample values for the other formats are in `tests/samples.py`.

Two fixtures exercise [OpenContracts at 98b6fe2](https://github.com/Open-Source-Legal/OpenContracts/tree/98b6fe27c827546501ec1fe004446f8529aee5fe)
using its packaging functions in isolation with synthetic input.

- `opencontracts_thread.json` contains all three lists from
  `opencontractserver/utils/export_v2.py::package_conversations` for a
  document conversation with a human question and an assistant reply.
- `opencontracts_worker.json` is the result of
  `scripts/remote_ingest/oc_remote_ingest.py::_build_metadata` for one text
  span and one document label, before adding an ingestion run or embeddings.
