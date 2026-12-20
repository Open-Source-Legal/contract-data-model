"""``scripts/check_release_compat.py`` against real git repositories."""

import json
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from contract_data_model.schema import json_schema

SCRIPT = Path(__file__).parents[1] / "scripts" / "check_release_compat.py"
SCHEMA_PATH = Path("src/contract_data_model/schemas/contract-data-model.schema.json")

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")


class Repo:
    """A throwaway repository holding only the schema file."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._git("init", "-q", "-b", "main")
        (path / SCHEMA_PATH).parent.mkdir(parents=True)

    def _git(self, *args: str) -> None:
        identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
        subprocess.run(["git", "-C", str(self.path), *identity, *args], check=True)

    def commit(self, change: Callable[[dict[str, Any]], None] | None = None) -> None:
        """Commit the shipped schema, with ``change`` applied to its definitions."""
        schema = json_schema()
        if change is not None:
            change(schema["$defs"])
        (self.path / SCHEMA_PATH).write_text(json.dumps(schema), encoding="utf-8")
        self._git("add", "-A")
        self._git("commit", "-q", "--allow-empty", "-m", "schema")

    def tag(self, name: str) -> None:
        self._git("tag", name)

    def check(self, new_version: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--repo", str(self.path), "--new-version", new_version],
            capture_output=True,
            text=True,
        )


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    return Repo(tmp_path)


def _drop_token_offsets(defs: dict[str, Any]) -> None:
    del defs["PawlsTokenPythonType"]["properties"]["char_start"]


def _add_confidence(defs: dict[str, Any]) -> None:
    defs["PawlsTokenPythonType"]["properties"]["confidence"] = {"type": "number"}


def test_the_first_release_has_nothing_to_compare_with(repo: Repo) -> None:
    repo.commit()

    result = repo.check("0.1.0")

    assert result.returncode == 0
    assert "No earlier release to compare with." in result.stdout


def test_an_additive_change_after_a_release_passes(repo: Repo) -> None:
    repo.commit()
    repo.tag("v0.1.0")
    repo.commit(_add_confidence)

    result = repo.check("0.1.1")

    assert result.returncode == 0, result.stderr
    assert "No breaking changes since 0.1.0." in result.stdout


def test_a_breaking_change_in_the_released_series_fails(repo: Repo) -> None:
    repo.commit()
    repo.tag("v0.1.0")
    repo.commit(_drop_token_offsets)

    result = repo.check("0.1.1")

    assert result.returncode == 1
    assert "PawlsTokenPythonType.char_start: the key was removed" in result.stderr


def test_a_breaking_change_passes_once_the_version_starts_a_new_series(repo: Repo) -> None:
    repo.commit()
    repo.tag("v0.1.0")
    repo.commit(_drop_token_offsets)

    result = repo.check("0.2.0")

    assert result.returncode == 0, result.stderr
    assert "released as a new series (0.1 -> 0.2)" in result.stdout


def test_a_release_commit_is_compared_with_the_release_before_it(repo: Repo) -> None:
    """The publish workflow runs on the tagged commit, which must not compare with itself."""
    repo.commit()
    repo.tag("v0.1.0")
    repo.commit(_drop_token_offsets)
    repo.tag("v0.1.1")

    result = repo.check("0.1.1")

    assert result.returncode == 1
    assert "0.1.1 is in the same series as 0.1.0" in result.stderr


def test_a_tag_that_is_not_a_release_is_ignored(repo: Repo) -> None:
    repo.commit()
    repo.tag("experiment")
    repo.commit(_drop_token_offsets)

    result = repo.check("0.1.0")

    assert result.returncode == 0
    assert "No earlier release to compare with." in result.stdout


def test_before_a_version_bump_the_latest_tag_is_the_baseline(repo: Repo) -> None:
    repo.commit()
    repo.tag("v0.1.0")
    repo.commit(_drop_token_offsets)

    result = repo.check("0.1.0")

    assert result.returncode == 1
    assert "PawlsTokenPythonType.char_start: the key was removed" in result.stderr


def test_local_changes_on_a_release_commit_are_checked(repo: Repo) -> None:
    repo.commit()
    repo.tag("v0.1.0")
    assert repo.check("0.1.0").returncode == 0

    schema = json_schema()
    _drop_token_offsets(schema["$defs"])
    (repo.path / SCHEMA_PATH).write_text(json.dumps(schema), encoding="utf-8")

    result = repo.check("0.1.0")
    assert result.returncode == 1
    assert "PawlsTokenPythonType.char_start: the key was removed" in result.stderr


def test_a_git_error_is_not_treated_as_the_first_release(repo: Repo) -> None:
    # No commit yet, so HEAD cannot be resolved.
    result = repo.check("0.1.0")
    assert result.returncode == 1
    assert "Could not list release tags" in result.stderr
