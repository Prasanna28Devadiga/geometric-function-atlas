from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest
from test_snapshot import make_snapshot

from geometric_function_atlas import cli

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "docs" / "reference"


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "geometric_function_atlas", *args],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


def test_readme_uses_operation_language_not_public_release_phases() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    assert "## Phase" not in readme
    assert "Later phases" not in readme


def test_reference_states_snapshot_acquisition_and_lab_scope() -> None:
    snapshot = " ".join((REFERENCE / "snapshots.md").read_text(encoding="utf-8").split())
    labs = " ".join((REFERENCE / "labs.md").read_text(encoding="utf-8").split())

    assert "no canonical snapshot URL is bundled" in snapshot
    assert "user-supplied HTTPS database and matching manifest" in snapshot
    assert "five named registry functions" in labs
    assert "benchmark metrics, never security claims" in labs
    assert "does not claim analytic" in labs
    assert "conformal-warp parity" in labs


def _commands(parser: argparse.ArgumentParser, prefix: str = "gfa") -> set[str]:
    """Read the installed parser, including nested commands and every alias."""
    commands = set()
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            for name, child in action.choices.items():
                path = f"{prefix} {name}"
                commands.add(path)
                commands.update(_commands(child, path))
    return commands


def test_command_reference_covers_the_installed_cli() -> None:
    page = REFERENCE / "commands.md"
    assert page.is_file()
    catalogue = page.read_text(encoding="utf-8")
    documented = re.findall(r"^\| `(gfa [^`]+)` \| (.*)$", catalogue, re.MULTILINE)
    rows = dict(documented)
    assert rows and len(rows) == len(documented)
    parser, _ = cli._command_parser([])
    assert set(rows) == _commands(parser)

    # These compatibility names are translated before argparse sees them.
    for old, replacement in cli._RENAMED_COMMANDS.items():
        assert f"`gfa {old}`" in rows["gfa " + " ".join(replacement)]
    for command, row in rows.items():
        if command.startswith("gfa registry "):
            assert f"`{command.replace('gfa registry ', 'gfa ')}`" in row


def test_plot_reference_documents_domain_export_formats() -> None:
    plots = (REFERENCE / "plotting.md").read_text(encoding="utf-8")
    assert "gfa plot sine --order 12 --output sine-domain.svg" in plots
    assert "domain PNG" in plots
    assert "domain TikZ" in plots


def test_public_docs_do_not_expose_internal_phase_nomenclature() -> None:
    public_docs = (
        ROOT / "README.md",
        ROOT / "CHANGELOG.md",
        ROOT / "docs" / "getting-started.md",
        ROOT / "docs" / "ROADMAP.md",
        ROOT / "docs" / "RESULT_CONTRACT.md",
        ROOT / "docs" / "WEB_PARITY.md",
    )

    for path in public_docs:
        text = path.read_text(encoding="utf-8")
        assert re.search(
            r"(?:^\s*#{1,6}\s+Phase\b|\bPhase\s+[123]\b|"
            r"\bLater\s+phases?\b|\brelease\s+phase\b)",
            text,
            re.IGNORECASE | re.MULTILINE,
        ) is None, path


def test_readme_is_short_and_links_to_public_docs_from_pypi() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert len(readme.splitlines()) <= 130
    links = re.findall(r"\]\(([^)]+)\)", readme)
    assert all(link.startswith("https://") for link in links)
    site = "https://prasanna28devadiga.github.io/geometric-function-atlas/"
    assert site + "starter-prompts/" in links
    assert site + "reference/commands/" in links
    assert any(link.endswith("/CITATION.cff") for link in links)
    assert any(link.endswith("/LICENSE") for link in links)


def test_readme_and_getting_started_computation_examples_execute() -> None:
    commands = set()
    for page in (ROOT / "README.md", ROOT / "docs" / "getting-started.md"):
        text = page.read_text(encoding="utf-8")
        blocks = re.findall(r"^```bash\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
        for block in blocks:
            commands.update(line for line in block.splitlines() if line.startswith("gfa "))
    expected = {
        "gfa --version": "geometric-function-atlas ",
        "gfa walkthrough": "first-run walkthrough",
        "gfa fekete-szego exponential --mu 0": "value_exact: 3/4",
        "gfa fekete-szego exponential --mu 1/2": "value_exact: 1/2",
        "gfa verify-counterexample --coefficients 1 --at=-3/4": "Certified value: [-2, -2]",
        "gfa radius list --source sine --target sigmoid": "asin((E-1)/(E+1)) [paper_proved_exact]",
        "gfa radius verify sine sigmoid": "PROVEN: sine->sigmoid",
        "gfa radii --source sine --target sigmoid": "asin((E-1)/(E+1)) [paper_proved_exact]",
        "gfa verify-radius-certificate sine sigmoid": "PROVEN: sine->sigmoid",
    }
    assert commands == set(expected)
    for command, fragment in expected.items():
        completed = _run(*shlex.split(command)[1:])
        assert completed.returncode == 0, (command, completed.stderr)
        assert fragment in completed.stdout, command


@pytest.mark.parametrize(
    "topic",
    [
        "commands",
        "generators-and-coefficients",
        "coefficient-transforms",
        "classes",
        "verification",
        "counterexamples",
        "plotting",
        "citations-and-artifacts",
        "radii",
        "snapshots",
        "labs",
    ],
)
def test_reference_examples_execute(
    topic: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    if topic == "labs":
        pytest.importorskip("numpy")
    if topic == "snapshots":
        make_snapshot(tmp_path)
    monkeypatch.chdir(tmp_path)
    page = (REFERENCE / f"{topic}.md").read_text(encoding="utf-8")
    examples = re.findall(r"^```(bash|python)\n(.*?)^```$", page, re.MULTILINE | re.DOTALL)
    assert examples
    for language, code in examples:
        if language == "python":
            # Each snippet must work on its own, without earlier imports or variables.
            result = subprocess.run(
                [sys.executable, "-c", code], check=False, text=True, capture_output=True
            )
            assert result.returncode == 0, (code, result.stderr)
        else:
            # Only dispatch gfa commands. Never run a shell or an installer.
            for line in code.splitlines():
                args = shlex.split(line, comments=True)
                if not args or args[:4] == ["python", "-m", "pip", "install"]:
                    continue
                assert args[0] == "gfa", line
                assert cli.main(args[1:]) == 0, line
                assert capsys.readouterr().err == "", line


def test_reference_plot_is_regenerated_not_hand_drawn(tmp_path: Path) -> None:
    generated = tmp_path / "sine-domain.svg"
    completed = _run(
        "plot",
        "sine",
        "--order",
        "12",
        "--output",
        str(generated),
    )

    assert completed.returncode == 0, completed.stderr
    assert generated.read_bytes() == (ROOT / "docs/assets/sine-domain.svg").read_bytes()


def test_reference_custom_plot_asset_is_regenerated(tmp_path: Path) -> None:
    generated = tmp_path / "polynomial.svg"
    completed = _run(
        "plot",
        "--coefficients",
        "1,-0.25",
        "--output",
        str(generated),
    )

    assert completed.returncode == 0, completed.stderr
    assert generated.read_bytes() == (ROOT / "docs/assets/polynomial.svg").read_bytes()


def test_reference_plot_controls_execute(tmp_path: Path) -> None:
    generated = tmp_path / "controlled.svg"
    completed = _run(
        "plot",
        "sine",
        "--order",
        "16",
        "--radius",
        "0.95",
        "--rings",
        "6",
        "--spokes",
        "16",
        "--output",
        str(generated),
    )

    assert completed.returncode == 0, completed.stderr
    assert generated.is_file()
    assert "Taylor order 16" in completed.stdout


def test_generated_plot_assets_are_included_in_source_distribution() -> None:
    manifest = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")

    assert "recursive-include docs/assets *.css *.js *.svg" in manifest
