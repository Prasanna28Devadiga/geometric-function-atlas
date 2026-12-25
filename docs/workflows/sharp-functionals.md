# Exact maxima for functionals of a₂, a₃, a₄

**Unreleased.** Check that `gfa --help` lists `sharp-bound` before using these
examples. The published 0.7.0 wheel does not include this solver.

`sharp_coefficient_bound` computes a candidate maximum of the modulus of a
coefficient functional over a subordination class. It can compare that value
with a constant you supply. The replay checks attainment exactly. Maximality
rests on a cited theorem and a written argument, so results carry
`certified: false`.

```bash
gfa sharp-bound starlike --functional log_hankel2_1 --family convex --claimed 1/33
gfa sharp-bound exponential --term "a2*a4=1" --term "a3^2=-9/10"
gfa sharp-bound --phi-coefficients "1,1/2,0" --functional inv_log_gamma3 --json
gfa sharp-functionals
```

```python
from geometric_function_atlas import sharp_coefficient_bound

result = sharp_coefficient_bound(
    "starlike", "log_hankel2_1", family="convex", claimed="1/33"
)
assert str(result.value) == "1/33"
assert result.claim.verdict == "equals_computed_maximum"
assert result.certified is False
```

In the first example, `starlike` selects the generator `(1+z)/(1-z)` and
`--family convex` selects the equation `1 + z f''/f' = phi(omega)`.
The verdict is `equals_computed_maximum`, `above_computed_maximum` or
`below_computed_maximum`. It orders two numbers. It does not judge a paper,
which may use another class, normalization or functional.

## What can be asked

- **Class.** All normalized `f` with `E(f) = phi(omega)` for a Schwarz function
  `omega`, where `E(f)` is `z f'/f` (`starlike`), `1 + z f''/f'` (`convex`),
  `f'` (`bounded_turning`) or `(1-alpha) f/z + alpha f'` (`linear`, exact
  rational `0 <= alpha <= 1`).
- **Generator.** A catalog key, a custom `Generator`, or exact `B1,B2,B3` on the
  command line. The coefficients must be real algebraic numbers in a field of
  degree at most four. You must know that `phi` is analytic in the whole open
  unit disk; see [the analyticity assumption](#the-analyticity-assumption).
- **Functional.** Any rational combination of monomials of one weight: `a3`,
  `a2^2` (weight 2); `a4`, `a2*a3`, `a2^3` (weight 3); `a2*a4`, `a3^2`,
  `a2^2*a3`, `a2^4` (weight 4). Thirteen are named, including the second Hankel
  determinants of `f`, of its inverse, and of both logarithmic sequences.

## How the value is found

Schur's theorem describes the coefficients `(c1,c2,c3)` of `omega` exactly.
After a rotation `c1 = x` lies in `[0,1]`, and maximising over the last
parameter leaves

$$
|a+b\zeta+d\zeta^2|+k(1-|\zeta|^2),\qquad |\zeta|\le 1,
$$

with real polynomials `a, b, d, k` in `x`. For fixed `x` the maximum lies at
`zeta = 1`, at `zeta = -1`, at a real interior critical point, or on
`|zeta| = 1` where its value is `|a-d| sqrt(1 - b^2/(4ad))`. Each case is an
algebraic function of `x` alone, so its critical points are roots of explicit
polynomials. The module docstring gives the full argument. Values are compared
as real algebraic numbers (minimal polynomial plus isolating interval), never as
floats.

## What is checked and what is not

`proof_basis` in each record lists the steps and how each one is supported.

| Step | Status |
|---|---|
| `phi` is analytic in the whole open unit disk | `assumed` |
| Schur's theorem on `(c1,c2,c3)` | `cited` |
| The maximum lies among the listed critical points and endpoints | `written_argument` |
| The reported point is admissible and attains the reported value | `checked_exactly` |

`certified` is true only if every step is `checked_exactly`, so it is currently
always `false`. The number of candidates compared is not evidence and is not
reported.

The last step is a replay that receives only the reported numbers. It checks
`0 <= c1 <= 1`, `|zeta| <= 1` and `eta` in `{-1, 0, 1}` exactly, rebuilds
`a2, a3, a4` from the class equation, and requires `|Phi|` to equal the reported
value as an algebraic number. If it fails, `sharp_coefficient_bound` raises
`UnresolvedError`. To check a saved JSON record, call
`validate_sharp_bound_payload(payload)`. For a custom generator, also pass
`generator=...` with the original `Generator`. A passing replay shows that the
value is attained. It does not show that it is the largest.

A 60-digit replay and a coarse binary64 sample are included as consistency
checks. The sample says `"is_proof": false`.

## The analyticity assumption

`phi` must be analytic in the whole open unit disk `|z| < 1`, with `phi(0) = 1`.
The package does not check this, for catalog or custom generators, and the three
coefficients cannot decide it: `1/(1-2z)` has perfectly good `B1, B2, B3` and a
pole at `z = 1/2`.

With the assumption, `phi(omega)` is analytic for every Schwarz function, and
each offered family equation has a solution analytic in the whole disk. The
reported Schur parameters give a Schwarz function, so the attaining member
belongs to the class. Without it, the number concerns only formal
three-coefficient jets, and no class member need attain it. The interior
mixed-derivative and Jackson `q`-difference equations can fail to have such
solutions and are not offered.

With `--phi-coefficients` the package uses the polynomial
`1 + B1 z + B2 z^2 + B3 z^3`, which is entire. The value applies to another
`phi` with the same three coefficients only if that `phi` is analytic too.

## Agreement with cited formulas

These cited statements are used as external test anchors. The computed value
equals the cited one at the listed parameters. This tests the package at those
parameters; it neither proves a formula for all parameters nor reviews a paper,
and the list is not complete.

| Source (version read) | Statement | Parameters |
|---|---|---|
| arXiv:2306.15467v1, (3.1), (3.10) | inverse log Hankel: convex 1/33, starlike 13/12 | — |
| arXiv:2603.15659v1, Thms 2.1, 2.2, 3.1, 3.2 | `phi = z + cosh z`: 1/4, 1/6, 1/16, 3/8, 3/44 | — |
| arXiv:2605.19614v1, Thms 3.1, 3.3 | convex, `phi = e^z`: 1/12, 1/24, 85/12096 | — |
| arXiv:2606.10186v4, Thm 3.1 (3.1) | `Gamma_2`, `Gamma_3`, starlike, `phi = e^(alpha z)` | 3 and 7 values |
| arXiv:2606.10186v4, Thm 5.1 (5.1) | inverse log Hankel, starlike, `phi = e^(alpha z)` | 5 values |
| arXiv:2605.29026v4, Thms 3.1, 3.2 (n = 2, 3), 4.1 | logarithmic bounds, `phi = e^(alpha z)` | 1/4, 1/2, 1 |

## Limits

- Transcendental coefficients (for example the parabolic class, `8/pi^2`),
  complex coefficients, and fields of degree above four are refused.
- Functionals containing `a5`, such as the third Hankel determinant, need a
  fourth Schur parameter and are out of scope.
- The solver accepts only the modulus of a polynomial of one rotation weight.
  Differences of moduli such as `|Gamma_2| - |Gamma_1|` are outside that form.
- Ma–Minda admissibility and univalence are neither checked nor needed for the
  maximum.
- A supplied constant uses integers, `sqrt`, `+ - * /` and integer powers, in at
  most 256 characters with at most four roots. The product of its root indices
  after expansion is at most eight. Size and power limits can trigger
  `ResourceLimitError`; NaN and infinity raise `InvalidInputError`.
- One extremal member is reported; uniqueness is not claimed.
