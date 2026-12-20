# Changelog

Versions follow the release series rule in the README: within a series the
data model only grows.

## 0.1.1

### Added

- `CompactPawlsType`, `CompactPawlsPageType` and `CompactPawlsImageType`
  describe compact PAWLS v2 in Python and JSON Schema, including character
  offsets and image metadata. Document exports still use expanded pages.
- `validate_archive` selects the schema by archive version. Callers can
  require a specific version and check that each corpus relationship
  endpoint resolves to exactly one annotation in a complete archive.
- Optional fields preserve conversation threads, message data, worker
  preparation and ingestion identifiers, and embedding model revisions.
- `contract_data_model.interop` adapts OpenContracts messages, spans and
  worker labels before validation. It also provides opt-in checks for
  compact annotation positions and worker embeddings.

### Fixed

- The release check now catches incompatible schema changes before the
  version bump and flags new enum values for reader upgrades.
- Validation escapes `/` and `~` in JSON Pointers and can report errors
  when a Python mapping contains both integer and string keys.
- The documentation clarifies where to resolve label IDs and names in
  archives, shared sets, analyzer results and worker uploads.

## 0.1.0

First release. The types are those of OpenContracts'
`opencontractserver/types/dicts.py`, with two additions.

### Added

- 55 `TypedDict`s for the JSON representations of the OpenContracts data
  model: the PAWLS token layer, annotations and their position formats,
  relationships, labels, document exports, corpus export formats V1 to V3,
  analyzer manifests and output, FUNSD export and the worker upload payload.
- `LabelType` and `ContentModality`, the enums whose values appear in them.
- `char_start` and `char_end` on `PawlsTokenPythonType`, optional, as Doc
  Chipper writes them.
- JSON Schema (draft 2020-12) generated from the types and shipped in the
  package: `contract_data_model.schema`.
- `contract_data_model.validation` (extra `validate`) to check a value
  against a type.
- `contract_data_model.compat` and `scripts/check_release_compat.py`, which
  fail a change that breaks the last release without starting a new series.

### Changed from the OpenContracts declarations

- A bare `dict` annotation is now `dict[str, Any]`. The JSON it describes is
  the same.
- `OpenContractsLabelSetType.icon_name` may be null, as PlasmaPDF declared it
  and as `OpenContractCorpusTemplateType.icon_name` already was. Analyzers
  suggest label sets with a null icon name beside null `icon_data`, and the
  OpenContracts importer reads the name only when there is icon data.
