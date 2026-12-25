"""The guard that keeps working notes out of the public repository."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_public_tree.py"
SPEC = importlib.util.spec_from_file_location("check_public_tree", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
guard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(guard)

CONFIG = "nav:\n  - Overview: index.md\n  - Radii: reference/radii.md\n"


@pytest.mark.parametrize(
    ("path", "content"),
    [
        ("docs/RELEASE_SCOPE.md", b"plan"),
        ("docs/radii.md", b"same name as a listed page in another folder"),
        ("HANDOFF.md", b"notes"),
        ("index.md", b"listed page name, but outside docs"),
        (".claude/settings.json", b"{}"),
        ("data/registry.db", b""),
        ("data/registry.sqlite.zst", b""),
        (".env", b"TOKEN="),
        ("scripts/bake.py", b"x = 1\nSOURCE = '/root/workspace/registry'"),
        ("scripts/bake.py", b"SOURCE = 'C:\\Users\\someone\\registry'"),
    ],
)
def test_rejects_working_files(path: str, content: bytes) -> None:
    assert guard.problems(path, content, CONFIG)


@pytest.mark.parametrize(
    ("path", "content"),
    [
        ("README.md", b"# Package"),
        ("docs/index.md", b"# Overview"),
        ("docs/reference/radii.md", b"# Radii"),
        ("src/geometric_function_atlas/data/references.md", b"# References"),
        ("src/geometric_function_atlas/radii.py", b"url = 'https://example.org/root/x'"),
    ],
)
def test_accepts_public_files(path: str, content: bytes) -> None:
    assert guard.problems(path, content, CONFIG) == []
