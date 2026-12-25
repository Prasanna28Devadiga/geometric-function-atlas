#!/usr/bin/env python3
"""Keep working notes and machine-specific files out of the public repository.

    python scripts/check_public_tree.py              # check the tracked files
    python scripts/check_public_tree.py --pre-push   # check commits about to be pushed

A Markdown page is public only if it is listed in ``mkdocs.yml`` (``nav`` or
``not_in_nav``) or is one of the few pages allowed below. Plans, reviews,
audits, and handoff notes belong in the private research repository.

The second form reads Git's pre-push input and checks every new commit, because
a file that is added and later deleted is still public in the history. Enable it
by calling it from ``.git/hooks/pre-push``.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections.abc import Iterable

ALLOWED_MARKDOWN = re.compile(
    r"(README|CHANGELOG)\.md|src/geometric_function_atlas/data/[^/]+\.md"
)
LOCAL_FILE = re.compile(
    r"(^|/)(\.env(\..+)?|\.claude|\.hermes|\.cursor)(/|$)"
    r"|\.(db|sqlite3?|pem|key|bak|log)(\.[a-z0-9]+)?$",
    re.IGNORECASE,
)
LOCAL_PATH = re.compile(
    rb"(?<![\w.])/(?:root|home/[a-z][\w-]*|mnt/[a-z])/[\w.-]|[A-Z]:\\{1,2}Users\\{1,2}\w"
)
SELF = ("scripts/check_public_tree.py", "tests/test_public_tree.py")


def problems(path: str, content: bytes, site_config: str) -> list[str]:
    """Return the reasons why one file should not be public."""
    found = []
    if LOCAL_FILE.search(path):
        found.append(f"{path}: local or generated file")
    if path.endswith(".md") and not ALLOWED_MARKDOWN.fullmatch(path):
        page = path.removeprefix("docs/")
        listed = re.search(rf"(?<![\w./-])/?{re.escape(page)}\s*$", site_config, re.MULTILINE)
        if page == path or not listed:
            found.append(f"{path}: Markdown page not listed in mkdocs.yml")
    if path not in SELF and (match := LOCAL_PATH.search(content)):
        line = content.count(b"\n", 0, match.start()) + 1
        found.append(f"{path}:{line}: path on a developer's machine")
    return found


def _git(*args: str, check: bool = True) -> bytes:
    return subprocess.run(["git", *args], check=check, capture_output=True).stdout


def _names(output: bytes) -> list[str]:
    return [name for name in output.decode("utf-8", "surrogateescape").split("\0") if name]


def check_files(revision: str, paths: Iterable[str]) -> list[str]:
    """Check paths as stored in a commit, or in the index when revision is empty."""
    config = _git("show", f"{revision}:mkdocs.yml", check=False).decode("utf-8", "replace")
    return [
        problem
        for path in paths
        for problem in problems(path, _git("show", f"{revision}:{path}", check=False), config)
    ]


def check_push(lines: Iterable[str], remote: str) -> list[str]:
    """Check every commit in a push that the remote does not have yet."""
    found = []
    for line in lines:
        local_sha = line.split()[1]
        if set(local_sha) == {"0"}:  # a branch deletion
            continue
        for commit in _git("rev-list", local_sha, "--not", f"--remotes={remote}").decode().split():
            changed = _git(
                "diff-tree", "--root", "-r", "-m", "-z", "--no-commit-id", "--name-only",
                "--diff-filter=d", commit,
            )
            found += [f"{commit[:7]} {item}" for item in check_files(commit, sorted(set(_names(changed))))]
    return found


def main(arguments: list[str]) -> int:
    if arguments[:1] == ["--pre-push"]:
        remote = arguments[1] if len(arguments) > 1 else "origin"
        found = check_push(sys.stdin, remote)
    else:
        found = check_files("", _names(_git("ls-files", "-z")))
    if found:
        print("These files should not be in the public repository:", file=sys.stderr)
        print("\n".join(f"  {item}" for item in found), file=sys.stderr)
        return 1
    print("public tree: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
