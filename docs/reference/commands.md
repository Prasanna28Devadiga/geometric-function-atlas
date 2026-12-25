# Command reference

Run `gfa --help` to list the commands in your installation. Append `--help`
to a command for its arguments, for example `gfa radius --help`.
`geometric-function-atlas` and `python -m geometric_function_atlas` also work
in place of `gfa`.

For a machine-readable result, append `--json` where available. The walkthrough
prints a tour. Plot and image export commands write files. See the
[result contract](../RESULT_CONTRACT.md) for evidence labels and exit codes.

## Which spelling should I use?

Run `gfa radius --help`. If it lists `verify`, use the grouped commands in
this checkout. The published **0.7.0** wheel from the installers uses the
spellings in the **Published 0.7.0** column. For example, use
`gfa verify-radius-certificate sine sigmoid` instead of
`gfa radius verify sine sigmoid`. Both builds may report the same version.

The grouped CLI still accepts the earlier names. For renamed commands it
prints a notice on stderr without changing the result on stdout or the exit code. Direct
lookups such as `gfa radius sine sigmoid` and `gfa class sine` work in both.

The tables pair each command with its Python entry point. Import functions
from `geometric_function_atlas` unless a table names another module.

## Generators and coefficients

```bash
gfa walkthrough
gfa generators
gfa coefficients sine --order 5
gfa fekete-szego exponential --mu 1/2
```

| Command | Operation | Python |
| --- | --- | --- |
| `gfa walkthrough` | Run a guided example | CLI only |
| `gfa generators` | List generator keys and formulas | `list_generators()` |
| `gfa coefficients` | Expand a generator in a Taylor series | `generator_series()` |
| `gfa coeffs` | Alias for `coefficients` | `generator_series()` |
| `gfa fekete-szego` | Compute the exact Ma–Minda Fekete–Szegő constant | `fekete_szego()` |
| `gfa fs` | Alias for `fekete-szego` | `fekete_szego()` |
| `gfa sharp-functionals` | List named functionals, weights and exact terms | `list_sharp_functionals()` |
| `gfa sharp-bound` | Compute a candidate maximum and replay attainment | `sharp_coefficient_bound()` |

Use an exact signed integer or fraction for `--mu`, for example `--mu=-1/2`.
The command rejects decimal and scientific notation. A misspelled generator
key can produce a spelling suggestion. See [generator examples](generators-and-coefficients.md)
and [coefficient transforms](coefficient-transforms.md) for Python-only calculations.

The two `sharp-` commands are **unreleased**. Check `gfa --help` for them;
the published 0.7.0 wheel does not include them.

```bash
gfa sharp-functionals
gfa sharp-bound starlike --family convex --functional log_hankel2_1 --claimed 1/33 --json
```

Here `starlike` names the generator and `convex` selects the equation. The
reported member attains `1/33`. The exact replay checks attainment, not global
maximality, so `certified` is `false`. See [supported functionals and assumptions](../workflows/sharp-functionals.md).

## Classes and plots

```bash
gfa class list
gfa class exponential
gfa class check exponential
gfa class member exponential --coefficients "0.25,0.1"
gfa compare exponential cardioid
gfa extremal-coefficients exponential --order 8
```

| Command | Published 0.7.0 | Operation | Python |
| --- | --- | --- | --- |
| `gfa class` | `gfa class` | Read a class and its exact generator coefficients | `class_info()` |
| `gfa class list` | `gfa classes` | List Ma–Minda classes | `list_classes()` |
| `gfa class catalog` | `gfa artifact-classes` | List the bundled class records | `list_artifact_classes()` |
| `gfa class check` | `gfa class-check` | Check normalization and screen admissibility | `class_admissibility()` |
| `gfa class member` | `gfa class-member` | Screen a function for membership | `class_member_screen()` |
| `gfa compare` | `gfa compare` | Screen containment, inner class first | `class_containment_screen()` |
| `gfa extremal-coefficients` | `gfa extremal-coefficients` | Compute exact canonical extremal coefficients | `class_extremal_coefficients()` |
| `gfa plot` | `gfa plot` | Export a domain, coefficient, real-part or phase plot | `write_plot()` |

See [classes and extremals](classes.md) and [plot objects and formats](plotting.md).

## Function verification and counterexamples

The coefficient list starts at $a_2$. These commands test the **whole**
polynomial $z+z^2$. For a prefix with unknown higher terms, use
`gfa verify` with `--truncation` instead.

```bash
gfa verify --coefficients 1 --property starlike --max-cost screen
gfa verify --coefficients 1 --property starlike --max-cost symbolic
gfa verify --coefficients 1 --property starlike --max-cost rigorous
gfa find-counterexample --coefficients 1
gfa verify-counterexample --coefficients 1 --point=-0.75,0
gfa disprove --coefficients 1 --at=-3/4
```

| Command | Operation | Python |
| --- | --- | --- |
| `gfa verify` | Run numerical, symbolic or rigorous checks | `verify_function()` |
| `gfa find-counterexample` | Look for a point and try to certify a violation | `find_counterexample()` |
| `gfa verify-counterexample` | Check a supplied witness point | `verify_counterexample()` |
| `gfa disprove` | Alias for `verify-counterexample` | `verify_counterexample()` |

The last two commands use the same point. `--at` also accepts fractions.
See [verification outcomes](verification.md) and [witnesses](counterexamples.md).

## Directed inclusion radii

The source comes first. A lookup returns a stored record. `verify` runs the
bundled checks, which do not mechanize every step of the written proof.
See [directed radii](radii.md) for examples and the scope of each check.

| Command | Published 0.7.0 | Operation | Python |
| --- | --- | --- | --- |
| `gfa radius` | `gfa radius` | Look up one directed record | `radius()` |
| `gfa radius list` | `gfa radii` | Filter the stored directions by source, target or status | `list_radii()` |
| `gfa radius recompute` | `gfa radius-recompute` | Repeat a supported calculation | `recompute_radius()` |
| `gfa radius identify` | `gfa radius-identify` | Find records by expression or value | `identify_radius()` |
| `gfa radius audit` | `gfa radius-audit` | Inspect evidence without changing status | `audit_radius()` |
| `gfa radius attainment` | `gfa radius-attainment` | Check contact and attainment | `verify_radius_attainment()` |
| `gfa radius verify` | `gfa verify-radius-certificate`, `gfa verify-radius`, `gfa certify` | Run the bundled certificate checks | `verify_radius_certificate()` |

## Citations and bundled records

The [scientific artifacts](citations-and-artifacts.md) ship with the package.
They do not require a registry database.

| Command | Operation | Python |
| --- | --- | --- |
| `gfa citation` | Format a citation as BibTeX, RIS, plain text or LaTeX | `citation_export()` |
| `gfa artifact-snapshot` | Inspect or verify the bundled data with `info` or `verify` | `snapshot_info()`, `snapshot_verify()` |
| `gfa expansion` | Look up a Schur expansion | `expansion()` |
| `gfa coefficient-bound` | Read the bounds for a class | `coefficient_bound()` |
| `gfa coefficient-table` | List `hankel3_1` lower witnesses or sharp `a3` and `a2a3` bounds | `coefficient_table()` |
| `gfa proofs` | List or search certificates | `list_proofs()` |
| `gfa proof` | Read one certificate | `get_proof()` |
| `gfa verify-certificate` | Recheck a supported Schur certificate | `verify_certificate()` |
| `gfa open-problems` | List enclosures and numerical conjectures | `open_problems()` |
| `gfa reconciliation` | Read literature comparisons | `reconciliation()` |
| `gfa references` | Read the method references | `references()` |

## Registry snapshots

Supply a [registry snapshot and manifest](snapshots.md) for these commands.
The query methods below belong to a snapshot opened with `RegistrySnapshot.open()`.

With the published 0.7.0 wheel, omit `registry` and keep the same arguments.

| Command | Published 0.7.0 | Operation | Python |
| --- | --- | --- | --- |
| `gfa registry` | No group | List commands with `--help` | Command group |
| `gfa registry snapshot` | `gfa snapshot` | Choose an action below | Command group |
| `gfa registry snapshot info` | `gfa snapshot info` | Inspect the database | `registry_snapshot_info()` |
| `gfa registry snapshot verify` | `gfa snapshot verify` | Check the database against its manifest | `verify_snapshot()` |
| `gfa registry snapshot install` | `gfa snapshot install` | Verify and install a local file or HTTPS download | `install_snapshot()` |
| `gfa registry stats` | `gfa stats` | Count records | `stats()` |
| `gfa registry search` | `gfa search` | Search families, papers or evidence | `search()` |
| `gfa registry families` | `gfa families` | List function families | `families()` |
| `gfa registry family` | `gfa family` | Inspect one family | `family()` |
| `gfa registry facts` | `gfa facts` | Read family facts | `facts()` |
| `gfa registry evidence` | `gfa evidence` | Inspect evidence for a family | `evidence()` |
| `gfa registry runs` | `gfa runs` | Read verification runs | `runs()` |
| `gfa registry papers` | `gfa papers` | Filter papers by citation, author, topic or other fields | `papers()` |
| `gfa registry paper` | `gfa paper` | Read a paper and its claims | `paper()` |
| `gfa registry paper-facets` | `gfa paper-facets` | Count papers by facet | `paper_facets()` |
| `gfa registry functions` | `gfa functions` | List legacy functions | `legacy_functions()` |
| `gfa registry function` | `gfa function` | Read one legacy function | `function()` |
| `gfa registry tags` | `gfa tags` | List tags and counts | `tags()` |
| `gfa registry applications` | `gfa applications` | Find application associations | `applications()` |
| `gfa registry counterexamples` | `gfa counterexamples` | Read stored witnesses | `counterexamples()` |
| `gfa registry aliases` | `gfa aliases` | Look up aliases | `aliases()` |
| `gfa registry normalize-class` | `gfa normalize-class` | Resolve a class name | `normalize_class()` |
| `gfa registry hierarchy` | `gfa hierarchy` | List property implications | `hierarchy()` |

## Optional labs

Install the [lab extra](labs.md) for these commands. Import their functions
from `geometric_function_atlas.lab`. Use `lab_available()` to check for NumPy.

| Command | Operation | Python |
| --- | --- | --- |
| `gfa image-lab` | Choose an image operation | Command group |
| `gfa image-lab sample` | Write a sample array | `sample_image()` |
| `gfa image-lab transform` | Apply a finite filter | `apply_image_transform()` |
| `gfa image-lab metrics` | Compare a test image with a reference | `image_metrics()` |
| `gfa crypto-lab` | Choose a benchmark operation | Command group |
| `gfa crypto-lab metrics` | Report benchmark metrics | `sbox_metrics()` |
| `gfa crypto-lab construct` | Generate a benchmark sample | `construct_sbox()` |
| `gfa crypto-lab compare` | Show reference comparisons | `compare_sbox()` |
| `gfa crypto-lab structure` | Display diagnostic tables | `sbox_structure()` |
| `gfa crypto-lab leaderboard` | List package or website metrics | `leaderboard()` |
