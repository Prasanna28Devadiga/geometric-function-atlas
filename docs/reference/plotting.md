# Plotting

Create explicit plot objects for a generator, $z\phi$, or the canonical extremal
and export coefficient, domain, real-part, or phase visualizations. Finite plots
remain visual evidence, not proofs of a full image domain. Run the examples in
an empty directory so the output files have new names.

## Choose the object

Four plot kinds reproduce the website's plots as dependency-free SVG:
`domain` (conformal grid image), `coefficients` (coefficient magnitudes),
`real-part` (heatmap of Re f), and `phase` (phase portrait).

A named generator can be plotted as three genuinely different objects, chosen
with `object=` in Python or `--object` on the command line:

- `phi` — the generator itself, `phi(z) = 1 + B_1 z + B_2 z^2 + ...`. Its
  constant term is 1 and its linear coefficient is `B_1` (not necessarily 1),
  so it is **not** a normalized `z + ...` polynomial.
- `z*phi` — the normalized truncation `z*phi(z) = z + B_1 z^2 + ...`, the
  legacy default when no object is selected.
- `f_phi` — the canonical Ma–Minda extremal
  `f_phi(z) = z exp(integral_0^z (phi(t) - 1)/t dt) = z + a_2 z^2 + ...`,
  computed with `class_extremal_coefficients()` and kept exact until the
  plotting conversion boundary.

```python
from geometric_function_atlas import write_plot

write_plot("domain", "exponential-domain.svg", generator="exponential")
write_plot("domain", "exponential-phi.svg", generator="exponential", object="phi")
write_plot("domain", "exponential-fphi.svg", generator="exponential", object="f_phi")
```

The same selection on the command line (quote `z*phi` so the shell does not
expand the `*`):

```bash
gfa plot domain exponential --object phi --output phi-domain.svg
gfa plot domain exponential --object 'z*phi' --output zphi-domain.svg
gfa plot domain exponential --object f_phi --output fphi-domain.svg
```

`--coefficients` continues to mean the normalized polynomial
`f(z) = z + a2 z^2 + ...`; it is rejected together with `--object` rather than
silently reinterpreted. Results label this input as `normalized_polynomial`;
that metadata value is not a fourth `--object` choice. Unknown object names are
rejected and list the three accepted spellings.

Every plot is a **sampled finite-truncation visualization** of the selected
object at a fixed Taylor order (further capped at order 24 for `f_phi`). It is
not a proof, not the full image domain, and not a certificate of class
membership; the `real-part` and `phase` outputs are numerical screens only.

## Reproduce the images

The default format is SVG. The domain PNG and domain TikZ exports use the
file extension.

```bash
gfa plot sine --order 12 --output sine-domain.svg
gfa plot --coefficients 1,-0.25 --output polynomial.svg
gfa plot domain exponential --output domain.svg
gfa plot phase exponential --output phase.svg
gfa plot domain exponential --output domain.png
gfa plot domain exponential --output domain.tikz
```

The first two commands produce these images:

![Sine conformal-domain visualization](../assets/sine-domain.svg)

![Supplied-polynomial visualization](../assets/polynomial.svg)

::: geometric_function_atlas.plotting
    options:
      members_order: source
      show_root_heading: true
      show_source: false
