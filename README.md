# Contract Data Model

The JSON representations of the [OpenContracts](https://github.com/Open-Source-Legal/OpenContracts)
data model, as Python types and as JSON Schema.

OpenContracts, [Doc Chipper](https://github.com/Open-Source-Legal/doc-chipper),
[Tabula Razer](https://github.com/Open-Source-Legal/tabula-razer) and
[PlasmaPDF](https://github.com/Jsv4/plasmapdf) all read or write the same
JSON: a document's PAWLS token layer, its annotations and relationships, and
the archives they travel in. This package is the one declaration of those
shapes.

See [Reading OpenContracts exports and worker uploads](docs/opencontracts.md)
for adapting native conversations, offset-only spans and worker label definitions.

```bash
pip install contract-data-model
```

Python 3.10 or later. The only dependency is `typing_extensions`.

## Types

Every type is importable from `contract_data_model`. They are `TypedDict`s,
so a value is a plain `dict` and costs nothing at run time.

```python
from contract_data_model import OpenContractDocExport, PawlsPagePythonType

def page_count(export: OpenContractDocExport) -> int:
    pages: list[PawlsPagePythonType] = export["pawls_file_content"]
    return len(pages) or export["page_count"]
```

| Module | Describes |
|---|---|
| `pawls` | The PAWLS token layer: pages, and the text and image tokens on them |
| `annotations` | Annotations, their position formats (v1 tokens, compact v2, character spans) and relationships |
| `labels` | Annotation labels and label sets |
| `documents` | `OpenContractDocExport`: a parsed document with its annotations |
| `corpus_export` | `data.json` of a corpus export archive, formats V1, V2 and V3 |
| `analyzers` | Analyzer manifests and analyzer output |
| `worker_upload` | The metadata a remote ingest worker uploads with a document |
| `funsd` | FUNSD-format annotation export |
| `enums` | `LabelType`, `ContentModality` |

The types describe what is written today. Archives written by old releases
of OpenContracts omit keys that are now required (`structural`, `parent_id`
and `annotation_type` on an annotation, for example), so code that reads old
archives must read those keys with a default.

### Compact PAWLS

`CompactPawlsType` describes the compact v2 token layer emitted by Doc Chipper.
Its `p` array gives pages in order. Each page has a width, height, tokens and
an optional list of character offsets parallel to the tokens. For example,

```json
{"v": 2, "p": [{"w": 612, "h": 792, "t": [[72, 90, 34, 12, "Term"]], "o": [0]}]}
```

Validate this layer with `validate(layer, "CompactPawlsType")`. As with FUNSD,
the fixed-length Python tuples serialize to JSON arrays. The page position
is its zero-based index. An offset is a start in `content` or null when
unknown. The end is the start plus the length of the token text.

`OpenContractDocExport.pawls_file_content` still takes expanded pages.
Expand a compact layer with the parser's `expand_pawls_pages` before
validating the whole document. Compact annotation positions use a separate
`CompactAnnotationJsonType` with a page map.

## JSON Schema

The same shapes as JSON Schema (draft 2020-12), generated from the types and
shipped in the package, for other languages and for checking data.

```python
from contract_data_model.schema import json_schema, schema_for

json_schema()                         # every type, under "$defs"
schema_for("OpenContractDocExport")   # a schema that validates one type
```

The file is `src/contract_data_model/schemas/contract-data-model.schema.json`.
TypeScript types can be generated from it, for example with
`json-schema-to-typescript`.

## Resolving label references

The same string field can refer to a different lookup depending on the payload.
For a label with `id="12"` and `text="PARAGRAPH"`, an archive document uses
`"12"` and its shared structural set uses `"PARAGRAPH"`.

| Payload | Field | Resolve against |
|---|---|---|
| Corpus archive | Document `doc_labels[]` | Label text in the values of the archive's `doc_labels` map |
| Corpus archive | Document `labelled_text[].annotationLabel` | Key of `text_labels`, normally the stringified label ID |
| Shared structural set | `annotationLabel` | Label text and annotation type |
| Corpus or structural relationship | `relationshipLabel` | Label text with type `RELATIONSHIP_LABEL` |
| Analyzer results | `doc_labels[]` and `annotationLabel` | Analyzer-local `id` in the corresponding label definitions |
| Worker upload | `doc_labels[]`, `annotationLabel`, `relationshipLabel` | Name in `doc_labels_definitions` or `text_labels` |

For corpus-level relationships, use annotation IDs that are unique across
the archive, including shared sets. Use the same string spelling for each ID
and its references. An annotation with a null ID cannot be a target.

## Checking a value

```bash
pip install "contract-data-model[validate]"
```

```python
from contract_data_model.validation import validate, violations

validate(export, "OpenContractDocExport")    # raises DataModelValidationError
violations(export, "OpenContractDocExport")  # or list what is wrong, with JSON pointers
```

Keys a type does not declare are accepted.

For a current corpus export, `validate_archive(data)` from
`contract_data_model.validation` selects the schema by version.
An absent marker or `"1.0"` selects V1. Only `"2.0"` and `"3.0"` select V2
and V3 respectively. Pass `expected_version="3.0"` to require that format.
For a complete archive, pass `check_relationships=True` to require each
corpus-level relationship endpoint to resolve to exactly one annotation.
Leave this off when reading a subset of the documents in a corpus.

The ordinary `validate` function continues to check shape alone. Older
archives may need the defaults described above before validation.

## Versions

Several packages share these types, so a change here reaches all of them.

- **Within a release series the data model only grows.** A series is `0.1.x`
  while the major version is 0, then `1.x`. A new type, a new optional key
  and a new enum value are allowed. Removing or renaming a type or key,
  changing a key's type, and changing whether a key is required are not.
- **Anything else starts a new series** (`0.1` to `0.2`).
- **A library depends on a series** (`contract-data-model>=0.1,<0.2`). An
  application pins one release.

Deploy readers before writers start emitting a new enum value. An older
schema accepts unknown object keys but rejects unknown enum values.
`contract_data_model.compat` reports additions as rollout reminders.

CI runs `scripts/check_release_compat.py` against the last reachable release
even before the package version is bumped. On the release commit with an
unchanged schema it skips that commit's own tag to check the prior release.

## Development

```bash
uv venv && uv pip install -e ".[dev]"

.venv/bin/pytest
.venv/bin/mypy
uvx ruff@0.16.9 check src tests scripts
uvx ruff@0.16.9 format --check src tests scripts
```

After changing a type, regenerate the schema and commit it with the change:

```bash
.venv/bin/python -m contract_data_model.schema --write
```

A new type goes in the module for its area and in `__init__.py`.
`tests/samples.py` holds a typed value for each archive format: mypy checks
it against the type and the tests check it against the schema.

## Part of the Open Source Legal stack

Open-source infrastructure for legal AI. Each project works on its own, and they are built to fit together.

| Layer | Project | What it does |
| --- | --- | --- |
| Backend | [OpenContracts](https://github.com/Open-Source-Legal/OpenContracts) | Document backend: ingestion, annotation, permissions, citation graph and agents behind GraphQL, REST and MCP |
| Parse | [Doc Chipper](https://github.com/Open-Source-Legal/doc-chipper) · [Warp-Ingest](https://github.com/Open-Source-Legal/Warp-Ingest) | PDF, DOCX and text in; text, token layout and structure out |
| Word | [Docxodus](https://github.com/JSv4/Docxodus) · [Python-Redlines](https://github.com/JSv4/Python-Redlines) | Render, edit and redline .docx with native tracked changes |
| Extract | [Tabula Razer](https://github.com/Open-Source-Legal/tabula-razer) | Run a fieldset across a corpus and get grounded JSONL per field |
| Data model | **contract-data-model** (this repository) | Token layers, annotations and relationships as Python types and JSON Schema |
| Display | [react-contract-annotate](https://github.com/Open-Source-Legal/react-contract-annotate) | Control-free React viewer and annotator for PDF and DOCX |

Recipe: [give an AI agent Word tracked changes](https://opensource.legal/articles/give-an-agent-word-tracked-changes). More projects and guides at [opensource.legal](https://opensource.legal).

## License

MIT. See `LICENSE` and `NOTICE`.
