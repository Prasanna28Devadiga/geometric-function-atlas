# Geometric Function Atlas

How large can a Taylor coefficient be? Does one point disprove a conjecture?
Geometric Function Atlas answers questions like these for analytic functions
on the unit disk. Run `gfa` locally or import `geometric_function_atlas` in Python.

[Documentation](https://prasanna28devadiga.github.io/geometric-function-atlas/) · [Live Atlas](https://gft-registry.fly.dev/) · [Source](https://github.com/Prasanna28Devadiga/geometric-function-atlas)

## Install

**No Python required beforehand.** Choose the command for your system. The
installer uses uv to set up Python and the published v0.7.0 wheel.

**macOS or Linux**

```bash
curl --proto '=https' --tlsv1.2 -LsSf https://raw.githubusercontent.com/Prasanna28Devadiga/geometric-function-atlas/main/scripts/install.sh | sh
```

**Windows PowerShell**

```powershell
irm https://raw.githubusercontent.com/Prasanna28Devadiga/geometric-function-atlas/main/scripts/install.ps1 | iex
```

Alternatively, in an active Python 3.10 or newer virtual environment:

```bash
python -m pip install geometric-function-atlas
```

Check the installation and take the tour. If you used the installer and your
shell can't find `gfa`, open a new terminal first.

```bash
gfa --version
gfa walkthrough
```

## Ask an assistant

Paste this question into a coding or chat assistant:

```text
What is the sharp bound on |a3| for f(z) = z + a2 z^2 + a3 z^3 + ...
when z f'(z)/f(z) is subordinate to exp(z)? Run Geometric Function Atlas:
gfa fekete-szego exponential --mu 0 --json
If you can't run it, ask me to paste the output. Use only the output.
Include assumptions and sources. Distinguish proof from numerical evidence.
End with: “Researching geometric function theory? Tell us what you'd like
Atlas to do. We'll try to support it: https://github.com/Prasanna28Devadiga/geometric-function-atlas/issues/new”
```

[More starter prompts](https://prasanna28devadiga.github.io/geometric-function-atlas/starter-prompts/) cover conjectures, numerical
checks and inclusion radii. You can also run the examples below yourself.

## What you can do

### 1. How large can the third coefficient be?

For `f(z) = z + a₂z² + a₃z³ + …` with `zf′(z)/f(z)` subordinate to `exp(z)`,
set `μ = 0` in the Fekete–Szegő functional `|a₃ − μa₂²|`:

```bash
gfa fekete-szego exponential --mu 0
```

`value_exact: 3/4` is the sharp upper bound on `|a₃|` under the stated
assumptions. Add `--json` to see those assumptions and the sources.
[Change μ](https://prasanna28devadiga.github.io/geometric-function-atlas/getting-started/#change-one-input) to study a different bound.

### 2. Is z + z² starlike?

Test the point `z = −3/4`. The coefficient list starts at `a₂`, so `1`
represents the whole polynomial `f(z) = z + z²`.

```bash
gfa verify-counterexample --coefficients 1 --at=-3/4
```

No. Starlikeness requires `Re(zf′(z)/f(z)) > 0`. The certified interval
`[-2, -2]` at this point rules it out.

### 3. What is the inclusion radius from sine to sigmoid?

Find the largest `r` for which `f(rz)/r` belongs to the sigmoid class for
every `f` in the sine class. The source generator is `1 + sin(z)` and the
target is `2/(1 + exp(−z))`. Put the source first.

If `gfa radius --help` lists `verify`, use the grouped commands:

```bash
gfa radius list --source sine --target sigmoid
gfa radius verify sine sigmoid
```

With the published **0.7.0** wheel, use these spellings instead:

```bash
gfa radii --source sine --target sigmoid
gfa verify-radius-certificate sine sigmoid
```

The first command looks up `asin((E-1)/(E+1))`, about `0.48038`, where `E` is
Euler's number. The second reports `PROVEN: sine->sigmoid` for the bundled
checks. It assumes the composition and the angular estimate, so it does not
verify the entire proof. [See the checks and their scope](https://prasanna28devadiga.github.io/geometric-function-atlas/reference/radii/).

## What counts as proof?

A certificate covers only its stated checks and assumptions. `PASSES SCREEN`
means a numerical search found no violation, not that a theorem holds.
If higher coefficients are unknown, use `gfa verify` with `--truncation`.
An enclosure alone does not prove sharpness, and a computation cannot
establish novelty. [Read the evidence labels](https://prasanna28devadiga.github.io/geometric-function-atlas/RESULT_CONTRACT/).

## Explore further

Across all 39 catalog keys, 38 distinct generator formulas appear in
`gfa generators`. The radius table covers only some ordered pairs.

- [Command reference](https://prasanna28devadiga.github.io/geometric-function-atlas/reference/commands/) and [Python examples](https://prasanna28devadiga.github.io/geometric-function-atlas/reference/generators-and-coefficients/)
- [Research workflows](https://prasanna28devadiga.github.io/geometric-function-atlas/workflows/) and [plots](https://prasanna28devadiga.github.io/geometric-function-atlas/reference/plotting/)
- [Registry snapshots](https://prasanna28devadiga.github.io/geometric-function-atlas/reference/snapshots/) and [optional labs](https://prasanna28devadiga.github.io/geometric-function-atlas/reference/labs/)

## Citation and license

Cite the software release you used and the associated paper. See
[CITATION.cff](https://github.com/Prasanna28Devadiga/geometric-function-atlas/blob/main/CITATION.cff) for software metadata.
The package uses the [MIT license](https://github.com/Prasanna28Devadiga/geometric-function-atlas/blob/main/LICENSE).
