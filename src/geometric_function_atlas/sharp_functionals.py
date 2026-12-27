"""Exact candidate maxima of homogeneous functionals of ``a2, a3, a4``.

For ``phi(z) = 1 + B1 z + B2 z^2 + B3 z^3 + ...`` with real algebraic ``B1..B3``
let ``K(phi)`` be all normalized ``f`` whose family expression equals
``phi(omega)`` for some Schwarz function ``omega = c1 z + c2 z^2 + ...``. This
module computes ``max |Phi(a2,a3,a4)|`` over ``K(phi)`` for every rational,
rotation-homogeneous ``Phi`` of weight two, three or four.

Reduction. This is a written argument: step 1 cites a theorem, steps 2-4 are
proved here by hand, and none of them is machine-checked.

1. Schur: ``(c1,c2,c3)`` runs exactly over ``c2=(1-|c1|^2) zeta``,
   ``c3=(1-|c1|^2)((1-|zeta|^2) eta - conj(c1) zeta^2)`` with ``c1, zeta, eta``
   in the closed disk. Homogeneity and a rotation give ``c1 = x`` in ``[0,1]``.
2. Then ``Phi = a + b zeta + d zeta^2 + kappa (1-|zeta|^2) eta`` with real
   polynomials ``a, b, d, kappa`` in ``x``. Over ``eta`` the maximum of ``|Phi|``
   is ``h = |a + b zeta + d zeta^2| + k (1-|zeta|^2)``, ``k = |kappa|``.
3. Fix ``x``. If ``a d >= 0`` a real ``zeta`` is optimal (triangle equality).
   If ``a d < 0`` and ``zeta = r e^{i theta}``, ``|a+b zeta+d zeta^2|^2`` is a
   concave quadratic in ``cos(theta)``. Where its vertex lies inside ``(-1,1)``
   the maximum over ``theta`` is ``|a-d r^2| sqrt(1-b^2/(4ad))``, so ``h`` is
   affine in ``r^2`` and is maximised at ``r = 1`` or where ``zeta`` is real.
4. Hence the maximum lies on one of these one-variable strata:

   * ``boundary_plus/minus`` (``zeta = +1, -1``): ``|a +/- b + d|``;
   * ``interior_plus/minus`` (real ``zeta = s b / (2(k - s d))``, ``s = +/-1``):
     ``s a + k + b^2/(4(k - s d))`` when ``b^2 <= 4(k - s d)^2 != 0``;
   * ``boundary_complex`` (``|zeta| = 1``): ``|a-d| sqrt(1 - b^2/(4ad))`` when
     ``ad < 0`` and ``b^2 (a+d)^2 <= 16 a^2 d^2``.

   Under its stated condition each value is attained, so admissible extra
   candidates cannot raise the result, and the maximum is attained at ``x`` in
   ``{0,1}`` or at a critical point of a stratum. (If a stratum is constant, its
   value persists to an end of its validity interval, where ``x`` is 0 or 1 or
   ``zeta`` is ``+/-1``.) Without the conditions the formulas give values that no
   Schwarz function attains.

What is checked and what is not. :mod:`.sharp_replay` re-derives the reported
point from the numbers alone: exact membership in the closed parameter domain
and exact equality of ``|Phi|`` with the reported value. That confirms a lower
bound. That nothing exceeds it rests on the argument above, so every result has
``certified = False``. How many candidates were compared is not evidence.

``phi`` must be analytic in the whole open unit disk. This is assumed, not
checked, and ``B1..B3`` cannot decide it. Given it, ``phi(omega)`` is analytic
for every Schwarz function and each family equation offered here has a solution
analytic in the whole disk, so the reported jet belongs to a class member.
Without it the value only concerns formal jets. Ma-Minda admissibility and
univalence are neither used nor checked.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import islice
from typing import Any

import mpmath as mp
import sympy as sp

from .algebraic import (
    AlgebraicFunction,
    NumberField,
    RealAlgebraic,
    X,
    from_expression,
    parse_constant,
)
from .catalog import generator_artifact_version, generator_identity
from .coefficients import _resolve_generator, taylor_coefficients
from .contracts import (
    CheckStatus,
    CorruptArtifactError,
    FailureState,
    InvalidInputError,
    LiteratureStatus,
    ResourceLimitError,
    UnresolvedError,
    UnsupportedError,
    VerificationCheck,
    VerificationReport,
)
from .models import (
    MAX_EXPRESSION_INTEGER_BITS,
    MAX_EXPRESSION_NODES,
    Generator,
    validate_exact_expression,
)
from .sharp_replay import (
    MONOMIALS,
    domain_failures,
    exact_member_value,
    isolates_one_root,
    member_functional,
)
from .version import __version__

SHARP_BOUND_SCHEMA_VERSION = 1
FAMILIES = {
    "starlike": "z f'(z)/f(z) = phi(omega(z))",
    "convex": "1 + z f''(z)/f'(z) = phi(omega(z))",
    "bounded_turning": "f'(z) = phi(omega(z))",
    "linear": "(1-alpha) f(z)/z + alpha f'(z) = phi(omega(z))",
}
_METHOD = "schur_strata_exact_critical_values"
_DECIMAL_DIGITS = 30
_WITNESS_DIGITS = 60
_RATIONAL = re.compile(r"[+-]?[0-9]{1,128}(?:/(?P<denominator>[0-9]{1,128}))?", re.ASCII)
_SCHUR_REFERENCE = (
    "I. Schur, Über Potenzreihen, die im Innern des Einheitskreises beschränkt "
    "sind, J. Reine Angew. Math. 147 (1917), 205-232 (coefficient body)."
)
_LEMMA_REFERENCE = (
    "J. H. Choi, Y. C. Kim and T. Sugawa, A general approach to the "
    "Fekete-Szegö problem, J. Math. Soc. Japan 59 (2007), 707-727 (disk maximum; "
    "used as an independent test oracle)."
)

# What the result rests on. ``certified`` needs every step checked exactly.
_CHECKED = "checked_exactly"
_PROOF_BASIS = (
    ("phi is analytic in the whole open unit disk with the listed B1, B2, B3", "assumed"),
    (
        "Schur's theorem: the parametrised (c1, c2, c3) are exactly those of Schwarz functions",
        "cited",
    ),
    (
        "for each c1 the maximum over zeta and eta lies on a listed stratum, and the "
        + "maximum over c1 at an endpoint or a listed critical point",
        "written_argument",
    ),
    ("the reported point lies in the parameter domain and attains the reported value", _CHECKED),
)
_UNCERTIFIED = "exact_candidate_maximality_not_certified"
_VERDICTS = {
    0: "equals_computed_maximum",
    1: "above_computed_maximum",
    -1: "below_computed_maximum",
}

_FUNCTIONALS: dict[str, tuple[str, dict[str, str]]] = {
    "a3": ("|a3|", {"a3": "1"}),
    "a4": ("|a4|", {"a4": "1"}),
    "zalcman_a2a3_a4": ("|a2*a3 - a4|", {"a2*a3": "1", "a4": "-1"}),
    "hankel2_2": ("|a2*a4 - a3^2|", {"a2*a4": "1", "a3**2": "-1"}),
    "inv_a3": ("|A3| of the inverse", {"a2**2": "2", "a3": "-1"}),
    "inv_a4": ("|A4| of the inverse", {"a2**3": "-5", "a2*a3": "5", "a4": "-1"}),
    "inv_hankel2_2": (
        "|A2*A4 - A3^2| of the inverse",
        {"a2*a4": "1", "a3**2": "-1", "a2**2*a3": "-1", "a2**4": "1"},
    ),
    "log_gamma2": ("|gamma_2|", {"a3": "1/2", "a2**2": "-1/4"}),
    "log_gamma3": ("|gamma_3|", {"a4": "1/2", "a2*a3": "-1/2", "a2**3": "1/6"}),
    "log_hankel2_1": (
        "|gamma_1*gamma_3 - gamma_2^2|",
        {"a2*a4": "1/4", "a3**2": "-1/4", "a2**4": "1/48"},
    ),
    "inv_log_gamma2": ("|Gamma_2| of the inverse", {"a2**2": "3/4", "a3": "-1/2"}),
    "inv_log_gamma3": (
        "|Gamma_3| of the inverse",
        {"a2**3": "-5/3", "a2*a3": "2", "a4": "-1/2"},
    ),
    "inv_log_hankel2_1": (
        "|Gamma_1*Gamma_3 - Gamma_2^2| of the inverse",
        {"a2*a4": "1/4", "a3**2": "-1/4", "a2**2*a3": "-1/4", "a2**4": "13/48"},
    ),
}


def list_sharp_functionals() -> tuple[dict[str, Any], ...]:
    """Return the named functionals with their exact polynomial definitions."""

    return tuple(
        {
            "name": name,
            "display": display,
            "weight": _weight(next(iter(terms))),
            "terms": dict(terms),
        }
        for name, (display, terms) in _FUNCTIONALS.items()
    )


def _number(value: RealAlgebraic) -> dict[str, Any]:
    """Serialize a real algebraic number without losing exactness."""

    tight = value.refined(64)
    return {
        "exact": str(value.expression()),
        "minimal_polynomial": list(value.polynomial),
        "isolating_interval": [str(tight.low), str(tight.high)],
        "decimal": value.decimal(_DECIMAL_DIGITS),
    }


@dataclass(frozen=True, slots=True)
class ExtremalWitness:
    """Schur parameters ``(c1, zeta, eta)`` of one attaining Schwarz function."""

    stratum: str
    location: RealAlgebraic
    direction: RealAlgebraic
    unimodular: bool
    eta: int

    @property
    def c1(self) -> sp.Expr:
        return self.location.expression()

    @property
    def zeta(self) -> sp.Expr:
        value = self.direction.expression()
        return value + sp.I * sp.sqrt(1 - value**2) if self.unimodular else value

    def to_dict(self) -> dict[str, Any]:
        return {
            "stratum": self.stratum,
            "c1": _number(self.location),
            "zeta_kind": "unimodular_with_real_part" if self.unimodular else "real",
            "zeta": _number(self.direction),
            "eta": self.eta,
        }


@dataclass(frozen=True, slots=True)
class BoundClaim:
    """Exact comparison of a caller-supplied constant with the computed maximum.

    ``verdict`` orders two numbers. It does not judge a publication: a paper may
    use another class, normalization or functional.
    """

    text: str
    claimed: sp.Expr
    verdict: str


@dataclass(frozen=True, slots=True)
class _Replay:
    domain: tuple[str, ...]
    exact: RealAlgebraic | None
    exact_ok: bool
    numeric: str
    numeric_ok: bool
    points: int
    sampled: str
    sample_ok: bool


@dataclass(frozen=True, slots=True)
class SharpBoundResult:
    """Computed maximum, attaining parameters, and the evidence to review it."""

    generator: Generator
    phi_coefficients: tuple[sp.Expr, ...]
    family: str
    alpha: sp.Rational | None
    functional: str
    terms: tuple[tuple[str, sp.Rational], ...]
    maximum: RealAlgebraic
    extremal: ExtremalWitness
    claim: BoundClaim | None = None

    @property
    def value(self) -> sp.Expr:
        return self.maximum.expression()

    @property
    def weight(self) -> int:
        return _weight(self.terms[0][0])

    def _replayed(self) -> _Replay:
        witness = self.extremal
        return _replay(
            self.phi_coefficients, self.family, self.alpha, self.terms, self.maximum,
            witness.location, witness.direction, witness.unimodular, witness.eta,
        )

    @property
    def verification_report(self) -> VerificationReport:
        """Replay the numbers in this record; no stored outcome is trusted."""

        def check(name: str, checked: str, expected: Any, observed: Any, ok: bool, scope: str) -> VerificationCheck:
            return VerificationCheck(
                name=name,
                checked=checked,
                expected=expected,
                observed=observed,
                status=CheckStatus.PASS if ok else CheckStatus.FAIL,
                scope=scope,
                failure_reason=None if ok else f"{name} did not hold",
            )

        replay = self._replayed()
        decimal = self.maximum.decimal(_DECIMAL_DIGITS)
        checks = [
            check(
                "witness_domain_exact",
                "0 <= c1 <= 1, |zeta| <= 1 and eta in {-1, 0, 1} for the reported parameters",
                "no violation",
                "; ".join(replay.domain) or "no violation",
                not replay.domain,
                "exact comparison of algebraic numbers, separate from the optimiser",
            ),
            check(
                "witness_value_exact",
                "|Phi| re-derived from the reported parameters equals the reported value",
                str(self.value),
                "not replayable" if replay.exact is None else str(replay.exact.expression()),
                replay.exact_ok,
                "exact equality of algebraic numbers; establishes attainment, not maximality",
            ),
            check(
                "witness_value_numeric",
                "|Phi| of the member rebuilt numerically from the reported parameters",
                decimal,
                replay.numeric,
                replay.numeric_ok,
                f"{_WITNESS_DIGITS}-digit consistency check of the exact arithmetic",
            ),
            check(
                "sampled_upper_consistency",
                f"|Phi| at {replay.points} sampled Schur parameters",
                f"at most {decimal}",
                replay.sampled,
                replay.sample_ok,
                "binary64 sample; can refute but never establish the bound",
            ),
        ]
        if self.claim is not None:
            order = _claim_verdict(self.claim.claimed, self.maximum)
            checks.append(
                check(
                    "claim_comparison_exact",
                    "order of the claimed constant and the reported value",
                    order,
                    self.claim.verdict,
                    order == self.claim.verdict,
                    "exact order of two algebraic numbers",
                )
            )
        checks.append(
            VerificationCheck(
                name="global_maximality",
                checked="no Schwarz function gives a larger value",
                expected="machine-checked proof",
                observed="cited theorem and written argument",
                status=CheckStatus.SKIP,
                scope="not machine-checked; see proof_basis",
                required=False,
            )
        )
        return VerificationReport(checks=tuple(checks))

    @property
    def certified(self) -> bool:
        """True only if every step in the proof basis were checked exactly."""

        return self.verification_report.success and all(
            status == _CHECKED for _, status in _PROOF_BASIS
        )

    @property
    def evidence_status(self) -> str:
        if not self.verification_report.success:
            return FailureState.UNRESOLVED.value
        return _UNCERTIFIED

    def to_dict(self) -> dict[str, Any]:
        """Return the closed ``sharp-bound.schema.json`` record."""

        built_in = generator_artifact_version(self.generator) != "user-supplied"
        report = self.verification_report
        replay = self._replayed()
        return {
            "schema_version": SHARP_BOUND_SCHEMA_VERSION,
            "result_type": "sharp_coefficient_bound",
            "canonical_inputs": {
                "generator": generator_identity(self.generator),
                "phi_coefficients": [str(value) for value in self.phi_coefficients],
                "family": self.family,
                "family_equation": FAMILIES[self.family],
                "alpha": None if self.alpha is None else str(self.alpha),
                "functional": self.functional,
                "terms": {name: str(value) for name, value in self.terms},
                "weight": self.weight,
            },
            "value": _number(self.maximum),
            "extremal": self.extremal.to_dict(),
            "claim": None
            if self.claim is None
            else {"claimed": self.claim.text, "verdict": self.claim.verdict},
            "method": _METHOD,
            "evidence_status": self.evidence_status,
            "certified": self.certified,
            "proof_basis": [{"step": step, "status": status} for step, status in _PROOF_BASIS],
            "assumptions": [
                "phi is analytic in the whole open unit disk with phi(0) = 1; this is not "
                + "checked and does not follow from B1, B2, B3",
                "the class is every normalized f solving the family equation for some "
                + "Schwarz function omega",
                "Ma-Minda admissibility and univalence are not checked and not needed for the maximum",
            ],
            "sampled_check": {
                "points": replay.points,
                "maximum_observed": replay.sampled,
                "is_proof": False,
            },
            "verification": report.to_dict(),
            "source_references": [self.generator.citation, _SCHUR_REFERENCE, _LEMMA_REFERENCE],
            "provenance": "built_in" if built_in else "caller_supplied",
            "literature_status": LiteratureStatus.NOT_ASSESSED.value,
            "novelty_claim": False,
            "package_version": __version__,
            "failure_state": None if report.success else FailureState.UNRESOLVED.value,
        }


def sharp_coefficient_bound(
    generator: str | Generator,
    functional: str | Mapping[str, Any],
    *,
    family: str = "starlike",
    alpha: Any = None,
    claimed: Any = None,
) -> SharpBoundResult:
    """Compute the maximum of one functional over a subordination class exactly.

    ``functional`` is a name from :func:`list_sharp_functionals` or a mapping of
    monomials (``a3``, ``a2**2``; ``a4``, ``a2*a3``, ``a2**3``; ``a2*a4``,
    ``a3**2``, ``a2**2*a3``, ``a2**4``) of one common weight to exact rationals.
    ``family`` is ``starlike``, ``convex``, ``bounded_turning`` or ``linear``;
    the last needs an exact rational ``alpha`` in ``[0, 1]``.

    ``claimed`` is a constant built from integers, ``sqrt``, ``+ - * /`` and
    integer powers. It is compared exactly, giving ``equals_computed_maximum``,
    ``above_computed_maximum`` or ``below_computed_maximum``.

    ``phi`` must be analytic in the whole open unit disk; this is the caller's
    assumption and is not checked. The result is not certified: attainment is
    replayed exactly, but maximality rests on a cited theorem and a written
    argument. Transcendental ``B1..B3``, complex data and functionals involving
    ``a5`` or beyond are refused. :class:`UnresolvedError` is raised when the
    replay rejects the optimiser's own answer.
    """

    name, terms = _functional_terms(functional)
    exact_alpha = _family_parameter(family, alpha)
    resolved = _resolve_generator(generator)
    phi = tuple(taylor_coefficients(resolved, order=3))
    for index, value in enumerate(phi, 1):
        if value.is_real is not True:
            raise InvalidInputError(
                f"generator {resolved.key!r}: B{index} must be real and exact"
            )
    supplied = None if claimed is None else _claimed_constant(claimed)

    field = NumberField.containing(phi)
    form = _schwarz_form(field, phi, family, exact_alpha, terms)
    maximum, extremal = _maximise(field, _weight(terms[0][0]), form)
    claim = None
    if supplied is not None:
        claim = BoundClaim(*supplied, _claim_verdict(supplied[1], maximum))
    result = SharpBoundResult(
        generator=resolved,
        phi_coefficients=phi,
        family=family,
        alpha=exact_alpha,
        functional=name,
        terms=terms,
        maximum=maximum,
        extremal=extremal,
        claim=claim,
    )
    failed = [
        check.name
        for check in result.verification_report.required_checks
        if check.status is not CheckStatus.PASS
    ]
    if failed:
        raise UnresolvedError("the replay rejected the computed maximum: " + ", ".join(failed))
    return result


def validate_sharp_bound_payload(
    payload: Mapping[str, Any], *, generator: Generator | None = None
) -> None:
    """Recompute a serialized record and reject any field that differs.

    Built-in generators are resolved by key. A caller-supplied generator is only
    identified by a hash in the record, so the same :class:`Generator` must be
    passed again; formula text is never parsed from the payload.
    """

    try:
        record = json.loads(json.dumps(payload, allow_nan=False))
        inputs = record["canonical_inputs"]
        source: str | Generator = inputs["generator"]
        if record["provenance"] == "caller_supplied":
            if generator is None:
                raise UnsupportedError("pass the caller-supplied generator to replay this record")
            source = generator
        functional = inputs["functional"]
        claim = record["claim"]
        expected = sharp_coefficient_bound(
            source,
            inputs["terms"] if functional == "custom" else functional,
            family=inputs["family"],
            alpha=inputs["alpha"],
            claimed=None if claim is None else claim["claimed"],
        ).to_dict()
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise CorruptArtifactError("sharp-bound record is structurally invalid") from exc
    # Python equality treats False as 0 and True as 1; JSON evidence flags do not.
    if json.dumps(record, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise CorruptArtifactError("sharp-bound record does not match exact recomputation")


# --- input admission -----------------------------------------------------------


def _exact_rational(value: Any, *, label: str) -> sp.Rational:
    if isinstance(value, (bool, float)):
        raise InvalidInputError(f"{label} must be an exact rational")
    if isinstance(value, str):
        match = _RATIONAL.fullmatch(value)
        if match is None or (match["denominator"] or "1").strip("0") == "":
            raise InvalidInputError(f"{label} must use integer or integer/integer syntax")
        value = sp.Rational(value)
    elif isinstance(value, (int, Fraction)):
        value = sp.Rational(value)
    if not isinstance(value, sp.Rational):
        raise InvalidInputError(f"{label} must be an exact rational")
    if max(abs(int(value.p)).bit_length(), int(value.q).bit_length()) > MAX_EXPRESSION_INTEGER_BITS:
        raise ResourceLimitError(f"{label} exceeds the exact rational size bound")
    return value


def _weight(monomial: str) -> int:
    i, j, k = MONOMIALS[monomial]
    return i + 2 * j + 3 * k


def _functional_terms(
    functional: str | Mapping[str, Any],
) -> tuple[str, tuple[tuple[str, sp.Rational], ...]]:
    if isinstance(functional, str):
        if functional not in _FUNCTIONALS:
            raise UnsupportedError(
                f"unsupported functional {functional!r}; named functionals: "
                + ", ".join(_FUNCTIONALS)
            )
        name, supplied = functional, _FUNCTIONALS[functional][1]
    elif isinstance(functional, Mapping):
        name, supplied = "custom", dict(functional)
    else:
        raise InvalidInputError("functional must be a name or a mapping of monomials")
    terms: dict[str, sp.Rational] = {}
    for key, value in supplied.items():
        monomial = key.replace(" ", "").replace("^", "**") if isinstance(key, str) else None
        if monomial not in MONOMIALS or monomial in terms:
            raise InvalidInputError(
                f"unknown or repeated monomial {key!r}; use one of " + ", ".join(MONOMIALS)
            )
        terms[monomial] = _exact_rational(value, label=f"coefficient of {monomial}")
    if not terms:
        raise InvalidInputError("a functional needs at least one monomial")
    if len({_weight(monomial) for monomial in terms}) != 1:
        raise InvalidInputError("all monomials must share one rotation weight (2, 3 or 4)")
    return name, tuple((key, terms[key]) for key in MONOMIALS if key in terms)


def _family_parameter(family: Any, alpha: Any) -> sp.Rational | None:
    if family not in FAMILIES:
        raise UnsupportedError(f"unsupported family {family!r}; use one of " + ", ".join(FAMILIES))
    if family != "linear":
        if alpha is not None:
            raise InvalidInputError("alpha is only meaningful for the linear family")
        return None
    exact = _exact_rational(alpha, label="alpha")
    if not 0 <= exact <= 1:
        raise InvalidInputError("alpha must lie in [0, 1]")
    return exact


def _claimed_constant(claimed: Any) -> tuple[str, sp.Expr]:
    """Admit a claim as text, so that every stored claim can be replayed."""

    if isinstance(claimed, str):
        return claimed, parse_constant(claimed, label="claimed")
    if isinstance(claimed, int) and not isinstance(claimed, bool):
        claimed = _exact_rational(claimed, label="claimed")
    if not isinstance(claimed, sp.Expr):
        raise InvalidInputError("claimed must be an exact real algebraic constant")
    try:
        validate_exact_expression(claimed)
    except TypeError as exc:
        raise InvalidInputError("claimed must be an exact real algebraic constant") from exc
    except ValueError as exc:
        nodes = islice(sp.preorder_traversal(claimed), MAX_EXPRESSION_NODES)
        if any(node in (sp.oo, -sp.oo, sp.zoo, sp.nan) for node in nodes):
            raise InvalidInputError("claimed must be finite") from exc
        raise ResourceLimitError(f"claimed: {exc}") from exc
    text = str(claimed)
    return text, parse_constant(text, label="claimed")


@lru_cache(maxsize=256)
def _claim_verdict(claimed: sp.Expr, maximum: RealAlgebraic) -> str:
    return _VERDICTS[from_expression(claimed, label="claimed").compare(maximum)]


# --- algebra --------------------------------------------------------------------


def _member_polynomials(family: str, alpha: sp.Rational | None, p: Sequence[Any]) -> tuple[Any, Any, Any]:
    """Return a2,a3,a4 from ``phi(omega)=1+p1 z+p2 z^2+p3 z^3+...``."""

    p1, p2, p3 = p
    half, third = sp.Rational(1, 2), sp.Rational(1, 3)
    if family in {"starlike", "convex"}:
        a = (p1, (p2 + p1**2) * half, (p3 + p1 * p2 * (3 * half) + p1**3 * half) * third)
        if family == "starlike":
            return a
        return a[0] * half, a[1] * third, a[2] * sp.Rational(1, 4)
    weight = sp.Integer(1) if alpha is None else alpha
    return p1 * (1 / (1 + weight)), p2 * (1 / (1 + 2 * weight)), p3 * (1 / (1 + 3 * weight))


def _schwarz_form(
    field: NumberField,
    phi: Sequence[sp.Expr],
    family: str,
    alpha: sp.Rational | None,
    terms: Sequence[tuple[str, sp.Rational]],
) -> dict[tuple[int, int, int], sp.Expr]:
    """Expand the functional as a polynomial in the Schwarz coefficients."""

    c = sp.symbols("c1 c2 c3")
    c1, c2, c3 = (field.polynomial(symbol, *c) for symbol in c)
    b1, b2, b3 = (field.polynomial(value, *c) for value in phi)
    p = (b1 * c1, b1 * c2 + b2 * c1**2, b1 * c3 + b2 * c1 * c2 * 2 + b3 * c1**3)
    a2, a3, a4 = _member_polynomials(family, alpha, p)
    total = field.polynomial(0, *c)
    for monomial, coefficient in terms:
        i, j, k = MONOMIALS[monomial]
        total += a2**i * a3**j * a4**k * coefficient
    return {monomial: value for monomial, value in total.terms() if value != 0}


def _maximise(
    field: NumberField, weight: int, form: Mapping[tuple[int, int, int], sp.Expr]
) -> tuple[RealAlgebraic, ExtremalWitness]:
    def poly(expression: Any) -> sp.Poly:
        return field.polynomial(expression)

    def part(*monomial: int) -> sp.Poly:
        return poly(form.get(monomial, sp.Integer(0)))  # type: ignore[arg-type]

    x, one = poly(X), poly(1)
    rest = one - x**2
    zero = poly(0)
    if weight == 2:
        a, b, d, kappa = part(2, 0, 0) * x**2, part(0, 1, 0) * rest, zero, zero
    elif weight == 3:
        lead = part(0, 0, 1)
        a, b = part(3, 0, 0) * x**3, part(1, 1, 0) * x * rest
        d, kappa = -lead * x * rest, lead * rest
    else:
        lead = part(1, 0, 1)
        a, b = part(4, 0, 0) * x**4, part(2, 1, 0) * x**2 * rest
        d, kappa = rest * (part(0, 2, 0) * rest - lead * x**2), lead * x * rest
    ends = [RealAlgebraic.rational(Fraction(0)), RealAlgebraic.rational(Fraction(1))]
    kappa_sign = 0 if weight == 2 else field.sign(lead, ends[1])
    k = kappa * kappa_sign

    found: list[tuple[AlgebraicFunction, RealAlgebraic, str, int]] = []

    def collect(name: str, function: AlgebraicFunction, valid: Any, eta: int) -> None:
        for point in [*ends, *function.critical_points()]:
            if valid(point):
                found.append((function, point, name, eta))

    for name, boundary in (("boundary_plus", a + b + d), ("boundary_minus", a - b + d)):
        collect(name, AlgebraicFunction(field, boundary, one), lambda point: True, 0)
    for name, s in (("interior_plus", 1), ("interior_minus", -1)):
        q = k - d * s
        if q.is_zero:
            continue
        slack = q**2 * 4 - b**2

        def inside(point: RealAlgebraic, q: sp.Poly = q, slack: sp.Poly = slack) -> bool:
            return _interior_admissible(field, q, slack, point)

        collect(
            name,
            AlgebraicFunction(field, (a * s + k) * q * 4 + b**2, q * 4).reduced(),
            inside,
            s * kappa_sign,
        )
    product = a * d
    if not product.is_zero:
        room = product**2 * 16 - b**2 * (a + d) ** 2

        def nonreal(point: RealAlgebraic) -> bool:
            return _unimodular_admissible(field, product, room, point)

        collect(
            "boundary_complex",
            AlgebraicFunction(
                field, (a - d) ** 2 * (product * 4 - b**2), product * 4, square_root=True
            ).reduced(),
            nonreal,
            0,
        )

    function, point, name, eta = _largest(field, found)
    signed = _signed(field, function, point, name)
    maximum = signed.value(point)
    if name.startswith("interior"):
        s = 1 if name.endswith("plus") else -1
        direction = AlgebraicFunction(field, b * s, (k - d * s) * 2).reduced().value(point)
    elif name == "boundary_complex":
        direction = AlgebraicFunction(field, -b * (a + d), product * 4).reduced().value(point)
    else:
        direction = RealAlgebraic.rational(Fraction(1 if name.endswith("plus") else -1))
    witness = ExtremalWitness(name, point, direction, name == "boundary_complex", eta)
    return maximum, witness


def _interior_admissible(
    field: NumberField, q: sp.Poly, slack: sp.Poly, point: RealAlgebraic
) -> bool:
    """The real stationary ``zeta = +/-b/(2q)`` exists and lies in ``[-1, 1]``."""

    return field.sign(q, point) != 0 and field.sign(slack, point) >= 0


def _unimodular_admissible(
    field: NumberField, product: sp.Poly, room: sp.Poly, point: RealAlgebraic
) -> bool:
    """``a d < 0`` and the stationary ``Re zeta`` lies in ``[-1, 1]``."""

    return field.sign(product, point) < 0 and field.sign(room, point) >= 0


def _signed(
    field: NumberField, function: AlgebraicFunction, point: RealAlgebraic, name: str
) -> AlgebraicFunction:
    """Turn the signed ``zeta=+/-1`` polynomial into its modulus at ``point``."""

    if name in {"boundary_plus", "boundary_minus"} and field.sign(function.numerator, point) < 0:
        return AlgebraicFunction(field, -function.numerator, function.denominator)
    return function


def _largest(
    field: NumberField, found: Sequence[tuple[AlgebraicFunction, RealAlgebraic, str, int]]
) -> tuple[AlgebraicFunction, RealAlgebraic, str, int]:
    """Select an exact maximiser, preferring the simplest extremal location."""

    rows = [(_signed(field, row[0], row[1], row[2]), row) for row in found]
    enclosures = [function.enclosure(row[1], 160) for function, row in rows]
    floor = max(low for low, _ in enclosures)
    contenders = [
        (function.value(row[1]), row)
        for (function, row), (_, high) in zip(rows, enclosures, strict=True)
        if high >= floor
    ]
    best = contenders[0][0]
    for value, _ in contenders[1:]:
        if value.compare(best) > 0:
            best = value
    ties = [row for value, row in contenders if value.same_as(best)]
    return min(ties, key=lambda row: (row[1].degree, row[1].high.denominator))


# --- replay of a finished record ---------------------------------------------------


# typed=True distinguishes only direct arguments. Keep eta outside the witness
# so a cached integer 0 or 1 cannot validate a boolean or a float in its place.
@lru_cache(maxsize=256, typed=True)
def _replay(
    phi: tuple[sp.Expr, ...],
    family: str,
    alpha: sp.Rational | None,
    terms: tuple[tuple[str, sp.Rational], ...],
    maximum: RealAlgebraic,
    location: RealAlgebraic,
    direction: RealAlgebraic,
    unimodular: bool,
    eta: int,
) -> _Replay:
    """Check the reported numbers against each other, using nothing else."""

    domain = domain_failures(location, direction, unimodular, eta)
    points, sampled = _sample(phi, family, alpha, terms)
    sample_ok = False
    if isolates_one_root(maximum):
        ceiling = float(maximum.decimal(20))
        sample_ok = sampled <= ceiling + 1e-9 * (1 + ceiling)
    observed = f"{sampled:.12g}"
    if domain or not isolates_one_root(maximum):
        # Outside the domain the formulas describe no Schwarz function.
        return _Replay(domain, None, False, "not replayable", False, points, observed, sample_ok)
    exact = exact_member_value(phi, family, alpha, terms, location, direction, unimodular, eta)
    with mp.workdps(_WITNESS_DIGITS + 10):
        zeta = _mpf(direction)
        if unimodular:
            zeta = mp.mpc(zeta, mp.sqrt(1 - zeta**2))
        attained = abs(
            member_functional(
                phi,
                family,
                alpha,
                terms,
                (_mpf(location), zeta, eta),
                modulus_squared=abs(zeta) ** 2,
                number=lambda value: mp.mpmathify(sp.N(value, _WITNESS_DIGITS + 10)),
            )
        )
        expected = _mpf(maximum)
        numeric_ok = bool(
            abs(attained - expected) <= mp.mpf(10) ** (-_WITNESS_DIGITS + 10) * (1 + expected)
        )
        numeric = str(mp.nstr(attained, _DECIMAL_DIGITS))
    return _Replay(
        domain=domain,
        exact=exact,
        exact_ok=exact is not None and exact.same_as(maximum),
        numeric=numeric,
        numeric_ok=numeric_ok,
        points=points,
        sampled=observed,
        sample_ok=sample_ok,
    )


def _mpf(value: RealAlgebraic) -> Any:
    tight = value.refined(4 * (_WITNESS_DIGITS + 10))
    middle = (tight.low + tight.high) / 2
    return mp.mpf(middle.numerator) / middle.denominator


def _sample(
    phi: Sequence[sp.Expr],
    family: str,
    alpha: sp.Rational | None,
    terms: Sequence[tuple[str, sp.Rational]],
) -> tuple[int, float]:
    """Deterministic coarse binary64 sample of the coefficient body."""

    number = lru_cache(maxsize=None)(float)
    unit = [complex(mp.cos(t), mp.sin(t)) for t in mp.linspace(0, 2 * mp.pi, 17)[:-1]]
    disk = [0j] + [r / 4 * u for r in range(1, 5) for u in unit]
    best, count = 0.0, 0
    for step in range(13):
        for zeta in disk:
            for eta in unit[::4]:
                value = member_functional(
                    phi,
                    family,
                    alpha,
                    terms,
                    (step / 12, zeta, eta),
                    modulus_squared=abs(zeta) ** 2,
                    number=number,
                )
                best, count = max(best, abs(value)), count + 1
    return count, best
