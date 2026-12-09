# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this is

`contract-data-model` (package `contract_data_model` under `src/`) declares the JSON representations of the OpenContracts data model as `TypedDict`s, and ships the JSON Schema generated from them. OpenContracts, Doc Chipper, Tabula Razer and PlasmaPDF depend on it, so a change here reaches all of them. The README is the user-facing reference.

## Commands

```bash
uv venv && uv pip install -e ".[dev]"

.venv/bin/pytest                                    # all tests
.venv/bin/pytest tests/test_schema.py::test_name    # one test
.venv/bin/mypy                                      # strict, over src, tests and scripts
uvx ruff@0.16.9 check src tests scripts             # CI pins this ruff version
uvx ruff@0.16.9 format --check src tests scripts

.venv/bin/python -m contract_data_model.schema --write   # regenerate the schema after changing a type
.venv/bin/python scripts/check_release_compat.py         # compare the schema with the last release tag
```

## Rules

- **Within a release series the data model only grows** (README, "Versions"). A new key is `NotRequired`. `contract_data_model/compat.py` defines what is breaking; CI runs it against the last release tag. A breaking change needs a new series and a coordinated release of every package that depends on this one.
- **The shipped schema is generated.** Never edit `schemas/contract-data-model.schema.json` by hand. `tests/test_schema.py` fails when it does not match the types. `pydantic` is pinned exactly in the `schema` extra because the generated text must be reproducible.
- **Type modules import only `typing`, `typing_extensions` and each other.** `schema.py` imports pydantic and `validation.py` imports jsonschema inside functions, so importing the package needs neither.
- **Type names are part of the contract.** The other packages import them by name; do not rename one.
- **Only JSON shapes belong here.** Server concerns (permissions, job status, Django protocols) stay in OpenContracts.
- Every exported type goes in `__init__.py` and `__all__` (`tests/test_public_api.py` checks). Add a typed value to `tests/samples.py` for a new archive format.
- Never credit Claude or Claude Code in commits, pull requests or files.
