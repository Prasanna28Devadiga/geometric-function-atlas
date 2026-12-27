"""Bounded exact real algebraic numbers for one-variable optimisation.

A number is a primitive irreducible integer polynomial together with a rational
interval that contains exactly one of its real roots. Signs, equality and order
are decided exactly: rational interval refinement separates different numbers,
and a resultant (or divisibility) argument recognises genuine zeros. Binary
floating point is never used to decide anything in this module.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

import sympy as sp

from .contracts import InvalidInputError, ResourceLimitError, UnsupportedError
from .exact import ExactExpressionError, parse_exact_expression
from .models import validate_exact_expression

X = sp.Symbol("x")
T = sp.Symbol("t")
V = sp.Symbol("v")
MAX_FIELD_DEGREE = 4
MAX_REFINEMENT_BITS = 8_192
# Bounds on a caller-supplied constant. The first four are checked on the text,
# before parsing, because the parser evaluates powers and products eagerly.
MAX_CONSTANT_LENGTH = 256
MAX_SYMBOLIC_ATOMS = 4
MAX_CONSTANT_POWER = 64
MAX_SYMBOLIC_POWER = 4
# Bound on the degree that eliminating the radicals one by one can produce.
MAX_CONSTANT_DEGREE = 8
_CONSTANT_TOKEN = re.compile(r"[0-9]+|\*\*|[()]|sqrt|asin|pi|E")

Interval = tuple[Fraction, Fraction]


def _fraction(value: Any) -> Fraction:
    rational = sp.Rational(value)
    return Fraction(int(rational.p), int(rational.q))


def _rational(value: Fraction) -> sp.Rational:
    return sp.Rational(value.numerator, value.denominator)


def _add(left: Interval, right: Interval) -> Interval:
    return left[0] + right[0], left[1] + right[1]


def _multiply(left: Interval, right: Interval) -> Interval:
    products = [a * b for a in left for b in right]
    return min(products), max(products)


def _divide(left: Interval, right: Interval) -> Interval:
    return _multiply(left, (1 / right[1], 1 / right[0]))


def _primitive(polynomial: sp.Poly) -> tuple[int, ...]:
    primitive = polynomial.clear_denoms(convert=True)[1].primitive()[1]
    values = [int(value) for value in primitive.all_coeffs()]
    return tuple(-value for value in values) if values[0] < 0 else tuple(values)


def _sign_at(coefficients: Sequence[int], point: Fraction) -> int:
    total, power = 0, 1
    for value in coefficients:
        total = total * point.numerator + value * power
        power *= point.denominator
    return (total > 0) - (total < 0)


@dataclass(frozen=True, slots=True)
class RealAlgebraic:
    """One real root of a primitive irreducible integer polynomial."""

    polynomial: tuple[int, ...]
    low: Fraction
    high: Fraction

    @classmethod
    def rational(cls, value: Fraction) -> RealAlgebraic:
        return cls((value.denominator, -value.numerator), value, value)

    @property
    def degree(self) -> int:
        return len(self.polynomial) - 1

    def refined(self, bits: int) -> RealAlgebraic:
        """Shrink the isolating interval to width at most ``2**-bits``."""

        if self.degree == 1:
            return self
        low, high = self.low, self.high
        width = Fraction(1, 2**bits)
        left_sign = _sign_at(self.polynomial, low)
        while high - low > width:
            middle = (low + high) / 2
            if _sign_at(self.polynomial, middle) == left_sign:
                low = middle
            else:
                high = middle
        return RealAlgebraic(self.polynomial, low, high)

    def same_as(self, other: RealAlgebraic) -> bool:
        if self.polynomial != other.polynomial:
            return False
        if self.degree == 1:
            return True
        low, high = max(self.low, other.low), min(self.high, other.high)
        # Both intervals isolate one simple root, so they isolate the same root
        # exactly when the defining polynomial changes sign on the overlap.
        return low < high and (
            _sign_at(self.polynomial, low) != _sign_at(self.polynomial, high)
        )

    def compare(self, other: RealAlgebraic) -> int:
        if self.same_as(other):
            return 0
        bits = 32
        left, right = self, other
        while True:
            if left.high < right.low:
                return -1
            if right.high < left.low:
                return 1
            left, right = left.refined(bits), right.refined(bits)
            bits = _more_bits(bits)

    def expression(self) -> sp.Expr:
        """Return radicals when elementary, otherwise an indexed ``CRootOf``."""

        if self.degree == 1:
            return _rational(self.low)
        polynomial = sp.Poly(self.polynomial, X, domain="ZZ")
        odd = any(self.polynomial[1::2])
        if self.degree == 2 or (self.degree == 4 and not odd):
            for root in sp.roots(polynomial, multiple=True):
                numeric = sp.N(root, 60)
                if numeric.is_real and self._near(numeric):
                    return root
        index = polynomial.count_roots(None, _rational(self.low))
        return sp.CRootOf(polynomial, int(index), radicals=False)

    def _near(self, numeric: sp.Expr) -> bool:
        tight = self.refined(128)
        return abs(sp.Rational(numeric) - _rational(tight.low)) < sp.Rational(1, 2**100)

    def decimal(self, digits: int) -> str:
        tight = self.refined(4 * digits + 16)
        return str(sp.N(_rational((tight.low + tight.high) / 2), digits))


def _more_bits(bits: int) -> int:
    if bits >= MAX_REFINEMENT_BITS:
        raise ResourceLimitError("exact root separation exceeded the refinement bound")
    return bits * 2


def roots_in_open_unit_interval(polynomial: sp.Poly) -> list[RealAlgebraic]:
    """Isolate every distinct real root strictly between zero and one."""

    found: list[RealAlgebraic] = []
    for factor, _ in polynomial.factor_list()[1]:
        coefficients = _primitive(factor)
        if factor.degree() == 1:
            root = Fraction(-coefficients[1], coefficients[0])
            if 0 < root < 1:
                found.append(RealAlgebraic.rational(root))
            continue
        for (low, high), _ in factor.intervals(inf=0, sup=1):
            root_interval = RealAlgebraic(coefficients, _fraction(low), _fraction(high))
            found.append(root_interval)
    return found


def select_root(
    polynomial: sp.Poly, enclosure: Callable[[int], Interval]
) -> RealAlgebraic:
    """Return the root of ``polynomial`` tracked by a shrinking enclosure."""

    factors = [factor for factor, _ in polynomial.factor_list()[1]]
    bits = 64
    while True:
        low, high = enclosure(bits)
        if low == high:
            return RealAlgebraic.rational(low)
        hits = [
            factor
            for factor in factors
            for _ in range(int(factor.count_roots(_rational(low), _rational(high))))
        ]
        if len(hits) == 1:
            coefficients = _primitive(hits[0])
            if len(coefficients) == 2:
                return RealAlgebraic.rational(Fraction(-coefficients[1], coefficients[0]))
            return RealAlgebraic(coefficients, low, high)
        bits = _more_bits(bits)


def _check_constant_text(text: str, label: str) -> None:
    """Bound the work of parsing ``text`` without evaluating any of it.

    Nested powers multiply, so ``((9**64)**64)`` counts as a 4096th power. Text
    that is malformed is left for the parser to reject.
    """

    if len(text) > MAX_CONSTANT_LENGTH:
        raise ResourceLimitError(f"{label} exceeds {MAX_CONSTANT_LENGTH} characters")
    tokens = _CONSTANT_TOKEN.findall(text)
    # Even unsupported constants such as pi can enter an eager expansion
    # before we know whether the expression simplifies to an algebraic value.
    if sum(token.isalpha() for token in tokens) > MAX_SYMBOLIC_ATOMS:
        raise ResourceLimitError(f"{label} uses more than {MAX_SYMBOLIC_ATOMS} symbolic atoms")
    # Each group records (contains a symbolic atom, largest accumulated power).
    groups = [(False, 1)]
    calls: list[bool] = []
    last = (False, 1)
    for index, token in enumerate(tokens):
        before = tokens[index - 1] if index else ""
        if token == "(":
            calls.append(before in {"sqrt", "asin"})
            groups.append((False, 1))
            continue
        if token == ")":
            if not calls:
                return
            is_call = calls.pop()
            symbolic, power = groups.pop()
            last = (symbolic or is_call, power)
        elif token in {"pi", "E"}:
            last = (True, 1)
        elif token == "**":
            exponent = tokens[index + 1] if index + 1 < len(tokens) else ""
            if not exponent.isdigit():
                return
            last = (last[0], last[1] * int(exponent))
            if last[1] > (MAX_SYMBOLIC_POWER if last[0] else MAX_CONSTANT_POWER):
                raise ResourceLimitError(f"{label} uses powers that are too large to expand")
        else:
            if before != "**":
                last = (False, 1)
            continue
        groups[-1] = (groups[-1][0] or last[0], max(groups[-1][1], last[1]))


def _degree_bound(expression: sp.Basic) -> int:
    """Bound the degrees formed while eliminating the roots in ``expression``."""

    if isinstance(expression, sp.Pow) and isinstance(expression.exp, sp.Rational):
        return _degree_bound(expression.base) * int(expression.exp.q)
    return math.prod(_degree_bound(argument) for argument in expression.args)


def parse_constant(text: str, *, label: str) -> sp.Expr:
    """Parse a caller-supplied exact constant whose algebra is known to be small."""

    _check_constant_text(text, label)
    try:
        value = parse_exact_expression(text)
    except ExactExpressionError as exc:
        raise InvalidInputError(f"{label} is not an exact constant: {exc}") from exc
    if value.is_finite is False:
        raise InvalidInputError(f"{label} must be finite")
    try:
        validate_exact_expression(value)
    except ValueError as exc:
        raise ResourceLimitError(f"{label}: {exc}") from exc
    if _degree_bound(value) > MAX_CONSTANT_DEGREE:
        raise ResourceLimitError(
            f"{label} combines too many roots; the degree bound is {MAX_CONSTANT_DEGREE}"
        )
    return value


def from_expression(expression: sp.Expr, *, label: str) -> RealAlgebraic:
    """Convert a real algebraic SymPy constant, rejecting everything else.

    The cost grows with the product of the root indices, so callers bound that
    product first (:func:`parse_constant`, :meth:`NumberField.containing`).
    """

    if expression.is_Rational:
        return RealAlgebraic.rational(_fraction(expression))
    if expression.free_symbols or expression.has(sp.Float):
        raise InvalidInputError(f"{label} must be an exact constant")
    try:
        polynomial = sp.minimal_polynomial(expression, X, polys=True)
    except ZeroDivisionError as exc:
        raise InvalidInputError(f"{label} divides by zero") from exc
    except (sp.polys.polyerrors.NotAlgebraic, NotImplementedError) as exc:
        raise UnsupportedError(f"{label} must be a real algebraic number") from exc
    defining = sp.Poly(polynomial.as_expr(), X, domain="QQ")
    if defining.degree() == 1:
        leading, constant = defining.all_coeffs()
        return RealAlgebraic.rational(_fraction(-constant / leading))
    numeric = sp.N(expression, 20)
    if numeric.is_real is not True:
        raise InvalidInputError(f"{label} must be real")
    magnitude = max(0, _fraction(sp.Rational(numeric)).__floor__().bit_length())

    def enclosure(bits: int) -> Interval:
        # Relative precision covers the integer part, so the radius is honest
        # for large constants. ``strict`` refuses an unreached precision.
        digits = math.ceil((bits + magnitude) * 0.30103) + 10
        try:
            centre = expression.evalf(digits, maxn=4 * digits + 100, strict=True)
        except sp.core.evalf.PrecisionExhausted as exc:
            raise ResourceLimitError(f"{label} could not be isolated") from exc
        radius = Fraction(1, 2**bits)
        middle = _fraction(sp.Rational(centre))
        return middle - radius, middle + radius

    return select_root(defining, enclosure)


@dataclass(frozen=True, slots=True)
class NumberField:
    """The real field generated by the exact input coefficients."""

    domain: Any
    modulus: sp.Poly | None
    generator: RealAlgebraic | None

    @classmethod
    def containing(cls, values: Sequence[sp.Expr]) -> NumberField:
        if all(value.is_Rational for value in values):
            return cls(sp.QQ, None, None)
        roots = {
            power
            for value in values
            for power in value.atoms(sp.Pow)
            if isinstance(power.exp, sp.Rational)
        }
        if math.prod(int(power.exp.q) for power in roots) > MAX_CONSTANT_DEGREE:
            raise ResourceLimitError(
                "the generator coefficients combine too many roots; "
                f"the degree bound is {MAX_CONSTANT_DEGREE}"
            )
        try:
            domain, _ = sp.construct_domain(list(values), extension=True)
        except ZeroDivisionError as exc:
            raise InvalidInputError("a generator coefficient divides by zero") from exc
        if domain.is_ZZ or domain.is_QQ:
            return cls(sp.QQ, None, None)
        if not domain.is_Algebraic:
            raise UnsupportedError(
                "exact optimisation requires real algebraic generator coefficients; "
                "transcendental coefficients are outside this operation"
            )
        primitive = domain.to_sympy(domain.unit)
        root = from_expression(primitive, label="the coefficient field generator")
        if root.degree > MAX_FIELD_DEGREE:
            raise ResourceLimitError(
                f"the coefficient field degree must be at most {MAX_FIELD_DEGREE}"
            )
        return cls(domain, sp.Poly(root.polynomial, T, domain="QQ"), root)

    def polynomial(self, expression: Any, *symbols: sp.Symbol) -> sp.Poly:
        return sp.Poly(expression, *(symbols or (X,)), domain=self.domain)

    def rows(self, polynomial: sp.Poly) -> list[list[Fraction]]:
        """Return coefficients of powers of x, each a polynomial in the generator."""

        rows = []
        for value in polynomial.rep.to_list():
            if self.modulus is None:
                rows.append([_fraction(sp.QQ.to_sympy(sp.QQ.convert(value)))])
            else:
                rows.append([_fraction(sp.QQ.to_sympy(item)) for item in value.to_list()] or [Fraction(0)])
        return rows or [[Fraction(0)]]

    def bivariate(self, polynomial: sp.Poly) -> sp.Expr:
        rows = self.rows(polynomial)
        return sp.Add(
            *(
                _rational(value) * T ** (len(row) - 1 - j) * X ** (len(rows) - 1 - i)
                for i, row in enumerate(rows)
                for j, value in enumerate(row)
            )
        )

    def norm(self, expression: sp.Expr, variable: sp.Symbol) -> sp.Poly:
        """Eliminate the field generator, giving a rational polynomial."""

        if self.modulus is not None:
            expression = sp.resultant(self.modulus.as_expr(), expression, T)
        return sp.Poly(expression, variable, domain="QQ")

    def enclosure(self, polynomial: sp.Poly, point: RealAlgebraic, bits: int) -> Interval:
        location = point.refined(bits)
        at: Interval = (location.low, location.high)
        if self.generator is not None:
            tight = self.generator.refined(bits)
            root: Interval = (tight.low, tight.high)
        else:
            root = (Fraction(0), Fraction(0))
        total: Interval = (Fraction(0), Fraction(0))
        for row in self.rows(polynomial):
            inner: Interval = (Fraction(0), Fraction(0))
            for value in row:
                inner = _add(_multiply(inner, root), (value, value))
            total = _add(_multiply(total, at), inner)
        return total

    def _is_zero(self, polynomial: sp.Poly, point: RealAlgebraic) -> bool:
        defining = sp.Poly(point.polynomial, X, domain="QQ")
        if self.modulus is None:
            return bool(polynomial.rem(defining).is_zero)
        values = self.norm(
            sp.resultant(defining.as_expr(), V - self.bivariate(polynomial), X), V
        )
        coefficients = list(reversed(values.all_coeffs()))
        if coefficients[0] != 0:
            return False
        nonzero = next(i for i, value in enumerate(coefficients) if value != 0)
        tail = [abs(value) for value in coefficients[nonzero:]]
        # Cauchy: every nonzero conjugate value has modulus at least this gap.
        gap = _fraction(tail[0] / (tail[0] + max(tail[1:], default=sp.Integer(0))))
        bits = 64
        while True:
            low, high = self.enclosure(polynomial, point, bits)
            if low > 0 or high < 0:
                return False
            if max(-low, high) < gap:
                return True
            bits = _more_bits(bits)

    def sign(self, polynomial: sp.Poly, point: RealAlgebraic) -> int:
        """Exact sign of ``polynomial(point)``."""

        if polynomial.is_zero:
            return 0
        bits = 64
        low, high = self.enclosure(polynomial, point, bits)
        if low <= 0 <= high and self._is_zero(polynomial, point):
            return 0
        while low <= 0 <= high:
            bits = _more_bits(bits)
            low, high = self.enclosure(polynomial, point, bits)
        return 1 if low > 0 else -1


@dataclass(frozen=True, slots=True)
class AlgebraicFunction:
    """``numerator/denominator`` or its nonnegative square root, over a field."""

    field: NumberField
    numerator: sp.Poly
    denominator: sp.Poly
    square_root: bool = False

    def reduced(self) -> AlgebraicFunction:
        common = self.numerator.gcd(self.denominator)
        return AlgebraicFunction(
            self.field,
            self.numerator.quo(common),
            self.denominator.quo(common),
            self.square_root,
        )

    def critical_points(self) -> list[RealAlgebraic]:
        """Interior critical points; conjugate extras are harmless candidates."""

        numerator, denominator = self.numerator, self.denominator
        derivative = numerator.diff(X) * denominator - numerator * denominator.diff(X)
        if derivative.is_zero:
            return []
        return roots_in_open_unit_interval(
            self.field.norm(self.field.bivariate(derivative), X)
        )

    def enclosure(self, point: RealAlgebraic, bits: int) -> Interval:
        """Enclose the value; the denominator must be nonzero at ``point``."""

        while True:
            bottom = self.field.enclosure(self.denominator, point, bits)
            if bottom[0] > 0 or bottom[1] < 0:
                break
            bits = _more_bits(bits)
        low, high = _divide(self.field.enclosure(self.numerator, point, bits), bottom)
        if not self.square_root:
            return low, high
        return _floor_sqrt(max(low, Fraction(0)), bits), _ceil_sqrt(max(high, Fraction(0)), bits)

    def value(self, point: RealAlgebraic) -> RealAlgebraic:
        """Exact algebraic value at ``point`` with its minimal polynomial."""

        if self.field.sign(self.numerator, point) == 0:
            return RealAlgebraic.rational(Fraction(0))
        power = V**2 if self.square_root else V
        relation = self.field.bivariate(self.denominator) * power - self.field.bivariate(
            self.numerator
        )
        eliminated = sp.resultant(
            sp.Poly(point.polynomial, X, domain="QQ").as_expr(), sp.expand(relation), X
        )
        return select_root(
            self.field.norm(eliminated, V), lambda bits: self.enclosure(point, bits)
        )


def _floor_sqrt(value: Fraction, bits: int) -> Fraction:
    scale = 4**bits
    root = sp.integer_nthroot(value.numerator * scale // value.denominator, 2)[0]
    return Fraction(int(root), 2**bits)


def _ceil_sqrt(value: Fraction, bits: int) -> Fraction:
    return _floor_sqrt(value, bits) + Fraction(1, 2**bits)
