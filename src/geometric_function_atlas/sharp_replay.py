"""Exact replay of one reported extremal point, separate from the optimiser.

The optimiser in :mod:`.sharp_functionals` selects a maximiser among candidate
points. This module receives only the numbers it reports: ``B1..B3``, the
functional, the Schur parameters and the value. It does not see the strata, the
candidates or the admissibility conditions, and it derives everything again from
the defining recurrences. It therefore rejects a point outside the closed
parameter domain, or a value the point does not attain, whatever the optimiser
did.

Passing shows that the value is attained, so it is a lower bound for the
maximum. It does not show that no other point gives more. The replay shares only
the number arithmetic of :mod:`.algebraic` with the optimiser.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from fractions import Fraction
from typing import Any

import sympy as sp

from .algebraic import AlgebraicFunction, NumberField, RealAlgebraic, V, X

# monomial -> exponents of (a2, a3, a4); weight = i + 2j + 3k
MONOMIALS = {
    "a3": (0, 1, 0),
    "a2**2": (2, 0, 0),
    "a4": (0, 0, 1),
    "a2*a3": (1, 1, 0),
    "a2**3": (3, 0, 0),
    "a2*a4": (1, 0, 1),
    "a3**2": (0, 2, 0),
    "a2**2*a3": (2, 1, 0),
    "a2**4": (4, 0, 0),
}


def member_functional(
    phi: Sequence[Any],
    family: str,
    alpha: sp.Rational | None,
    terms: Sequence[tuple[str, Any]],
    schur: tuple[Any, Any, Any],
    *,
    modulus_squared: Any,
    number: Callable[[Any], Any],
) -> Any:
    """Evaluate the functional along ``omega -> phi(omega) -> f -> a2,a3,a4``.

    The arithmetic is generic: ``number`` maps exact constants into floats,
    ``mpmath`` numbers or polynomials. ``c1`` is real, and ``modulus_squared``
    is ``|zeta|^2``, which a polynomial ring cannot form by itself.
    """

    c, zeta, eta = schur
    one = number(sp.Integer(1))
    outer = one - c * c
    c2 = outer * zeta
    c3 = outer * ((one - modulus_squared) * eta - c * zeta**2)
    b1, b2, b3 = (number(value) for value in phi)
    p = (
        b1 * c,
        b1 * c2 + b2 * c**2,
        b1 * c3 + number(sp.Integer(2)) * b2 * c * c2 + b3 * c**3,
    )
    jet = [one]
    for n in (2, 3, 4):
        if family in {"starlike", "convex"}:
            # (n-1) s_n = sum p_k s_(n-k) for z s'/s = 1 + p1 z + ...
            total = p[0] * jet[n - 2]
            for k in range(2, n):
                total = total + p[k - 1] * jet[n - 1 - k]
            jet.append(total * number(sp.Rational(1, n - 1)))
        else:
            weight = sp.Integer(1) if alpha is None else alpha
            jet.append(p[n - 2] * number(1 / (1 - weight + n * weight)))
    if family == "convex":  # s = z f', so s_n = n a_n
        jet = [value * number(sp.Rational(1, n)) for n, value in enumerate(jet, 1)]
    result = number(sp.Integer(0))
    for monomial, coefficient in terms:
        i, j, k = MONOMIALS[monomial]
        result = result + number(coefficient) * jet[1] ** i * jet[2] ** j * jet[3] ** k
    return result


def isolates_one_root(number: RealAlgebraic) -> bool:
    """Check that a stored number denotes exactly one real algebraic number."""

    coefficients = number.polynomial
    if len(coefficients) < 2 or coefficients[0] == 0:
        return False
    if len(coefficients) == 2:
        root = Fraction(-coefficients[1], coefficients[0])
        return number.low == number.high == root
    if not number.low < number.high:
        return False
    polynomial = sp.Poly(coefficients, X, domain="ZZ")
    low, high = (sp.Rational(end.numerator, end.denominator) for end in (number.low, number.high))
    return bool(
        polynomial.eval(low) * polynomial.eval(high) < 0 and polynomial.count_roots(low, high) == 1
    )


def domain_failures(
    c1: RealAlgebraic, direction: RealAlgebraic, unimodular: bool, eta: int
) -> tuple[str, ...]:
    """List every way in which Schur parameters leave the closed domain.

    ``direction`` is ``zeta`` when real, or ``Re zeta`` when ``|zeta| = 1``; in
    both cases the condition ``|zeta| <= 1`` is ``-1 <= direction <= 1``.
    """

    failures = []
    limits = (
        ("c1", c1, 0, "c1 is outside [0, 1]"),
        (
            "zeta",
            direction,
            -1,
            "Re zeta is outside [-1, 1]" if unimodular else "zeta is outside the closed unit disk",
        ),
    )
    for name, value, lowest, message in limits:
        if not isolates_one_root(value):
            failures.append(f"{name} is not an isolated real algebraic number")
        elif (
            value.compare(RealAlgebraic.rational(Fraction(lowest))) < 0
            or value.compare(RealAlgebraic.rational(Fraction(1))) > 0
        ):
            failures.append(message)
    if type(eta) is not int or eta not in (-1, 0, 1):
        failures.append("eta is not -1, 0 or 1")
    return tuple(failures)


def exact_member_value(
    phi: Sequence[sp.Expr],
    family: str,
    alpha: sp.Rational | None,
    terms: Sequence[tuple[str, sp.Rational]],
    c1: RealAlgebraic,
    direction: RealAlgebraic,
    unimodular: bool,
    eta: int,
) -> RealAlgebraic | None:
    """Return ``|Phi|`` at the given parameters as an exact algebraic number.

    A rational ``direction`` is substituted directly. An irrational one is
    accepted only if it equals the stationary point in ``zeta`` of the
    functional derived here, which places it in the field of ``B1..B3`` and
    ``c1``; otherwise the result is ``None`` and the replay must fail.
    """

    field = NumberField.containing(phi)

    def number(value: Any) -> sp.Poly:
        return field.polynomial(value, X, V)

    zeta = number(V)
    expanded = member_functional(
        phi,
        family,
        alpha,
        terms,
        (number(X), zeta, number(eta)),
        modulus_squared=number(1) if unimodular else zeta**2,
        number=number,
    )
    rows: list[dict[tuple[int], Any]] = [{}, {}, {}]  # powers of zeta; at most two
    for (power, zeta_power), value in expanded.terms():
        rows[zeta_power][(power,)] = value
    a, b, d = (
        sp.Poly.from_dict(row, X, domain=field.domain) if row else field.polynomial(0)
        for row in rows
    )
    if direction.degree == 1:
        leading, constant = direction.polynomial
        top, bottom = field.polynomial(-constant), field.polynomial(leading)
    else:
        top, bottom = (-b * (a + d), a * d * 4) if unimodular else (-b, d * 2)
        if field.sign(bottom, c1) == 0:
            return None
        stationary = AlgebraicFunction(field, top, bottom).reduced().value(c1)
        if not stationary.same_as(direction):
            return None
    if unimodular:
        # |a + b zeta + d zeta^2|^2 with |zeta| = 1 and Re zeta = top/bottom
        squared = (
            (a**2 + b**2 + d**2 - a * d * 2) * bottom**2
            + b * (a + d) * top * bottom * 2
            + a * d * top**2 * 4
        )
        return AlgebraicFunction(field, squared, bottom**2, square_root=True).reduced().value(c1)
    value = a * bottom**2 + b * top * bottom + d * top**2
    if field.sign(value, c1) < 0:
        value = -value
    return AlgebraicFunction(field, value, bottom**2).reduced().value(c1)
