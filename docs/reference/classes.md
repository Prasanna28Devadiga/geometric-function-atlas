# Classes and extremals

Ma–Minda class admissibility, sampled membership and containment screens, and
exact canonical-extremal coefficients. A screen is not a proof unless the result
carries a separate certificate.

## Command line

Use `gfa class NAME` for the stored generator and its exact coefficients.
`list` shows the built-in classes and formulas. `catalog` returns the full
bundled records, including the data used by the [paper examples](../workflows/em_paper.md).

```bash
gfa class list
gfa class exponential
gfa class check exponential
gfa class member exponential --coefficients 1/4,0.1
gfa class catalog --json
```

`check` tests the generator's admissibility. `member` screens a function
whose coefficients start at $a_2$. Use `gfa class --help` to see the options.

If your installation predates the grouped commands, use `classes`,
`class-check`, `class-member`, and `artifact-classes` for `list`, `check`,
`member`, and `catalog`, respectively. These names still work and print the
new spelling on stderr. The direct lookup has not changed.

::: geometric_function_atlas.classes
    options:
      members_order: source
      show_root_heading: true
      show_source: false
