"""Independent anchors for exact maxima of a2..a4 coefficient functionals.

Nothing here reuses the production strata algebra. The oracles are

* the Prokhorov-Szynal closed form for ``|c3 + mu c1 c2 + nu c1^3|``;
* the Choi-Kim-Sugawa closed form for ``max |A+Bz+Cz^2| + 1-|z|^2``;
* the package's older Fekete-Szego theorem and rational Schur member solvers;
* classical published constants; and
* direct complex evaluation of members built from Schur parameters.

Grids and random points are sampled checks. They can refute, never prove.
"""

from __future__ import annotations

import json
import math
import random
from importlib import resources

import pytest
import sympy as sp

import geometric_function_atlas as gfa
from geometric_function_atlas import (
    Generator,
    InvalidInputError,
    ResourceLimitError,
    UnsupportedError,
    convex_member_coefficients,
    fekete_szego,
    inverse_coefficients,
    inverse_logarithmic_coefficients,
    linear_subordination_coefficients,
    list_sharp_functionals,
    logarithmic_coefficients,
    open_problems,
    sharp_coefficient_bound,
    validate_sharp_bound_payload,
    z,
)
from geometric_function_atlas.schur import member_coefficients

R = sp.Rational
IDENTITY = Generator(key="one_plus_z", name="1+z", expression=1 + z, citation="test")


def _sup_c(terms: dict[str, object]) -> sp.Expr:
    """Maximum of a functional written directly in Schwarz coefficients.

    For f' = 1 + omega one has a2=c1/2, a3=c2/3, a4=c3/4, so any homogeneous
    functional of c1,c2,c3 is available without a separate entry point.
    """

    return sharp_coefficient_bound(IDENTITY, terms, family="bounded_turning").value


# --- presets and member algebra against older, separately tested operations ---


def _evaluate(terms: dict[str, sp.Rational], a2, a3, a4) -> sp.Expr:
    names = {"a2": a2, "a3": a3, "a4": a4}
    total: sp.Expr = sp.Integer(0)
    for monomial, coefficient in terms.items():
        product: sp.Expr = sp.sympify(coefficient)
        for factor in monomial.replace("**", "^").split("*"):
            name, _, power = factor.partition("^")
            product *= names[name] ** int(power or 1)
        total += product
    return sp.expand(total)


def test_presets_equal_existing_inverse_and_logarithmic_transforms() -> None:
    a2, a3, a4 = sp.symbols("a2 a3 a4")
    jet = (a2, a3, a4)
    A2, A3, A4 = inverse_coefficients(jet)
    g1, g2, g3 = logarithmic_coefficients(jet)
    G1, G2, G3 = inverse_logarithmic_coefficients(jet)
    expected = {
        "a3": a3,
        "a4": a4,
        "zalcman_a2a3_a4": a2 * a3 - a4,
        "hankel2_2": a2 * a4 - a3**2,
        "inv_a3": A3,
        "inv_a4": A4,
        "inv_hankel2_2": A2 * A4 - A3**2,
        "log_gamma2": g2,
        "log_gamma3": g3,
        "log_hankel2_1": g1 * g3 - g2**2,
        "inv_log_gamma2": G2,
        "inv_log_gamma3": G3,
        "inv_log_hankel2_1": G1 * G3 - G2**2,
    }
    shipped = {row["name"]: row["terms"] for row in list_sharp_functionals()}
    assert set(shipped) == set(expected)
    for name, expression in expected.items():
        assert sp.expand(_evaluate(shipped[name], a2, a3, a4) - expression) == 0, name


@pytest.mark.parametrize("family", ["starlike", "convex", "bounded_turning", "linear"])
def test_member_algebra_matches_the_existing_rational_schur_solvers(family: str) -> None:
    from geometric_function_atlas.sharp_functionals import _member_polynomials

    B = [R(3, 4), R(-1, 5), R(2, 7)]
    gammas = [R(1, 3), R(-2, 5), R(3, 7)]
    alpha = R(2, 3) if family == "linear" else None
    c1 = gammas[0]
    c2 = (1 - c1**2) * gammas[1]
    c3 = (1 - c1**2) * ((1 - gammas[1] ** 2) * gammas[2] - c1 * gammas[1] ** 2)
    p = (B[0] * c1, B[0] * c2 + B[1] * c1**2, B[0] * c3 + 2 * B[1] * c1 * c2 + B[2] * c1**3)
    observed = tuple(sp.sympify(value) for value in _member_polynomials(family, alpha, p))
    if family == "starlike":
        expected = tuple(member_coefficients(B, gammas, order=3))
    elif family == "convex":
        expected = convex_member_coefficients(B, gammas, order=3)
    else:
        expected = linear_subordination_coefficients(
            B, gammas, alpha=alpha if alpha is not None else 1, order=3
        )
    assert tuple(sp.nsimplify(value) for value in observed) == tuple(expected)


@pytest.mark.parametrize("key", ["exponential", "sine", "lemniscate", "starlike", "cardioid"])
@pytest.mark.parametrize("mu", [R(0), R(1, 2), R(1), R(7, 3)])
def test_weight_two_recovers_the_ma_minda_fekete_szego_theorem(key: str, mu) -> None:
    result = sharp_coefficient_bound(key, {"a3": 1, "a2**2": -mu})
    assert result.value == fekete_szego(key, mu=mu).value


# --- Prokhorov-Szynal (1981) closed form, regions D1..D12 --------------------


def _prokhorov_szynal(mu: sp.Rational, nu: sp.Rational) -> sp.Expr:
    m = abs(mu)
    lower = R(4, 27) * (m + 1) ** 3 - (m + 1)
    plus = 2 * m * (m + 1) / (mu**2 + 2 * m + 4)
    minus = 2 * m * (m - 1) / (mu**2 - 2 * m + 4)
    if (m <= R(1, 2) and abs(nu) <= 1) or (R(1, 2) <= m <= 2 and lower <= nu <= 1):
        return sp.Integer(1)
    if (
        (m <= R(1, 2) and nu <= -1)
        or (m >= R(1, 2) and nu <= -R(2, 3) * (m + 1))
        or (m <= 2 and nu >= 1)
        or (2 <= m <= 4 and nu >= (mu**2 + 8) / 12)
        or (m >= 4 and nu >= R(2, 3) * (m - 1))
    ):
        return abs(nu)
    if (R(1, 2) <= m <= 2 and -R(2, 3) * (m + 1) <= nu <= lower) or (
        m >= 2 and -R(2, 3) * (m + 1) <= nu <= plus
    ):
        return R(2, 3) * (m + 1) * sp.sqrt((m + 1) / (3 * (m + 1 + nu)))
    if (2 <= m <= 4 and plus <= nu <= (mu**2 + 8) / 12) or (m >= 4 and plus <= nu <= minus):
        return (
            nu * (mu**2 - 4) / (mu**2 - 4 * nu) / 3
            * sp.sqrt((mu**2 - 4) / (3 * (nu - 1)))
        )
    assert m >= 4 and minus <= nu <= R(2, 3) * (m - 1)
    return R(2, 3) * (m - 1) * sp.sqrt((m - 1) / (3 * (m - 1 - nu)))


@pytest.mark.parametrize(
    ("mu", "nu"),
    [
        (R(1, 4), R(1, 2)), (R(1), R(1, 2)), (R(1, 4), R(-3)), (R(3), R(-5)),
        (R(1), R(2)), (R(3), R(3, 2)), (R(5), R(3)), (R(1), R(-1)),
        (R(-3), R(1)), (R(3), R(5, 4)), (R(5), R(2)), (R(-6), R(3)),
        (R(6), R(3)), (R(7), R(18, 5)),
    ],
)
def test_weight_three_matches_prokhorov_szynal(mu, nu) -> None:
    observed = _sup_c({"a4": 4, "a2*a3": 6 * mu, "a2**3": 8 * nu})
    expected = _prokhorov_szynal(mu, nu)
    assert sp.N(observed - expected, 40) == pytest.approx(0, abs=1e-30)
    assert sp.minimal_polynomial(observed, sp.Symbol("x")) == sp.minimal_polynomial(
        expected, sp.Symbol("x")
    )


# --- Choi-Kim-Sugawa (2007) disk lemma for weight four ------------------------


def _choi_kim_sugawa(A: float, B: float, C: float) -> float:
    a, b, c = abs(A), abs(B), abs(C)
    if A * C >= 0:
        return a + b + c if b >= 2 * (1 - c) else 1 + a + b * b / (4 * (1 - c))
    pivot = -4 * A * C * (1 / (C * C) - 1)
    if pivot <= b * b and b < 2 * (1 - c):
        return 1 - a + b * b / (4 * (1 - c))
    if b * b < min(4 * (1 + c) ** 2, pivot):
        return 1 + a + b * b / (4 * (1 + c))
    if c * (b + 4 * a) <= a * b:
        return a + b - c
    if a * b <= c * (b - 4 * a):
        return -a + b + c
    return (c + a) * math.sqrt(1 - b * b / (4 * A * C))


def _weight_four_oracle(alpha, beta, gamma, delta, steps: int = 4000) -> float:
    """Grid maximum over c of the closed-form disk maximum (a sampled check)."""

    alpha, beta, gamma, delta = map(float, (alpha, beta, gamma, delta))
    best = max(abs(gamma), abs(delta))
    for index in range(1, steps):
        c = index / steps
        scale = abs(alpha) * c * (1 - c * c)
        best = max(
            best,
            scale
            * _choi_kim_sugawa(
                delta * c**4 / scale,
                beta * c * c * (1 - c * c) / scale,
                (1 - c * c) * (gamma * (1 - c * c) - alpha * c * c) / scale,
            ),
        )
    return best


def test_weight_four_matches_choi_kim_sugawa_on_seeded_rationals() -> None:
    rng = random.Random(20261225)
    used = set()
    for _ in range(24):
        alpha, beta, gamma, delta = (R(rng.randint(-12, 12), rng.randint(1, 6)) for _ in range(4))
        alpha = alpha or R(1)
        # c1 c3, c1^2 c2, c2^2, c1^4 expressed through a2=c1/2, a3=c2/3, a4=c3/4.
        result = sharp_coefficient_bound(
            IDENTITY,
            {"a2*a4": 8 * alpha, "a2**2*a3": 12 * beta, "a3**2": 9 * gamma, "a2**4": 16 * delta},
            family="bounded_turning",
        )
        used.add(result.extremal.stratum)
        exact, sampled = float(result.value), _weight_four_oracle(alpha, beta, gamma, delta)
        assert sampled <= exact * (1 + 1e-12)
        assert exact - sampled <= 1e-5 * max(1.0, exact)
    assert len(used) >= 3  # the seeded corpus exercises several strata


# --- classical constants -------------------------------------------------------


@pytest.mark.parametrize(
    ("family", "functional", "expected"),
    [
        ("starlike", "a4", 4),
        ("starlike", "inv_a4", 14),
        ("starlike", "zalcman_a2a3_a4", 2),
        ("starlike", "hankel2_2", 1),  # Janteng-Halim-Darus 2007
        ("convex", "hankel2_2", R(1, 8)),
        ("bounded_turning", "hankel2_2", R(4, 9)),
        ("starlike", "log_hankel2_1", R(1, 4)),  # Kowalczyk-Lecko 2022
        ("convex", "log_hankel2_1", R(1, 33)),
        ("starlike", "inv_log_hankel2_1", R(13, 12)),  # arXiv:2306.15467 (3.10)
        ("convex", "inv_log_hankel2_1", R(1, 33)),  # arXiv:2306.15467 (3.1)
        ("convex", "a4", 1),
        ("convex", "inv_a4", 1),
    ],
)
def test_classical_half_plane_constants(family: str, functional: str, expected) -> None:
    assert sharp_coefficient_bound("starlike", functional, family=family).value == expected


# --- the atlas's own unresolved enclosures -------------------------------------


@pytest.mark.parametrize("row", open_problems("enclosure")["enclosures"], ids=lambda r: r["name"])
def test_values_equal_the_recorded_enclosure_candidates(row: dict[str, object]) -> None:
    result = sharp_coefficient_bound(
        row["class_key"], row["functional_key"], claimed=row["candidate_exact"]
    )
    assert result.claim is not None and result.claim.verdict == "equals_computed_maximum"
    assert result.certified is False
    assert row["bracket_lo"] - 1e-12 <= float(result.value) <= row["bracket_hi"]


@pytest.mark.parametrize(
    "row",
    [
        row
        for row in open_problems("numerical")["conjectures"]
        if row["functional_key"] == "hankel2_2" and row["class_key"] != "parabolic"
    ],
    ids=lambda r: r["class_key"],
)
def test_values_equal_the_recorded_second_hankel_candidates(row: dict[str, object]) -> None:
    result = sharp_coefficient_bound(
        row["class_key"], "hankel2_2", claimed=row["candidate_exact"]
    )
    assert result.claim is not None and result.claim.verdict == "equals_computed_maximum"


def test_quadratic_irrational_generator_coefficients_are_exact() -> None:
    result = sharp_coefficient_bound("limacon_0.707", "hankel2_2")
    assert result.value == R(1, 2)
    assert sharp_coefficient_bound("rational_kr", "a4").value.is_algebraic


# --- result semantics ----------------------------------------------------------


def _direct_functional(result) -> complex:
    """Evaluate the reported extremal member from its Schur parameters."""

    w = result.extremal
    c, zeta, eta = (complex(v) for v in (w.c1.evalf(30), w.zeta.evalf(30), w.eta))
    c2 = (1 - abs(c) ** 2) * zeta
    c3 = (1 - abs(c) ** 2) * ((1 - abs(zeta) ** 2) * eta - c.conjugate() * zeta**2)
    B = [complex(value) for value in result.phi_coefficients]
    p1, p2 = B[0] * c, B[0] * c2 + B[1] * c**2
    p3 = B[0] * c3 + 2 * B[1] * c * c2 + B[2] * c**3
    a2, a3, a4 = p1, (p2 + p1**2) / 2, (p3 + 1.5 * p1 * p2 + p1**3 / 2) / 3
    if result.family == "convex":
        a2, a3, a4 = a2 / 2, a3 / 3, a4 / 4
    return {
        "zalcman_a2a3_a4": a2 * a3 - a4,
        "log_hankel2_1": (a2 * a4 - a3**2 + a2**4 / 12) / 4,
        "inv_log_gamma3": -5 * a2**3 / 3 + 2 * a2 * a3 - a4 / 2,
    }[result.functional]


@pytest.mark.parametrize(
    ("key", "functional", "family"),
    [
        ("starlike", "log_hankel2_1", "convex"),
        ("exponential", "zalcman_a2a3_a4", "starlike"),
        ("sine", "inv_log_gamma3", "starlike"),
        ("cardioid", "inv_log_gamma3", "convex"),
    ],
)
def test_reported_extremal_member_attains_the_value(key: str, functional: str, family: str) -> None:
    result = sharp_coefficient_bound(key, functional, family=family)
    assert abs(_direct_functional(result)) == pytest.approx(float(result.value), abs=1e-12)


def test_claim_verdicts_order_the_claim_and_the_computed_maximum() -> None:
    def verdict(claim: object) -> str:
        result = sharp_coefficient_bound("starlike", "log_hankel2_1", family="convex", claimed=claim)
        return result.claim.verdict

    assert verdict("1/33") == "equals_computed_maximum"
    assert verdict("1/32") == "above_computed_maximum"
    assert verdict("1/34") == "below_computed_maximum"
    assert verdict("sqrt(2)/40") == "above_computed_maximum"


def test_payload_is_closed_schema_valid_and_labels_sampling_as_not_proof() -> None:
    from jsonschema import Draft202012Validator

    schema = json.loads(
        resources.files("geometric_function_atlas")
        .joinpath("schema/sharp-bound.schema.json")
        .read_text(encoding="utf-8")
    )
    Draft202012Validator.check_schema(schema)
    for result in (
        sharp_coefficient_bound("starlike", "log_hankel2_1", family="convex", claimed="1/33"),
        sharp_coefficient_bound("exponential", {"a4": 1, "a2*a3": "-1/2"}, family="linear", alpha="1/2"),
        sharp_coefficient_bound("rational_kr", "hankel2_2"),
    ):
        payload = json.loads(json.dumps(result.to_dict()))
        Draft202012Validator(schema).validate(payload)
        validate_sharp_bound_payload(payload)
        assert payload["sampled_check"]["is_proof"] is False
        assert payload["novelty_claim"] is False
        assert payload["literature_status"] == "not_assessed"
        assert payload["certified"] is False


@pytest.mark.parametrize(
    "mutate",
    [
        lambda p: p["value"].update(exact="1/32"),
        lambda p: p["value"].update(decimal="0.031"),
        lambda p: p["value"].update(minimal_polynomial=[32, -1]),
        lambda p: p["extremal"].update(stratum="boundary_plus"),
        lambda p: p["canonical_inputs"].update(family="starlike"),
        lambda p: p["claim"].update(verdict="below_computed_maximum"),
        lambda p: p.update(certified=True),
        lambda p: p.update(certified=0),
        lambda p: p.update(novelty_claim=0),
        lambda p: p.update(schema_version=True),
        lambda p: p["sampled_check"].update(is_proof=0),
        lambda p: p["proof_basis"][1].update(status="checked_exactly"),
        lambda p: p.update(evidence_status="screened"),
        lambda p: p.update(novelty_claim=True),
        lambda p: p.update(extra=1),
        lambda p: p.pop("assumptions"),
    ],
)
def test_mutated_payloads_fail_closed(mutate) -> None:
    payload = json.loads(
        json.dumps(
            sharp_coefficient_bound(
                "starlike", "log_hankel2_1", family="convex", claimed="1/33"
            ).to_dict()
        )
    )
    mutate(payload)
    with pytest.raises(gfa.CorruptArtifactError):
        validate_sharp_bound_payload(payload)


def test_caller_supplied_payload_needs_the_generator_to_be_replayed() -> None:
    payload = sharp_coefficient_bound(IDENTITY, "a4").to_dict()
    assert payload["provenance"] == "caller_supplied"
    with pytest.raises(UnsupportedError):
        validate_sharp_bound_payload(payload)
    validate_sharp_bound_payload(payload, generator=IDENTITY)


def test_inputs_outside_the_exact_scope_fail_closed() -> None:
    with pytest.raises(UnsupportedError, match="algebraic"):
        sharp_coefficient_bound("parabolic", "hankel2_2")
    with pytest.raises(UnsupportedError):
        sharp_coefficient_bound("sine", "hankel3_1")
    with pytest.raises(UnsupportedError):
        sharp_coefficient_bound("sine", "a4", family="spirallike")
    with pytest.raises(InvalidInputError, match="weight"):
        sharp_coefficient_bound("sine", {"a4": 1, "a3": 1})
    with pytest.raises(InvalidInputError):
        sharp_coefficient_bound("sine", {})
    with pytest.raises(InvalidInputError):
        sharp_coefficient_bound("sine", {"__import__('os')": 1})
    with pytest.raises((InvalidInputError, TypeError)):
        sharp_coefficient_bound("sine", {"a4": 0.5})
    with pytest.raises((InvalidInputError, TypeError)):
        sharp_coefficient_bound("sine", {"a4": True})
    with pytest.raises(InvalidInputError, match="alpha"):
        sharp_coefficient_bound("sine", "a4", alpha="1/2")
    with pytest.raises(InvalidInputError, match="alpha"):
        sharp_coefficient_bound("sine", "a4", family="linear", alpha=2)
    with pytest.raises(ResourceLimitError):
        sharp_coefficient_bound("sine", {"a4": 10**200})
    with pytest.raises(InvalidInputError):
        sharp_coefficient_bound("sine", "a4", claimed=0.5)
    with pytest.raises(UnsupportedError):
        sharp_coefficient_bound("sine", "a4", claimed="pi/10")
    complex_phi = Generator(key="c", name="c", expression=1 + sp.I * z, citation="t")
    with pytest.raises(InvalidInputError, match="real"):
        sharp_coefficient_bound(complex_phi, "a4")


def test_identically_zero_functional_has_the_zero_maximum() -> None:
    assert sharp_coefficient_bound("sine", {"a4": 0}).value == 0
