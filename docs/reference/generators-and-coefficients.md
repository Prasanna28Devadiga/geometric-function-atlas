# Generators, coefficients, and sharp functionals

Look up a generator, expand its Taylor series, or compute a coefficient bound.

## Use the Python API

In an active Python 3.10 or newer virtual environment, run
`python -m pip install geometric-function-atlas`. The standalone `gfa`
installer isolates its copy of Python from your own projects.

The built-in catalog has **39 catalog keys, 38 distinct generator formulas**.
`janowski_A0_B-1` and `order_0.5` both equal `1/(1-z)` exactly. Both keys
remain available for historical radius records and source locators. See the
[provenance policy](../PROVENANCE.md#built-in-and-custom-generators).

## Exact generator series

```python
from geometric_function_atlas import generator_series

# phi(z) = 1 + sin(z) = 1 + z - z^3/6 + ...
series = generator_series("sine", order=4)
assert tuple(map(str, series.coefficients)) == (
    "1", "0", "-1/6", "0"
)
print(series.to_dict())
```

Custom normalized generators use preconstructed SymPy expressions; formula
strings are deliberately rejected rather than passed to an eval-based parser:

```python
from geometric_function_atlas import Generator, generator_series, z

custom = Generator(
    key="custom",
    name="Example",
    expression=1 + 2*z + 3*z**2,
    citation="User supplied",
)
print(generator_series(custom, order=2).coefficients)
```

Computations are not restricted to the built-in catalog. Analytic admissibility
of custom input remains an explicit caller assumption, and undeclared free
symbols are rejected. Caller definitions receive a collision-safe canonical
identity of the form `user:<key>:<SHA-256 of exact formula>` in exported
records; reusing a catalog key cannot impersonate the built-in object.

## Exact Fekete–Szegő constants

```python
from geometric_function_atlas import fekete_szego

# Exact sharp constant under the declared Ma–Minda assumptions.
result = fekete_szego("exponential", mu=0)
assert str(result.value) == "3/4"
print(result.to_dict())
```

For normalized $f(z)=z+a_2z^2+\cdots$ with $zf'(z)/f(z)\prec e^z$,
this gives the sharp bound for $|a_3|$. See the
[first calculation](../getting-started.md) to change $\mu$.
For other operations, see the [exact coefficient transforms](coefficient-transforms.md),
[classes and extremals](classes.md) or [command and Python index](commands.md).

## Functionals of a₂, a₃ and a₄ (unreleased)

`list_sharp_functionals()` gives the named polynomials. For example, with
the half-plane generator and the convex equation, compute the modulus of
the logarithmic Hankel determinant and replay the result:

```python
from geometric_function_atlas import sharp_coefficient_bound, validate_sharp_bound_payload

result = sharp_coefficient_bound(
    "starlike", "log_hankel2_1", family="convex", claimed="1/33"
)
assert str(result.value) == "1/33"
assert result.claim.verdict == "equals_computed_maximum"
assert result.certified is False
validate_sharp_bound_payload(result.to_dict())
```

The replay checks the attaining parameters and value exactly. It assumes
the generator is analytic on the open unit disk and does not certify the
global maximum. See [the class equations and proof limits](../workflows/sharp-functionals.md).

::: geometric_function_atlas.catalog
    options:
      members_order: source
      show_root_heading: true
      show_source: false

::: geometric_function_atlas.coefficients
    options:
      members_order: source
      show_root_heading: true
      show_source: false

::: geometric_function_atlas.fekete_szego
    options:
      members_order: source
      show_root_heading: true
      show_source: false

::: geometric_function_atlas.sharp_functionals
    options:
      members_order: source
      show_root_heading: true
      show_source: false
