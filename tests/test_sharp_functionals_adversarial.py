"""Adversarial tests: wrong optima, forged records, hostile constants, status.

The optimiser is deliberately broken here, by removing its admissibility guards,
to show that the separate exact replay rejects what it then produces.
"""

from __future__ import annotations

import dataclasses
import json
import re
import signal
from collections.abc import Iterator
from fractions import Fraction

import pytest
import sympy as sp

import geometric_function_atlas.sharp_functionals as engine
from geometric_function_atlas import (
    CorruptArtifactError,
    Generator,
    InvalidInputError,
    ResourceLimitError,
    UnresolvedError,
    UnsupportedError,
    sharp_coefficient_bound,
    validate_sharp_bound_payload,
    z,
)
from geometric_function_atlas.algebraic import RealAlgebraic, from_expression
from geometric_function_atlas.cli import main

R = sp.Rational
SIX_RADICALS = "sqrt(2)+sqrt(3)+sqrt(5)+sqrt(7)+sqrt(11)+sqrt(13)"


@pytest.fixture(autouse=True)
def deadline() -> Iterator[None]:
    """Turn a hang into a failure where the platform supports it."""

    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def expired(*_: object) -> None:
        raise AssertionError("the operation exceeded its time bound")

    previous = signal.signal(signal.SIGALRM, expired)
    signal.alarm(30)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


def _number(value: object) -> RealAlgebraic:
    return from_expression(sp.sympify(value), label="test value")


def _checks(result: engine.SharpBoundResult) -> dict[str, str]:
    return {check.name: check.status.value for check in result.verification_report.checks}


def _phi(*coefficients: object) -> Generator:
    return Generator(
        key="polynomial_phi",
        name="polynomial",
        expression=1 + sum(sp.sympify(c) * z**n for n, c in enumerate(coefficients, 1)),
        citation="test",
    )


# --- a broken optimiser must not publish a result ------------------------------


# In each case dropping either condition promotes a point with |zeta| > 1.
UNGUARDED = [
    {"a4": 4, "a2*a3": -60, "a2**3": 28},
    {"a4": 4, "a2*a3": 66, "a2**3": R(64, 3)},
    {"a4": 4, "a2*a3": 48, "a2**3": 44},
    {"a2*a4": 8, "a2**2*a3": -144, "a3**2": R(-45, 2), "a2**4": 64},
]


@pytest.mark.parametrize("functional", UNGUARDED, ids=["w3-a", "w3-b", "w3-c", "w4"])
@pytest.mark.parametrize(
    ("guard", "weakened"),
    [
        ("_interior_admissible", lambda field, q, slack, point: field.sign(q, point) != 0),
        ("_unimodular_admissible", lambda field, product, room, point: field.sign(product, point) < 0),
    ],
)
def test_optimiser_without_an_admissibility_guard_is_rejected(
    functional: dict[str, object], guard: str, weakened: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    honest = sharp_coefficient_bound(_phi(1), functional, family="bounded_turning")
    assert honest.verification_report.success
    monkeypatch.setattr(engine, guard, weakened)
    with pytest.raises(UnresolvedError, match="witness_domain_exact"):
        sharp_coefficient_bound(_phi(1), functional, family="bounded_turning")


# --- the replay reads the record itself, not stored flags ----------------------


@pytest.fixture(scope="module")
def convex_result() -> engine.SharpBoundResult:
    return sharp_coefficient_bound("starlike", "log_hankel2_1", family="convex", claimed="1/33")


def test_honest_record_passes_every_required_check(convex_result) -> None:
    assert _checks(convex_result) == {
        "witness_domain_exact": "pass",
        "witness_value_exact": "pass",
        "witness_value_numeric": "pass",
        "sampled_upper_consistency": "pass",
        "claim_comparison_exact": "pass",
        "global_maximality": "skip",
    }


@pytest.mark.parametrize(
    ("changes", "failed"),
    [
        ({"c1": R(3, 2)}, "witness_domain_exact"),
        ({"c1": R(-1, 2)}, "witness_domain_exact"),
        ({"c1": sp.sqrt(2)}, "witness_domain_exact"),
        ({"zeta": R(3, 2)}, "witness_domain_exact"),
        ({"zeta": -sp.sqrt(2)}, "witness_domain_exact"),
        ({"zeta": 1 + R(1, 10**50)}, "witness_domain_exact"),
        ({"eta": 2}, "witness_domain_exact"),
        ({"eta": True}, "witness_domain_exact"),
        # These compare equal to the cached witness's integer zero.
        ({"eta": False}, "witness_domain_exact"),
        ({"eta": 0.0}, "witness_domain_exact"),
        ({"c1": R(1, 2)}, "witness_value_exact"),
        ({"zeta": R(1, 2)}, "witness_value_exact"),
        ({"zeta": sp.sqrt(2) / 2}, "witness_value_exact"),
        ({"maximum": R(1, 32)}, "witness_value_exact"),
        # Agrees to 80 digits, so only the exact comparison can reject it.
        ({"maximum": R(1, 33) + R(1, 10**80)}, "witness_value_exact"),
        ({"maximum": sp.sqrt(2) / 40}, "witness_value_exact"),
    ],
)
def test_forged_numbers_fail_the_exact_replay(convex_result, changes, failed) -> None:
    names = {"c1": "location", "zeta": "direction"}
    witness = {
        names.get(key, key): value if key == "eta" else _number(value)
        for key, value in changes.items()
        if key != "maximum"
    }
    forged = dataclasses.replace(
        convex_result,
        extremal=dataclasses.replace(convex_result.extremal, **witness),
        maximum=_number(changes["maximum"]) if "maximum" in changes else convex_result.maximum,
    )
    assert _checks(forged)[failed] == "fail"
    assert forged.evidence_status == "unresolved"
    assert forged.certified is False
    assert forged.to_dict()["failure_state"] == "unresolved"


@pytest.mark.parametrize(
    "number",
    [
        RealAlgebraic((1, 0, -2), Fraction(-2), Fraction(2)),  # two roots
        RealAlgebraic((1, 0, -2), Fraction(0), Fraction(1)),  # no root
        RealAlgebraic((2, -1), Fraction(0), Fraction(1)),  # not collapsed
        RealAlgebraic((2, -1), Fraction(1, 3), Fraction(1, 3)),  # wrong root
        RealAlgebraic((7,), Fraction(0), Fraction(1)),  # constant
    ],
)
def test_numbers_that_isolate_nothing_are_rejected(convex_result, number) -> None:
    forged = dataclasses.replace(
        convex_result, extremal=dataclasses.replace(convex_result.extremal, location=number)
    )
    assert _checks(forged)["witness_domain_exact"] == "fail"
    assert _checks(forged)["witness_value_exact"] == "fail"


@pytest.mark.parametrize(
    ("stratum", "terms"),
    [
        ("interior_minus", {"a2*a4": 8, "a2**2*a3": 6}),  # c1 c3 + c1^2 c2 / 2
        ("boundary_complex", {"a2*a4": 8, "a2**2*a3": 36, "a2**4": R(32, 3)}),
    ],
)
def test_irrational_direction_is_compared_exactly(stratum: str, terms: dict[str, object]) -> None:
    result = sharp_coefficient_bound(_phi(1), terms, family="bounded_turning")
    direction = result.extremal.direction
    assert result.extremal.stratum == stratum and direction.degree > 1
    assert result.verification_report.success
    # Far below the resolution of the numerical replay.
    shifted = _number(direction.expression() + R(1, 10**70))
    forged = dataclasses.replace(
        result, extremal=dataclasses.replace(result.extremal, direction=shifted)
    )
    checks = _checks(forged)
    assert checks["witness_domain_exact"] == "pass" and checks["witness_value_numeric"] == "pass"
    assert checks["witness_value_exact"] == "fail"
    assert forged.evidence_status == "unresolved"


def test_forged_claim_verdict_fails(convex_result) -> None:
    forged = dataclasses.replace(
        convex_result,
        claim=dataclasses.replace(convex_result.claim, verdict="below_computed_maximum"),
    )
    assert _checks(forged)["claim_comparison_exact"] == "fail"
    assert forged.evidence_status == "unresolved"


def _reduce(element: dict[int, Fraction], modulus: list[Fraction]) -> dict[int, Fraction]:
    """Remainder modulo a monic polynomial given by its lower coefficients."""

    degree, out = len(modulus), dict(element)
    for power in sorted((p for p in out if p >= degree), reverse=True):
        for top in range(power, degree - 1, -1):
            lead = out.pop(top, Fraction(0))
            for i, value in enumerate(modulus):
                out[top - degree + i] = out.get(top - degree + i, Fraction(0)) - lead * value
    return {p: v for p, v in out.items() if v}


def test_extremal_value_in_a_hand_written_quotient_ring() -> None:
    # Convex, phi = (1+z)/(1-z): c1^2 = 2/11, zeta and |Phi| recomputed with
    # Fractions modulo x^2 - 2/11 only. No package algebra is involved.
    result = sharp_coefficient_bound("starlike", "log_hankel2_1", family="convex")
    witness = result.extremal
    assert witness.c1 == sp.sqrt(22) / 11 and witness.zeta.is_Rational
    modulus = [Fraction(-2, 11), Fraction(0)]

    def mul(a, b):
        out: dict[int, Fraction] = {}
        for i, u in a.items():
            for j, v in b.items():
                out[i + j] = out.get(i + j, Fraction(0)) + u * v
        return _reduce(out, modulus)

    def add(*rows):
        out: dict[int, Fraction] = {}
        for scale, row in rows:
            for i, v in row.items():
                out[i] = out.get(i, Fraction(0)) + Fraction(scale) * v
        return {i: v for i, v in out.items() if v}

    one, c = {0: Fraction(1)}, {1: Fraction(1)}
    zeta = {0: Fraction(int(witness.zeta.p), int(witness.zeta.q))}
    outer = add((1, one), (-1, mul(c, c)))
    c2 = mul(outer, zeta)
    slack = add((witness.eta, one), (-witness.eta, mul(zeta, zeta)))
    c3 = mul(outer, add((1, slack), (-1, mul(c, mul(zeta, zeta)))))
    p1 = add((2, c))
    p2 = add((2, c2), (2, mul(c, c)))
    p3 = add((2, c3), (4, mul(c, c2)), (2, mul(c, mul(c, c))))
    s2, s3 = p1, add((Fraction(1, 2), p2), (Fraction(1, 2), mul(p1, p1)))
    s4 = add((Fraction(1, 3), p3), (Fraction(1, 3), mul(p2, s2)), (Fraction(1, 3), mul(p1, s3)))
    a2, a3, a4 = add((Fraction(1, 2), s2)), add((Fraction(1, 3), s3)), add((Fraction(1, 4), s4))
    a2_squared = mul(a2, a2)
    value = add(
        (Fraction(1, 4), mul(a2, a4)),
        (Fraction(-1, 4), mul(a3, a3)),
        (Fraction(1, 48), mul(a2_squared, a2_squared)),
    )
    assert value in ({0: Fraction(1, 33)}, {0: Fraction(-1, 33)})


# --- hostile constants -----------------------------------------------------------


@pytest.mark.parametrize(
    "claimed",
    [
        SIX_RADICALS,
        "sqrt(2)+sqrt(3)+sqrt(5)+sqrt(7)",
        "(1+sqrt(2)+sqrt(3))/(1+sqrt(5)+sqrt(7))",
        "(((9**64)**64)**64)**64",
        "1*(1+sqrt(2)+sqrt(3)+sqrt(5)+sqrt(7))**64",
        "(1+sqrt(2))**64",
        "+".join(["1"] * 400),
        "sqrt(" * 6 + "2" + ")" * 6,
    ],
)
def test_expensive_claims_are_refused_before_algebra(
    claimed: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unreachable(*_: object, **__: object) -> None:
        raise AssertionError("minimal_polynomial must not run on a refused claim")

    monkeypatch.setattr(sp, "minimal_polynomial", unreachable)
    with pytest.raises(ResourceLimitError):
        sharp_coefficient_bound("sine", "a4", claimed=claimed)


@pytest.mark.parametrize("text", ["(1+pi)**5", "(1+E)**5", "pi+E+pi+E+pi"])
def test_symbolic_constants_are_bounded_before_expansion(
    text: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unreachable(_: str) -> None:
        pytest.fail("an oversized constant reached the eager parser")

    monkeypatch.setattr("geometric_function_atlas.algebraic.parse_exact_expression", unreachable)
    with pytest.raises(ResourceLimitError):
        sharp_coefficient_bound("sine", "a4", claimed=text)


def test_replay_limits_symbolic_powers() -> None:
    payload = sharp_coefficient_bound("sine", "a4", claimed="1").to_dict()
    payload["claim"]["claimed"] = "(1+pi+E)**5"
    with pytest.raises(CorruptArtifactError) as error:
        validate_sharp_bound_payload(payload)
    assert isinstance(error.value.__cause__, ResourceLimitError)


def test_expensive_claims_given_as_sympy_objects_are_refused() -> None:
    with pytest.raises(ResourceLimitError):
        sharp_coefficient_bound("sine", "a4", claimed=sum(sp.sqrt(p) for p in (2, 3, 5, 7, 11, 13)))
    with pytest.raises(ResourceLimitError):
        sharp_coefficient_bound("sine", "a4", claimed=sp.Integer(10) ** 4000)
    with pytest.raises(ResourceLimitError):
        sharp_coefficient_bound("sine", "a4", claimed=10**5000)


@pytest.mark.parametrize(
    "claimed",
    [
        sp.nan, sp.oo, -sp.oo, sp.zoo, float("nan"), float("inf"), "nan", "oo", "inf", "zoo",
        sp.Add(1, sp.oo, evaluate=False), sp.Float("0.5"), sp.Symbol("q"), sp.I, "sqrt(0-1)", True,
        "", "1/0", "1/(sqrt(3+2*sqrt(2))-1-sqrt(2))", "sqrt(2", "2)", "2**", [1], b"1",
    ],
    ids=repr,
)
def test_values_that_are_not_finite_real_constants_are_invalid_input(claimed: object) -> None:
    with pytest.raises(InvalidInputError):
        sharp_coefficient_bound("sine", "a4", claimed=claimed)


@pytest.mark.parametrize("value", [sp.nan, sp.oo, sp.zoo, float("nan"), float("inf"), "nan", "oo"])
def test_non_finite_weights_and_alpha_are_invalid_input(value: object) -> None:
    with pytest.raises(InvalidInputError):
        sharp_coefficient_bound("sine", {"a4": value})
    with pytest.raises(InvalidInputError):
        sharp_coefficient_bound("sine", "a4", family="linear", alpha=value)


def test_many_radical_generator_coefficients_are_refused_quickly() -> None:
    with pytest.raises(ResourceLimitError):
        sharp_coefficient_bound(_phi(1 + sum(sp.sqrt(p) for p in (2, 3, 5, 7, 11, 13))), "a4")
    with pytest.raises(ResourceLimitError):
        sharp_coefficient_bound(_phi(sp.sqrt(2) + sp.sqrt(3), sp.sqrt(5) + sp.sqrt(7)), "a4")


@pytest.mark.parametrize(
    ("claimed", "verdict"),
    [
        ("sqrt(22)/11 - sqrt(22)/11 + 1/33", "equals_computed_maximum"),
        ("sqrt(3+2*sqrt(2)) - 1 - sqrt(2)", "below_computed_maximum"),  # equals zero
        ("sqrt(2)*sqrt(3)*sqrt(5)", "above_computed_maximum"),
        (f"sqrt({'9' * 60}7)+sqrt({'9' * 60}1)", "above_computed_maximum"),
        (f"1/33 - 1/1{'0' * 100}", "below_computed_maximum"),
        (sp.sqrt(2) / 40, "above_computed_maximum"),
        (0, "below_computed_maximum"),
        # SymPy prints this one with a fractional power, which is not a valid claim.
        ("sqrt(1+sqrt(2))**3", "above_computed_maximum"),
    ],
)
def test_admitted_claims_compare_exactly_and_replay(claimed: object, verdict: str) -> None:
    result = sharp_coefficient_bound("starlike", "log_hankel2_1", family="convex", claimed=claimed)
    assert result.claim.verdict == verdict
    validate_sharp_bound_payload(json.loads(json.dumps(result.to_dict())))


@pytest.mark.parametrize("text", ["sqrt(10**70+sqrt(3))", "sqrt((10**60+1)**2+sqrt(2)) - 10**60"])
def test_large_constants_get_a_valid_isolating_interval(text: str) -> None:
    expression = sp.sympify(text)
    number = from_expression(expression, label="constant")
    polynomial = sp.Poly(number.polynomial, sp.Symbol("x"))
    assert polynomial.count_roots(number.low, number.high) == 1
    tight = number.refined(400)
    value = expression.evalf(160)
    assert abs(sp.Rational(tight.low) - sp.Rational(value)) < R(1, 10**80)


@pytest.mark.parametrize(
    ("arguments", "code", "state"),
    [
        (["sine", "--functional", "a4", "--claimed", "(1+pi)**5"], 5, "resource_limit"),
        (["--phi-coefficients", "(1+E)**5,1,1", "--functional", "a4"], 5, "resource_limit"),
        (["sine", "--functional", "a4", "--claimed", SIX_RADICALS], 5, "resource_limit"),
        (["sine", "--functional", "a4", "--claimed", "(((9**64)**64)**64)**64"], 5, "resource_limit"),
        (["--phi-coefficients", f"{SIX_RADICALS},1,1", "--functional", "a4"], 5, "resource_limit"),
        (["--phi-coefficients", "(((9**64)**64)**64)**64,1,1", "--functional", "a4"], 5, "resource_limit"),
        (["--phi-coefficients", "1/(sqrt(3+2*sqrt(2))-1-sqrt(2)),1,1", "--functional", "a4"], 2, "invalid_input"),
        (["--phi-coefficients", "nan,1,1", "--functional", "a4"], 2, "invalid_input"),
        (["sine", "--functional", "a4", "--claimed", "nan"], 2, "invalid_input"),
        (["sine", "--functional", "a4", "--claimed", "inf"], 2, "invalid_input"),
        (["sine", "--functional", "a4", "--claimed", "pi/10"], 3, "unsupported"),
    ],
)
def test_cli_reports_hostile_constants_with_stable_codes(
    arguments: list[str], code: int, state: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["sharp-bound", *arguments, "--json"]) == code
    assert json.loads(capsys.readouterr().out)["failure_state"] == state


# --- truthful status -------------------------------------------------------------


@pytest.mark.parametrize("key", ["starlike", "exponential", "rational_kr"])
def test_no_result_is_certified_while_a_step_is_assumed_or_unmechanized(key: str) -> None:
    result = sharp_coefficient_bound(key, "hankel2_2")
    payload = result.to_dict()
    assert result.verification_report.success
    assert result.certified is False and payload["certified"] is False
    assert payload["evidence_status"] == "exact_candidate_maximality_not_certified"
    statuses = {row["status"] for row in payload["proof_basis"]}
    assert statuses == {"assumed", "cited", "written_argument", "checked_exactly"}


def test_certified_follows_from_the_proof_basis(monkeypatch: pytest.MonkeyPatch) -> None:
    result = sharp_coefficient_bound("sine", "a3")
    for status in ("assumed", "cited", "written_argument"):
        monkeypatch.setattr(engine, "_PROOF_BASIS", (("a", "checked_exactly"), ("b", status)))
        assert result.certified is False


def test_no_check_treats_a_candidate_count_as_evidence(convex_result) -> None:
    text = json.dumps(convex_result.to_dict())
    assert re.search(r"\b(candidates|proves|proven|proof that)\b", text, re.IGNORECASE) is None
    maximality = {c.name: c for c in convex_result.verification_report.checks}["global_maximality"]
    assert maximality.required is False
    assert "not machine-checked" in maximality.scope


def test_analyticity_of_phi_is_recorded_as_an_unchecked_assumption() -> None:
    # 1/(1-2z) has a pole at z = 1/2. The coefficient problem is still defined,
    # so the engine answers it, but it must say that analyticity was not checked.
    pole = Generator(key="pole", name="pole", expression=1 / (1 - 2 * z), citation="test")
    payload = sharp_coefficient_bound(pole, "a3").to_dict()
    assert payload["certified"] is False
    assumption = payload["assumptions"][0]
    assert "analytic in the whole open unit disk" in assumption and "not checked" in assumption
    assert payload["proof_basis"][0]["status"] == "assumed"


def test_transcendental_claims_remain_unsupported() -> None:
    with pytest.raises(UnsupportedError):
        sharp_coefficient_bound("sine", "a4", claimed="pi/10")
