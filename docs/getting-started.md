# Getting started

How large can $|a_3|$ be in the exponential Ma–Minda class? Use `gfa` to
find the sharp bound, then change the quantity you want to bound.

## Install

Choose one installer. Both use uv to supply Python and install the
published v0.7.0 wheel. You don't need Python beforehand.

On macOS or Linux, open a terminal:

```bash
curl --proto '=https' --tlsv1.2 -LsSf https://raw.githubusercontent.com/Prasanna28Devadiga/geometric-function-atlas/main/scripts/install.sh | sh
```

On Windows, open PowerShell:

```powershell
irm https://raw.githubusercontent.com/Prasanna28Devadiga/geometric-function-atlas/main/scripts/install.ps1 | iex
```

When you see `GFA is ready.`, open a new terminal and run `gfa --version`.
If you already use Python, you can [install in a virtual environment](reference/generators-and-coefficients.md#use-the-python-api) instead.

For help with installation, paste this into an assistant:

> Can you help me install Geometric Function Atlas? Ask which system I use,
> then walk me through <https://prasanna28devadiga.github.io/geometric-function-atlas/getting-started/#install>
> one step at a time. Wait for my output before saying a step worked.

## Understand the example

Consider the normalized analytic functions

$$
f(z)=z+a_2z^2+a_3z^3+\cdots
$$

for which $zf'(z)/f(z)$ is subordinate to $\phi(z)=e^z$ in the unit disk.
The numbers $a_2,a_3,\ldots$ are coefficients of functions in the class,
not the coefficients of the generator $\phi$.

## Compute one bound

The Fekete–Szegő command bounds $|a_3-\mu a_2^2|$. Set $\mu=0$ to isolate $|a_3|$:

```bash
gfa fekete-szego exponential --mu 0
```

`value_exact: 3/4` means $|a_3|\leq 3/4$ for every function in the class
under the declared assumptions. Append `--json` to see the assumptions,
sources and checks. This is an exact bound, not a numerical estimate.

## Change one input

Keep the class and set $\mu=1/2$. Use a fraction, not a decimal:

```bash
gfa fekete-szego exponential --mu 1/2
```

Now `value_exact: 1/2` gives

$$
\left|a_3-\frac12a_2^2\right|\leq\frac12.
$$

## Continue

For an optional tour, run:

```bash
gfa walkthrough
```

[Ask an assistant a research question](starter-prompts.md), follow a
[worked investigation](workflows/README.md) or look up a
[command and its Python equivalent](reference/commands.md).
