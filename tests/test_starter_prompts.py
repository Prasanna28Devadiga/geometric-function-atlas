"""Keep the copy-and-paste prompts in step with the package they describe."""

from __future__ import annotations

import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "docs" / "starter-prompts.md"

# Text the page tells the reader to expect from each command.
EXPECTED_OUTPUT = {
    "gfa fekete-szego exponential --mu 0 --json": (
        '"value_exact": "3/4"',
        "proven_exact_under_declared_assumptions",
        "Mendiratta, Nagpal & Ravichandran (2015)",
        "W. C. Ma and D. Minda",
    ),
    "gfa verify --coefficients=1 --property starlike --max-cost rigorous": (
        "CERTIFIED CRITERION VIOLATION",
    ),
    "gfa verify-counterexample --coefficients 1 --at=-3/4": (
        "CERTIFIED COUNTEREXAMPLE",
        "Certified value: [-2, -2]",
    ),
    "gfa verify --coefficients=1/4 --property starlike --max-cost screen": (
        "PASSES SCREEN (numerical)",
    ),
    "gfa verify --coefficients=1/4 --property starlike --max-cost symbolic": (
        "PROVEN (exact proof)",
    ),
    "gfa radius list --source sine --target sigmoid": ("asin((E-1)/(E+1)) [paper_proved_exact]",),
    "gfa radius verify sine sigmoid": ("PROVEN: sine->sigmoid",),
    "gfa radius sine sigmoid --json": ('"value_decimal": "0.48038', '"status": "skipped"'),
}


def _prompts(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    return re.findall(r"^```text\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)


def test_every_command_in_the_prompts_prints_what_the_page_says() -> None:
    commands = {
        line.strip()
        for prompt in _prompts(PAGE)
        for line in prompt.splitlines()
        if line.strip().startswith("gfa ")
    }
    assert commands == set(EXPECTED_OUTPUT)

    for command, expected in EXPECTED_OUTPUT.items():
        completed = subprocess.run(
            [sys.executable, "-m", "geometric_function_atlas", *shlex.split(command)[1:]],
            check=False,
            capture_output=True,
            text=True,
        )
        assert completed.returncode == 0, (command, completed.stderr)
        assert completed.stderr == "", command
        for fragment in expected:
            assert fragment in completed.stdout, command


def test_each_prompt_works_without_the_surrounding_page() -> None:
    prompts = _prompts(PAGE)
    assert len(prompts) >= 3
    for prompt in prompts:
        assert len(prompt.split()) <= 85
        assert "?" in prompt
        assert any(line.startswith("gfa ") for line in prompt.splitlines())
        for word in ("only", "output", "paste", "proof", "numerical"):
            assert word in prompt.lower(), prompt


def test_radius_prompt_separates_replay_labels_from_proof_steps() -> None:
    prompt = next(p for p in _prompts(PAGE) if "gfa radius verify" in p)
    assert "reported labels" in prompt
    assert "what the output establishes" in " ".join(prompt.split())
    assert "0.7.0" in prompt and "verify-radius-certificate" in prompt
    guide = " ".join(PAGE.read_text(encoding="utf-8").split(prompt)[1].split())
    assert "PROVEN: sine->sigmoid" in guide
    assert "assumes the composition and the angular estimate" in guide
    assert "not every proof step is mechanically verified" in guide.lower()


def test_readme_reuses_the_first_research_question() -> None:
    assert _prompts(ROOT / "README.md") == [_prompts(PAGE)[0]]
