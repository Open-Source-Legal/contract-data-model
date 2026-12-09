# Fixtures

| File | What it is |
|---|---|
| `doc_export_text.json` | Doc Chipper 0.3.1 text parser output (paragraph chunker) for a short agreement, unedited. |
| `doc_export_pdf.json` | Tokens Doc Chipper 0.3.1 extracted from the first page of its `sample_contract.pdf` (first 24), with its token offsets. The annotations over them were assembled by hand in the three position formats: v1 tokens, compact v2 (from Doc Chipper's encoder) and an image token. |
| `corpus_export_v1_2022.json` | `data.json` from an archive OpenContracts wrote in 2022, cut down to one page and two annotations. Email addresses replaced. It predates keys the types now require; `test_documents.py` pins which. |

Typed sample values for the other formats are in `tests/samples.py`.
