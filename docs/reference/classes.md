# Classes and extremals

Ma–Minda class admissibility, sampled membership and containment screens, and
exact canonical-extremal coefficients. A screen is not a proof unless the result
carries a separate certificate.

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
