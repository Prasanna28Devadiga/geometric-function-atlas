"""CLI contract for the exact sharp-bound commands."""

from __future__ import annotations

import json
import subprocess
import sys

import pytest

from geometric_function_atlas import validate_sharp_bound_payload
from geometric_function_atlas.cli import main


def test_installed_module_emits_a_replayable_json_record() -> None:
    completed = subprocess.run(
        [
            sys.executable, "-m", "geometric_function_atlas", "sharp-bound", "starlike",
            "--functional", "log_hankel2_1", "--family", "convex", "--claimed", "1/34", "--json",
        ],
        check=False, capture_output=True, text=True,
    )
    assert completed.returncode == 0, completed.stderr
    payload = json.loads(completed.stdout)
    assert payload["value"]["exact"] == "1/33"
    assert payload["claim"] == {"claimed": "1/34", "verdict": "below_computed_maximum"}
    assert payload["certified"] is False
    validate_sharp_bound_payload(payload)


def test_human_output_names_value_witness_and_evidence(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["sharp-bound", "starlike", "--functional", "log_hankel2_1", "--family", "convex"]) == 0
    out = capsys.readouterr().out
    assert "computed_maximum: 1/33" in out
    assert "c1=sqrt(22)/11" in out
    assert "exact_candidate_maximality_not_certified, certified: false" in out
    assert "phi is analytic in the whole open unit disk (not checked)" in out


def test_custom_terms_phi_coefficients_and_linear_family(capsys: pytest.CaptureFixture[str]) -> None:
    arguments = ["sharp-bound", "--phi-coefficients", "2,2,2", "--term", "a2*a4=1", "--term", "a3^2=-1"]
    assert main([*arguments, "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["value"]["exact"] == "1"
    assert payload["provenance"] == "caller_supplied"
    assert main([*arguments, "--family", "linear", "--alpha", "1", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["value"]["exact"] == "4/9"


def test_functional_listing(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["sharp-functionals", "--json"]) == 0
    names = {row["name"] for row in json.loads(capsys.readouterr().out)}
    assert {"hankel2_2", "inv_log_hankel2_1", "log_gamma3"} <= names


@pytest.mark.parametrize(
    ("arguments", "code", "state"),
    [
        (["parabolic", "--functional", "hankel2_2"], 3, "unsupported"),
        (["sine", "--functional", "hankel3_1"], 3, "unsupported"),
        (["--functional", "a4"], 2, "invalid_input"),
        (["sine", "--phi-coefficients", "1,0,0", "--functional", "a4"], 2, "invalid_input"),
        (["--phi-coefficients", "1,0", "--functional", "a4"], 2, "invalid_input"),
        (["sine", "--term", "a4"], 2, "invalid_input"),
        (["sine", "--term", "a4=1", "--term", "a3=1"], 2, "invalid_input"),
        (["sine", "--functional", "a4", "--claimed", "0.5"], 2, "invalid_input"),
        (["sine", "--functional", "a4", "--claimed", "9**(64)"], 2, "invalid_input"),
        (["--phi-coefficients", "9**(64),0,0", "--functional", "a4"], 2, "invalid_input"),
        (["sine", "--functional", "a4", "--family", "linear", "--alpha", "3"], 2, "invalid_input"),
        (["sine"], 2, "invalid_input"),
    ],
)
def test_failures_are_structured(arguments, code, state, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["sharp-bound", *arguments, "--json"]) == code
    assert json.loads(capsys.readouterr().out)["failure_state"] == state
