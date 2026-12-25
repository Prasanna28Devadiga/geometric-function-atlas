# Classes and extremals

Ma–Minda class admissibility, sampled membership and containment screens, and
exact canonical-extremal coefficients. A screen is not a proof unless the result
carries a separate certificate.

## Command line

Use `gfa class NAME` for the stored generator and its exact coefficients.
`list` shows the built-in classes and formulas. `catalog` returns the full
bundled records, including the data used by the [paper examples](../workflows/em_paper.md).

The examples use the grouped CLI. With the published 0.7.0 wheel, use
`classes`, `class-check`, `class-member` and `artifact-classes` for `class list`,
`class check`, `class member` and `class catalog`, respectively. The direct
lookup has not changed. The [command reference](commands.md#classes-and-plots)
lists both spellings side by side.

```bash
gfa class list
gfa class exponential
gfa class check exponential
gfa class member exponential --coefficients 1/4,0.1
gfa class catalog --json
```

`check` tests normalization and screens admissibility. `member` screens a function
whose coefficients start at $a_2$. Use `gfa class --help` to see the options.

## Screen a class and compute coefficients

```python
from geometric_function_atlas import (
    Generator,
    class_admissibility,
    class_containment_screen,
    class_extremal_coefficients,
    class_member_screen,
    list_classes,
    z,
)

list_classes()                    # all 39 catalog keys
class_admissibility("exponential")  # exact phi(0)=1, phi'(0)>0 + region screens

# Screen f(z) = z + 0.25 z^2 + 0.1 z^3 for membership in S*(exp(z)).
member = class_member_screen("exponential", [0.25, 0.1])
assert member.member is True

# Screen phi_inner(D) subset phi_outer(D).
contained = class_containment_screen("exponential", "cardioid")

# Exact extremal coefficients from the class definition.
coeffs = class_extremal_coefficients("exponential", order=8)

# The same APIs also accept a custom generator.
custom = Generator(
    key="custom", name="Example", expression=1 + 2*z + 3*z**2, citation="User supplied",
)
custom_admissibility = class_admissibility(custom)
custom_coeffs = class_extremal_coefficients(custom, order=8)
```

See [the custom class workflow](../workflows/custom_class.md) for an
end-to-end caller-defined class with exact coefficient bounds, explicitly
labeled screens, and separate `phi`, `z*phi`, and `f_phi` exports.

::: geometric_function_atlas.classes
    options:
      members_order: source
      show_root_heading: true
      show_source: false
