"""Check that built archives contain only the intended public package surface."""

from __future__ import annotations

import sys
import tarfile
import zipfile
from pathlib import Path


def _assert_common(names: list[str], *, archive: Path) -> None:
    joined = "\n".join(names)
    assert not any("gft_registry" in name for name in names), (
        f"{archive.name} contains the old import package"
    )
    forbidden_suffixes = (
        ".db",
        ".sqlite",
        ".sqlite-shm",
        ".sqlite-wal",
        ".env",
        ".pem",
        ".key",
        ".secret",
        ".audit",
        ".log",
    )
    assert not any(name.lower().endswith(forbidden_suffixes) for name in names), (
        f"{archive.name} contains a private/data/audit artifact"
    )
    assert not any("__pycache__" in name or name.endswith(".pyc") for name in names), (
        f"{archive.name} contains a Python cache"
    )
    assert "geometric_function_atlas/py.typed" in joined, (
        f"{archive.name} is missing py.typed"
    )
    assert "geometric_function_atlas/schema/result.schema.json" in joined, (
        f"{archive.name} is missing the result schema"
    )
    assert "geometric_function_atlas/schema/sharp-bound.schema.json" in joined, (
        f"{archive.name} is missing the sharp-bound schema"
    )
    for module in ("algebraic", "sharp_functionals", "sharp_replay"):
        assert f"geometric_function_atlas/{module}.py" in joined, (
            f"{archive.name} is missing the {module} module"
        )
    assert "geometric_function_atlas/schema/error.schema.json" in joined, (
        f"{archive.name} is missing the error schema"
    )
    assert "geometric_function_atlas/schema/snapshot-manifest.schema.json" in joined, (
        f"{archive.name} is missing the snapshot manifest schema"
    )
    for data_artifact in (
        "data/manifest.json",
        "data/classes.json",
        "data/expansions.json",
        "data/bounds.json",
        "data/certificates.json",
        "data/open_problems.json",
        "data/proof_meta.json",
        "data/reconciliation.json",
        "data/crypto_lab_leaderboard.json",
        "data/references.md",
    ):
        assert f"geometric_function_atlas/{data_artifact}" in joined, (
            f"{archive.name} is missing baked artifact {data_artifact}"
        )


def check_wheel(archive: Path) -> None:
    with zipfile.ZipFile(archive) as handle:
        names = handle.namelist()
        metadata = next(
            handle.read(name).decode("utf-8")
            for name in names
            if name.endswith(".dist-info/METADATA")
        )
        entry_points = next(
            handle.read(name).decode("utf-8")
            for name in names
            if name.endswith(".dist-info/entry_points.txt")
        )
    _assert_common(names, archive=archive)
    assert "Name: geometric-function-atlas" in metadata
    assert "geometric-function-atlas = geometric_function_atlas.cli:main" in entry_points
    assert "gfa = geometric_function_atlas.cli:main" in entry_points


def check_sdist(archive: Path) -> None:
    with tarfile.open(archive, "r:gz") as handle:
        names = handle.getnames()
    _assert_common(names, archive=archive)
    assert any(name.endswith("/src/geometric_function_atlas/__init__.py") for name in names)
    assert any(name.endswith("/scripts/install.sh") for name in names)
    assert any(name.endswith("/scripts/install.ps1") for name in names)
    assert any(name.endswith("/scripts/check_distribution.py") for name in names)
    assert any(name.endswith("/scripts/check_clean_install.py") for name in names)
    assert any(name.endswith("/scripts/check_uv_tool_install.py") for name in names)
    assert any(name.endswith("/.github/workflows/ci.yml") for name in names)
    assert any(name.endswith("/CHANGELOG.md") for name in names)
    assert any(name.endswith("/docs/workflows/sharp-functionals.md") for name in names)
    assert any(name.endswith("/docs/assets/sine-domain.svg") for name in names)
    assert any(name.endswith("/docs/assets/polynomial.svg") for name in names)
    for workflow_file in (
        "class_geometry.py", "sharp_radius.py", "coefficient_comparison.py",
        "conjecture_counterexample.py", "alexander_transform.py", "_curves.py",
        "literature_coefficient_audit.py", "custom_class.py", "radius_atlas.py",
    ):
        assert any(name.endswith(f"/examples/research_workflows/{workflow_file}") for name in names), (
            f"{archive.name} is missing executable research workflow {workflow_file}"
        )
    assert not any(name.endswith("/docs/RELEASE_SCOPE.md") for name in names)


def main() -> int:
    directory = Path(sys.argv[1]) if len(sys.argv) == 2 else Path("dist")
    wheels = sorted(directory.glob("*.whl"))
    sdists = sorted(directory.glob("*.tar.gz"))
    assert len(wheels) == 1, f"expected one wheel in {directory}, found {len(wheels)}"
    assert len(sdists) == 1, f"expected one sdist in {directory}, found {len(sdists)}"
    check_wheel(wheels[0])
    check_sdist(sdists[0])
    print(f"distribution contents: PASS ({wheels[0].name}, {sdists[0].name})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())