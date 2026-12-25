# Counterexamples

Search for a candidate violation and rigorously re-check a supplied witness.
Certification applies to the declared function, property, point, and assumptions.

## Check a starlikeness witness

```python
from geometric_function_atlas import find_counterexample, verify_counterexample

# Rigorously re-check the website's witness z = -3/4 for f(z) = z + z^2.
check = verify_counterexample([1.0], point=(-0.75, 0.0), property="starlike")
assert check.certified is True
print(check.to_dict())

# Grid search locates a candidate violation, interval arithmetic certifies it.
search = find_counterexample([1.0], property="starlike")
assert search.certified is True
```

The search tests points numerically. A point becomes a certified witness
only when the separate interval check succeeds. Failure to find such a
point does not prove starlikeness. See [verification](verification.md) for
other properties and for Taylor series with unknown tails.

::: geometric_function_atlas.counterexamples
    options:
      members_order: source
      show_root_heading: true
      show_source: false
