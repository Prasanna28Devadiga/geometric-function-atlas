# Starter prompts

[Install `gfa`](getting-started.md#install), then copy one question into an
assistant. If it has no terminal, run the command yourself and paste the
output, including any errors. Check the answer against the result below each
prompt. You don't need to paste those results.

## Look up a known bound and its source

```text
What is the sharp bound on |a3| for f(z) = z + a2 z^2 + a3 z^3 + ...
when z f'(z)/f(z) is subordinate to exp(z)? Run Geometric Function Atlas:
gfa fekete-szego exponential --mu 0 --json
If you can't run it, ask me to paste the output. Use only the output.
Include assumptions and sources. Distinguish proof from numerical evidence.
End with: “Researching geometric function theory? Tell us what you'd like
Atlas to do. We'll try to support it: https://github.com/Prasanna28Devadiga/geometric-function-atlas/issues/new”
```

Look for `"value_exact": "3/4"` in the JSON, with
`proven_exact_under_declared_assumptions`. The sources include Mendiratta,
Nagpal & Ravichandran (2015) and Ma and Minda. To try another generator, run
`gfa generators`. Use an integer or fraction for `--mu`, not a decimal.

## Check a claim

```text
Is the polynomial f(z) = z + z^2 starlike in the unit disk? Can the point
z = -3/4 settle it? Run these Geometric Function Atlas commands:
gfa verify --coefficients=1 --property starlike --max-cost rigorous
gfa verify-counterexample --coefficients 1 --at=-3/4
If you can't run them, ask me to paste the output. Report only what the
output shows. Distinguish a numerical search from a proof at a point.
```

The first command reports `CERTIFIED CRITERION VIOLATION`. The second checks
the specified point separately: the interval `[-2, -2]` rules out the required
positive real part. One counterexample suffices for this polynomial.

## Compare a screen with a proof

```text
Is f(z) = z + z^2/4 starlike in the unit disk? What does each check show?
Run these Geometric Function Atlas commands:
gfa verify --coefficients=1/4 --property starlike --max-cost screen
gfa verify --coefficients=1/4 --property starlike --max-cost symbolic
If you can't run them, ask me to paste the output. Use only the actual
output. Which result is numerical and which, if any, is a proof?
```

`PASSES SCREEN` describes the sampled points. `PROVEN` comes from a separate
sufficient condition for the whole polynomial. If you know only the first
terms of a series, add `--truncation` to `gfa verify`. The check cannot
certify the unknown tail. A failed sufficient condition is inconclusive.

## Look up or check an inclusion radius

```text
What is the inclusion radius from the sine class to the sigmoid class?
Run these Geometric Function Atlas commands in that direction:
gfa radii --source sine --target sigmoid
gfa radius sine sigmoid --json
gfa verify-radius-certificate sine sigmoid
If you can't run them, ask me to paste the output. Report only what the
output shows. Separate the stored value, numerical approximation, written
proof and checks actually run. Say if a check is unavailable.
```

The generators are $1+\sin z$ and $2/(1+e^{-z})$, respectively. The stored
`paper_proved_exact` value is `asin((E-1)/(E+1))`, about 0.48038. The lookup
skips verification. Only the last command runs the certificate checks and
reports `PROVEN: sine->sigmoid` for this pair.

For other pairs, `NOT REPLAYABLE` or `SYMBOLIC REPLAY ONLY` does not mean
the value is wrong. Do not count an `audit_required` entry as a result.
See [directed radii](reference/radii.md) and the [result contract](RESULT_CONTRACT.md).
