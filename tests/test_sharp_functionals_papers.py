"""Cited 2023-2026 formulas as external anchors at exact rational parameters.

Each expected value below is transcribed from the cited theorem, not produced
by the package. Agreement at a finite list of parameters tests this package at
those parameters only; it is not a proof for all alpha and not a review of the
cited papers.

Versions read: 2605.29026v4, 2606.10186v4, 2605.19614v1, 2603.15659v1.
"""

from __future__ import annotations

import pytest
import sympy as sp

from geometric_function_atlas import Generator, sharp_coefficient_bound, z

R = sp.Rational


def _exp(alpha: sp.Rational) -> Generator:
    return Generator(
        key="exp_alpha",
        name="exp(alpha z)",
        expression=sp.exp(alpha * z),
        citation="arXiv:2606.10186 (class S*_ex) and arXiv:2605.29026",
    )


def _value(generator, functional: str, family: str = "starlike") -> sp.Expr:
    return sharp_coefficient_bound(generator, functional, family=family).value


def _same(observed: sp.Expr, expected: sp.Expr) -> bool:
    """Exact equality of real algebraic numbers via their minimal polynomials."""

    x = sp.Symbol("x")
    return (
        sp.minimal_polynomial(observed, x) == sp.minimal_polynomial(expected, x)
        and abs(sp.N(observed - expected, 40)) < 1e-30
    )


# arXiv:2606.10186, Theorem 3.1, equation (3.1): |Gamma_3| on S*_ex.
def _gamma3_formula(a: sp.Rational) -> sp.Expr:
    if 686 * a**3 + 327 * a**2 - 210 * a - 92 <= 0:
        return a / 6
    if 1421 * a**3 + 812 * a**2 - 712 * a - 336 <= 0:
        return a * (7 * a + 2) / 18 * sp.sqrt(2 * (7 * a + 2) / (29 * a**2 + 42 * a + 12))
    if a**2 < R(928, 1943):
        return 29 * a * sp.sqrt((49 * a**2 - 16) ** 3) / (2232 * sp.sqrt(29 * a**2 - 12))
    return 29 * a**3 / 72


@pytest.mark.parametrize("alpha", [R(1, 2), R(3, 5), R(2, 3), R(17, 25), R(69, 100), R(7, 10), R(1)])
def test_2606_10186_theorem_3_1_inverse_log_gamma3(alpha) -> None:
    assert _same(_value(_exp(alpha), "inv_log_gamma3"), _gamma3_formula(alpha))


@pytest.mark.parametrize("alpha", [R(1, 3), R(2, 3), R(1)])
def test_2606_10186_theorem_3_1_inverse_log_gamma2(alpha) -> None:
    expected = alpha / 4 if alpha <= R(2, 3) else 3 * alpha**2 / 8
    assert _value(_exp(alpha), "inv_log_gamma2") == expected


# arXiv:2606.10186, Theorem 5.1, equation (5.1).
@pytest.mark.parametrize("alpha", [R(1, 5), R(2, 5), R(1, 2), R(3, 4), R(1)])
def test_2606_10186_theorem_5_1_inverse_log_hankel(alpha) -> None:
    expected = (
        alpha**2 / 16
        if alpha <= R(2, 5)
        else alpha**2 * (15 * alpha**2 + 10 * alpha + 4) / (4 * (35 * alpha**2 + 60 * alpha + 12))
    )
    assert _value(_exp(alpha), "inv_log_hankel2_1") == expected


# arXiv:2605.29026v4, Theorems 3.1/3.2 (n=2,3) and 4.1.
@pytest.mark.parametrize("alpha", [R(1, 4), R(1, 2), R(1)])
def test_2605_29026_logarithmic_bounds(alpha) -> None:
    phi = _exp(alpha)
    assert _value(phi, "log_gamma2") == alpha / 4
    assert _value(phi, "log_gamma3") == alpha / 6
    assert _value(phi, "log_gamma2", "convex") == alpha / 12
    assert _value(phi, "log_gamma3", "convex") == alpha / 24
    assert _value(phi, "log_hankel2_1") == alpha**2 / 16


# arXiv:2605.19614, Theorems 3.1 and 3.3, class C_e.
def test_2605_19614_convex_exponential_inverse_logarithms() -> None:
    assert _value("exponential", "inv_log_gamma2", "convex") == R(1, 12)
    assert _value("exponential", "inv_log_gamma3", "convex") == R(1, 24)
    assert _value("exponential", "inv_log_hankel2_1", "convex") == R(85, 12096)


# arXiv:2603.15659, Theorems 2.1, 2.2, 3.1 and 3.2, phi = z + cosh z.
def test_2603_15659_cosh_class() -> None:
    phi = Generator(
        key="z_plus_cosh", name="z+cosh z", expression=z + sp.cosh(z),
        citation="arXiv:2603.15659, equation (2.11)",
    )
    assert _value(phi, "log_gamma2") == R(1, 4)
    assert _value(phi, "log_gamma3") == R(1, 6)
    assert _value(phi, "log_hankel2_1") == R(1, 16)
    assert _value(phi, "inv_log_gamma2") == R(3, 8)
    assert _value(phi, "inv_log_hankel2_1") == R(3, 44)
