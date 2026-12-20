"""Find changes between two versions of the schema that break a reader or writer.

Within a release series (``0.1.x``, later ``1.x``) the data model only grows:
a type or an optional key may be added, an enum may gain a value. Anything
else needs a new series, because packages that share these types pin a
series and must be released together to cross one.

    python -m contract_data_model.compat OLD.json NEW.json \
        --old-version 0.1.0 --new-version 0.1.1
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Keys that describe a schema without changing what it accepts.
_ANNOTATIONS = frozenset({"title", "description"})


def _shape(schema: Any) -> Any:
    """A schema without its annotations, for comparing what it accepts."""
    if isinstance(schema, dict):
        return {key: _shape(value) for key, value in schema.items() if key not in _ANNOTATIONS}
    if isinstance(schema, list):
        return [_shape(item) for item in schema]
    return schema


def breaking_changes(old: dict[str, Any], new: dict[str, Any]) -> list[str]:
    """Each change from ``old`` to ``new`` that is not purely additive."""
    problems: list[str] = []
    new_defs = new.get("$defs", {})
    for name, old_def in sorted(old.get("$defs", {}).items()):
        if name not in new_defs:
            problems.append(f"{name}: the type was removed")
            continue
        new_def = new_defs[name]
        if "enum" in old_def or "enum" in new_def:
            problems.extend(_enum_changes(name, old_def, new_def))
        elif "properties" in old_def or "properties" in new_def:
            problems.extend(_object_changes(name, old_def, new_def))
        elif _shape(old_def) != _shape(new_def):
            problems.append(f"{name}: the type changed")
    return problems


def _enum_changes(name: str, old_def: dict[str, Any], new_def: dict[str, Any]) -> list[str]:
    if "enum" not in old_def or "enum" not in new_def:
        return [f"{name}: the type changed"]
    removed = [value for value in old_def["enum"] if value not in new_def["enum"]]
    return [f"{name}: the value {value!r} was removed" for value in removed]


def _object_changes(name: str, old_def: dict[str, Any], new_def: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    old_props, new_props = old_def.get("properties", {}), new_def.get("properties", {})
    old_required = set(old_def.get("required", []))
    new_required = set(new_def.get("required", []))
    for key in sorted(old_props):
        if key not in new_props:
            problems.append(f"{name}.{key}: the key was removed")
            continue
        if _shape(old_props[key]) != _shape(new_props[key]):
            problems.append(f"{name}.{key}: the key's type changed")
        if key in old_required and key not in new_required:
            problems.append(f"{name}.{key}: the key was required and is now optional")
        if key not in old_required and key in new_required:
            problems.append(f"{name}.{key}: the key was optional and is now required")
    for key in sorted(set(new_props) - set(old_props)):
        if key in new_required:
            problems.append(f"{name}.{key}: a required key was added")
    old_rest = {k: v for k, v in old_def.items() if k not in ("properties", "required")}
    new_rest = {k: v for k, v in new_def.items() if k not in ("properties", "required")}
    if _shape(old_rest) != _shape(new_rest):
        problems.append(f"{name}: the type changed")
    return problems


def release_series(version: str) -> str:
    """The series a version belongs to: ``0.1`` for ``0.1.4``, ``1`` for ``1.4.2``."""
    parts = version.lstrip("v").split(".")
    if len(parts) < 2 or not parts[0].isdigit() or not parts[1].isdigit():
        raise ValueError(f"Not a release version: {version!r}")
    return parts[0] if int(parts[0]) > 0 else f"{parts[0]}.{parts[1]}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m contract_data_model.compat",
        description="Fail if NEW breaks OLD without starting a new release series.",
    )
    parser.add_argument("old", type=Path, help="schema file of the last release")
    parser.add_argument("new", type=Path, help="schema file to check")
    parser.add_argument("--old-version", required=True)
    parser.add_argument("--new-version", required=True)
    args = parser.parse_args(argv)

    old = json.loads(args.old.read_text(encoding="utf-8"))
    new = json.loads(args.new.read_text(encoding="utf-8"))
    for name, previous in old.get("$defs", {}).items():
        if "enum" in previous:
            values = new.get("$defs", {}).get(name, {}).get("enum", [])
            for value in values:
                if value not in previous["enum"]:
                    print(
                        f"{name} gained {value!r}. Upgrade readers before emitting this value. "
                        "Older schemas reject it."
                    )

    problems = breaking_changes(old, new)
    if not problems:
        print(f"No breaking changes since {args.old_version}.")
        return 0
    old_series, new_series = release_series(args.old_version), release_series(args.new_version)
    if old_series != new_series:
        print(
            f"{len(problems)} breaking change(s) since {args.old_version}, "
            f"released as a new series ({old_series} -> {new_series}):"
        )
        for problem in problems:
            print(f"  {problem}")
        return 0
    print(
        f"{args.new_version} is in the same series as {args.old_version} ({old_series}.x) "
        "but breaks it. Make the change additive, or start a new series:",
        file=sys.stderr,
    )
    for problem in problems:
        print(f"  {problem}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
