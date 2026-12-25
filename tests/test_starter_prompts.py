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
    "gfa --version": "geometric-function-atlas ",
    "gfa walkthrough": "first-run walkthrough",
    "gfa generators": "exponential: exp(z)",
    "gfa fekete-szego exponential --mu 0": "value_exact: 3/4",
    "gfa fekete-szego exponential --mu=0 --json": "Mendiratta, Nagpal & Ravichandran (2015)",
    "gfa fekete-szego exponential --mu=1/2": "value_exact: 1/2",
    "gfa verify --coefficients=1 --property starlike --max-cost rigorous": (
        "CERTIFIED CRITERION VIOLATION"
    ),
    "gfa verify --coefficients=1/4 --property univalent --max-cost symbolic": "PROVEN",
    "gfa radii --source sine --target sigmoid": "asin((E-1)/(E+1)) [paper_proved_exact]",
    "gfa verify-radius-certificate sine sigmoid": "PROVEN: sine->sigmoid",
    "gfa radius sine sigmoid --json": '"value_decimal": "0.48038',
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
        assert expected in completed.stdout, command


def test_readme_carries_the_same_coding_agent_prompt_as_the_page() -> None:
    assert _prompts(PAGE)[0] in _prompts(ROOT / "README.md")
