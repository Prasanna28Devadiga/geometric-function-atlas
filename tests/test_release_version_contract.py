"""Release identity, frozen publication, and published installer defaults."""

import json
from pathlib import Path

from geometric_function_atlas import __version__

ROOT = Path(__file__).resolve().parents[1]


def test_080_identity_is_consistent() -> None:
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert __version__ == "0.8.0"
    assert "\nversion: 0.8.0\n" in citation
    assert "\ndate-released: 2026-12-27\n" in citation
    assert "\n## 0.8.0 — 2026-12-27\n" in changelog


def test_release_procedure_selects_single_current_wheel() -> None:
    procedure = (ROOT / "docs/RELEASING.md").read_text(encoding="utf-8")
    assert 'assert len(wheels) == 1' in procedure
    assert 'scripts/check_clean_install.py "$wheel"' in procedure
    assert 'scripts/check_uv_tool_install.py "$wheel" --python 3.12' in procedure
    assert 'dist/geometric_function_atlas-0.5.0-py3-none-any.whl' not in procedure


def test_installers_target_published_080_after_pypi_release() -> None:
    wheel = "releases/download/v0.8.0/geometric_function_atlas-0.8.0-py3-none-any.whl"
    for name in ("install.sh", "install.ps1"):
        assert wheel in (ROOT / "scripts" / name).read_text(encoding="utf-8")


def test_frozen_pypi_manifest_targets_the_verified_080_release() -> None:
    manifest = json.loads((ROOT / ".github/pypi-publish.json").read_text(encoding="utf-8"))
    assert manifest["tag"] == "v0.8.0"
    assert manifest["commit"] == "9e90ad29d455421f1ad4b29bfd2bf258211022e8"
    assert manifest["assets"]["wheel"]["name"] == "geometric_function_atlas-0.8.0-py3-none-any.whl"
