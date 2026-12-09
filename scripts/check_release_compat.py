"""Compare the working tree's schema with the last release's.

Fails when the schema breaks the last release without starting a new release
series (see ``contract_data_model.compat``). Run from CI on every change:

    python scripts/check_release_compat.py
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

from contract_data_model import compat

SCHEMA_PATH = "src/contract_data_model/schemas/contract-data-model.schema.json"


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def last_release(repo: Path, new_version: str) -> str | None:
    """The newest release tag reachable from HEAD, other than this version's own."""
    described = _git(
        repo,
        "describe",
        "--tags",
        "--abbrev=0",
        "--match",
        "v[0-9]*",
        "--exclude",
        f"v{new_version}",
    )
    return described.stdout.strip() if described.returncode == 0 else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--new-version", default=version("contract-data-model"))
    args = parser.parse_args(argv)

    tag = last_release(args.repo, args.new_version)
    if tag is None:
        print("No earlier release to compare with.")
        return 0
    released = _git(args.repo, "show", f"{tag}:{SCHEMA_PATH}")
    if released.returncode != 0:
        print(f"Could not read the schema of {tag}: {released.stderr.strip()}", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory() as scratch:
        old = Path(scratch) / "released.schema.json"
        old.write_text(released.stdout, encoding="utf-8")
        return compat.main(
            [
                str(old),
                str(args.repo / SCHEMA_PATH),
                "--old-version",
                tag.removeprefix("v"),
                "--new-version",
                args.new_version,
            ]
        )


if __name__ == "__main__":
    raise SystemExit(main())
