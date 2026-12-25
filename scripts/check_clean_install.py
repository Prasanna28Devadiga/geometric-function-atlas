"""Exercise a built wheel from a neutral directory and fresh virtualenv."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_SMOKE = r"""
import json
import geometric_function_atlas as gfa

assert gfa.__version__
import sympy as sp
jet = gfa.convex_member_coefficients([sp.Integer(2)]*3, [1], order=3)
assert jet == (1,1,1)
assert gfa.inverse_logarithmic_coefficients(jet) == (
    -sp.Rational(1,2), sp.Rational(1,4), -sp.Rational(1,6),
)
assert gfa.logarithmic_coefficients([2,3,4]) == (1,sp.Rational(1,2),sp.Rational(1,3))
assert gfa.linear_subordination_coefficients([1,0,-sp.Rational(1,3)],[1],alpha=1,order=3) == (sp.Rational(1,2),0,-sp.Rational(1,12))
assert gfa.hadamard_coefficients([2,3,4], [2,3,4]) == (4,9,16)
try:
    gfa.hadamard_coefficients([1], [1,2])
except ValueError:
    pass
else:
    raise AssertionError("unknown Hadamard tail unexpectedly padded")
assert gfa.inverse_coefficients([2,3,4,5]) == (-2,5,-14,42)
assert gfa.schippers_origin([2,3,4]) == (-6,48)
assert gfa.mixed_derivative_coefficients([2,2,2], [1], alpha=1, order=3) == (1,1,1)
assert gfa.product_subordination_coefficients([2,3,4], [1,0,-sp.Rational(1,6)], [1], order=3) == (3,5,sp.Rational(41,6))
assert gfa.euler_differential_coefficients([2,3,4], second=1, first=0) == (6,21,52)
assert gfa.euler_differential_coefficients([6,21,52], second=1, first=0, inverse=True) == (2,3,4)
assert gfa.q_al_oboudi_coefficients([2], q=sp.Rational(1,2), lam=2, degree=1, inverse=True) == (sp.Rational(8,7),)
result = gfa.generator_series("sine", order=3).to_dict()
assert result["schema_version"] == 1
assert result["verification"]["success"] is True
assert gfa.load_result_schema()["additionalProperties"] is False

mutated = dict(result)
mutated["verification"] = dict(result["verification"])
mutated["verification"]["checks"] = list(result["verification"]["checks"])
mutated["verification"]["checks"][0] = dict(mutated["verification"]["checks"][0])
mutated["verification"]["checks"][0]["status"] = "fail"
mutated["verification"]["checks"][0]["failure_reason"] = "mutation"
try:
    gfa.validate_result_payload(mutated)
except ValueError:
    pass
else:
    raise AssertionError("mutated verification unexpectedly validated")

try:
    gfa.get_trusted_implementation("os.system")
except KeyError:
    pass
else:
    raise AssertionError("untrusted implementation unexpectedly resolved")

counterexample = gfa.verify_counterexample(
    [1], point=(-0.75, 0.0), property="starlike"
)
assert counterexample.certified is True
counterexample_payload = counterexample.to_dict()
assert counterexample_payload["schema_version"] == 1
assert counterexample_payload["result_type"] == "counterexample_verification"
assert counterexample_payload["verification"]["success"] is True
gfa.validate_result_payload(counterexample_payload)

# Baked scientific artifacts must ship inside the wheel and resolve
# fail-closed from the installed package.
artifact_snapshot = gfa.snapshot_verify()
assert artifact_snapshot["files_verified"] == 9
assert artifact_snapshot["checks"]["success"] is True

expansion = gfa.expansion("starlike")
assert expansion["class_key"] == "starlike"
assert expansion["phi_coeffs_latex"]
assert expansion["coeffs"][0]["n"] == 2

bound = gfa.coefficient_bound("starlike", "fekete_szego_mu1")
assert bound["sharp"] is True
assert bound["value_exact"] == "1"

gallery = gfa.list_proofs()
assert gallery["count"] == 318
booth = gfa.list_proofs(class_key="booth_0.3")
assert {row["artifact_source"] for row in booth["rows"]} == {
    "website_snapshot", "coefficient_supplement"
}
assert all(row["artifact_version"] for row in booth["rows"])
sharp = gfa.sharp_coefficient_bound("starlike", "log_hankel2_1", family="convex", claimed="1/33")
assert str(sharp.value) == "1/33" and sharp.claim.verdict == "equals_computed_maximum"
assert sharp.verification_report.success and sharp.certified is False
gfa.validate_sharp_bound_payload(sharp.to_dict())
proof = gfa.get_proof("starlike__fekete_szego_mu1")
assert proof["status"] == "PROVED"
replay = gfa.verify_certificate("starlike__fekete_szego_mu1")
assert replay["matched"] is True

# The replay schema and all written-paper lanes must work from the installed
# wheel, without source checkout or optional test dependencies.
from importlib import resources
schema = json.loads(resources.files("geometric_function_atlas").joinpath(
    "schema/radius-replay.schema.json").read_text(encoding="utf-8"))
assert schema["additionalProperties"] is False
sharp_schema = json.loads(resources.files("geometric_function_atlas").joinpath(
    "schema/sharp-bound.schema.json").read_text(encoding="utf-8"))
assert sharp_schema["additionalProperties"] is False
paper_rows = [row for row in gfa.list_radii() if row.status is gfa.RadiusStatus.PAPER_PROVED_EXACT]
assert len(paper_rows) == 19
outcomes = {"proven": 0, "symbolic_replay_only": 0, "not_replayable": 0}
for row in paper_rows:
    result = gfa.replay_radius_certificate(row).to_dict()
    outcomes[result["status"]] += 1
    assert result["direction"] == row.direction
    assert result["global_containment_check"] == (
        "bounded_chain_replayed" if result["certified"] else "not_mechanized"
    )
assert outcomes == {"proven": 8, "symbolic_replay_only": 2, "not_replayable": 9}

plot = gfa.write_domain_plot("sine.svg", generator="sine", order=3)
assert plot.output.name == "sine.svg"
assert "<svg" in open("sine.svg", encoding="utf-8").read()
"""


def _python_in(venv: Path) -> Path:
    relative = Path("Scripts/python.exe") if os.name == "nt" else Path("bin/python")
    return venv / relative


def _install(python: Path, archive: Path, cwd: Path) -> None:
    uv = shutil.which("uv")
    if uv:
        command = [uv, "pip", "install", "--python", str(python), str(archive)]
    else:
        command = [
            str(python),
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            str(archive),
        ]
    subprocess.run(command, cwd=cwd, check=True)


def _check_grouped_cli(script: Path, cwd: Path) -> None:
    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(script), *args], cwd=cwd, check=True, capture_output=True,
            encoding="utf-8", env={**os.environ, "PYTHONPATH": ""},
        )

    replay = run("radius", "verify", "sine", "sigmoid", "--json")
    if replay.stderr or json.loads(replay.stdout)["certified"] is not True:
        raise AssertionError("installed gfa radius verify did not certify sine -> sigmoid")
    legacy = run("verify-radius-certificate", "sine", "sigmoid", "--json")
    if legacy.stdout != replay.stdout or "gfa radius verify" not in legacy.stderr:
        raise AssertionError("legacy radius replay changed JSON or omitted its migration notice")
    classes = run("class", "list", "--json")
    if classes.stderr or not any(row["key"] == "sine" for row in json.loads(classes.stdout)):
        raise AssertionError("installed gfa class list did not return the sine class")
    registry = run("registry", "papers", "--help")
    if registry.stderr or "--snapshot" not in registry.stdout:
        raise AssertionError("installed gfa registry papers is missing snapshot support")
    sharp = run(
        "sharp-bound", "starlike", "--family", "convex", "--functional", "log_hankel2_1", "--json"
    )
    record = json.loads(sharp.stdout)
    if sharp.stderr or record["value"]["exact"] != "1/33" or record["certified"] is not False:
        raise AssertionError("installed gfa sharp-bound changed the value or its evidence status")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    args = parser.parse_args(argv)
    archive = args.wheel.resolve()
    if archive.suffix != ".whl" or not archive.is_file():
        parser.error(f"expected an existing wheel archive: {archive}")

    with tempfile.TemporaryDirectory(prefix="gfa-clean-install-") as temporary:
        root = Path(temporary)
        venv = root / "venv"
        neutral = root / "neutral"
        neutral.mkdir()
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
        python = _python_in(venv)
        _install(python, archive, neutral)
        subprocess.run(
            [str(python), "-c", _SMOKE],
            cwd=neutral,
            check=True,
            env={**os.environ, "PYTHONPATH": ""},
        )
        script = venv / ("Scripts/gfa.exe" if os.name == "nt" else "bin/gfa")
        version = subprocess.run(
            [str(script), "--version"],
            cwd=neutral,
            check=True,
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONPATH": ""},
        )
        if not version.stdout.startswith("geometric-function-atlas "):
            raise AssertionError(f"unexpected installed version: {version.stdout!r}")
        _check_grouped_cli(script, neutral)
        counterexample = subprocess.run(
            [
                str(script),
                "verify-counterexample",
                "--coefficients",
                "1",
                "--point=-0.75,0",
                "--json",
            ],
            cwd=neutral,
            check=True,
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONPATH": ""},
        )
        if not json.loads(counterexample.stdout)["certified"]:
            raise AssertionError("installed gfa command did not certify the witness")
        plot_path = neutral / "sine.svg"
        plot = subprocess.run(
            [
                str(script),
                "plot",
                "sine",
                "--order",
                "3",
                "--output",
                str(plot_path),
            ],
            cwd=neutral,
            check=True,
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONPATH": ""},
        )
        if not plot_path.is_file() or "not a proof of the full image domain" not in plot.stdout:
            raise AssertionError("installed gfa command did not generate the plot")
        try:
            invalid = subprocess.run(
                [
                    str(python),
                    "-m",
                    "geometric_function_atlas",
                    "fekete-szego",
                    "sine",
                    "--mu",
                    "1e1000000000",
                    "--json",
                ],
                cwd=neutral,
                check=False,
                capture_output=True,
                text=True,
                timeout=2,
                env={**os.environ, "PYTHONPATH": ""},
            )
        except subprocess.TimeoutExpired as exc:
            raise AssertionError("unsafe-input smoke exceeded its two-second timeout") from exc
        if invalid.returncode != 2 or invalid.stderr:
            raise AssertionError(
                f"unsafe-input smoke failed: rc={invalid.returncode}, stderr={invalid.stderr!r}"
            )
        error = json.loads(invalid.stdout)
        if error["failure_state"] != "invalid_input":
            raise AssertionError(f"unexpected unsafe-input result: {error!r}")

    print(f"clean install: PASS ({archive.name})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
