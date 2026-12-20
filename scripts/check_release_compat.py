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
    """Skip the current release only while verifying its tagged, unchanged schema."""
    tags = _git(repo, "tag", "--merged", "HEAD", "--list", "v[0-9]*")
    if tags.returncode:
        raise RuntimeError(f"Could not list release tags: {tags.stderr.strip()}")
    candidates = set(tags.stdout.splitlines())
    current = f"v{new_version}"
    exclude = []
    if current in candidates:
        # Before a version bump the latest release is still the baseline,
        # including when testing an uncommitted change on the release commit.
        here = _git(repo, "tag", "--points-at", "HEAD", "--list", current)
        if (
            here.stdout.strip() == current
            and _git(repo, "diff", "--quiet", "HEAD", "--", SCHEMA_PATH).returncode == 0
        ):
            candidates.remove(current)
            exclude = ["--exclude", current]
    if not candidates:
        return None
    described = _git(repo, "describe", "--tags", "--abbrev=0", "--match", "v[0-9]*", *exclude)
    if described.returncode:
        raise RuntimeError(f"Could not identify the last release: {described.stderr.strip()}")
    return described.stdout.strip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--new-version", default=version("contract-data-model"))
    args = parser.parse_args(argv)

    try:
        tag = last_release(args.repo, args.new_version)
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 1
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
