# Changelog

All notable changes to Geometric Function Atlas are recorded here.

## 0.8.0 — 2026-12-27

### A shorter path from a question to a result

- Start with three worked examples in the README. The full Python API,
  command catalogue, snapshot instructions and lab examples now live in
  the reference documentation.
- Run `gfa --help` to find common calculations first. Related commands now
  share a heading: `gfa radius list` lists directed radii, `gfa class list`
  lists classes, and `gfa registry papers` searches an installed snapshot.
  Use `gfa radius verify sine sigmoid` in place of
  `gfa verify-radius-certificate sine sigmoid`. Direct lookups such as
  `gfa radius sine sigmoid` still work.
- Keep existing scripts. Old command names remain available, and migration
  hints go to standard error so they do not change JSON on standard output.
  Python imports are unchanged.
- Use the four starter prompts to ask about a bound, check a counterexample,
  compare a numerical screen with a proof, or look up an inclusion radius.
  The radius example distinguishes the written proof from the steps the
  software checks. A passing replay does not establish every analytic step.

### Compare a proposed bound and inspect the witness

- `gfa sharp-functionals` lists 13 built-in functionals. For example, run
  `gfa sharp-bound starlike --functional log_hankel2_1 --family convex --claimed 1/33`
  to compare the proposed value with the computed maximum. Atlas reports
  `equals_computed_maximum` and gives the attaining parameters.
- `sharp_coefficient_bound`, `list_sharp_functionals`,
  `validate_sharp_bound_payload`, and the `gfa sharp-bound` and
  `gfa sharp-functionals` commands: exact-arithmetic maxima of rational
  weight-2, -3 and -4 functionals of a2..a4 over starlike, convex,
  bounded-turning and linear subordination classes, with an exactly replayed
  attaining member, comparison with a supplied constant, and a closed
  `sharp-bound.schema.json` record. Maximality rests on a cited theorem and a
  written argument, and `phi` is assumed analytic in the unit disk, so records
  say `certified: false`. Real algebraic B1..B3 only.

## 0.7.0 — 2026-11-09

### Added

- Bounded exact coefficient APIs for convex, linear, mixed-derivative,
  product, and Jackson q-starlike subordinations, reusing the existing real
  rational Schur engine. Interior mixed-derivative and q-difference solutions
  are formal jets, not whole-disk membership certificates.
- Ordinary and inverse logarithmic coefficients through order four, formal
  inverse jets through A5, origin Schippers invariants, and the ordinary
  Schwarzian derivative at the origin (distinct from Schippers sigma4).
- Exact normalized Ruscheweyh, q-Ruscheweyh, Bernardi, integer-parameter
  q-Al-Oboudi, quadratic Euler, and Owa fractional coefficient multipliers,
  with apply/undo modes; bounded normalized Hadamard coefficientwise products
  reject unequal jet lengths rather than padding unknown tails.
- Independent defining-equation, composition, differential, and integral
  regression anchors for the bounded APIs, plus selected literal-source
  coefficient and witness comparisons. A discrepancy concerns the checked
  display or witness, not automatically a paper's universal upper theorem.
- Selected cross-version computational examples for the software paper,
  labelled SELFREPRODUCTION, not independent external mathematical validation.

### Scope and release boundary

- These low-level APIs return exact finite SymPy tuples, not new CLI theorem
  certificates. Their stated order, parameter, and expression-resource limits
  remain enforced. They do not certify omitted tails, global analyticity,
  univalence, preservation, disk norms, sharp bounds, or whole papers.
- Existing artifact snapshots, evidence schemas, and historical release assets
  remain unchanged. Public installers and the frozen PyPI publication manifest
  stay pinned to published 0.6.0 until the new release exists and is verified;
  switching them requires a separately reviewed follow-up.

## 0.6.0 — 2026-09-27

### Added

- A coefficient-bound supplement with versioned, claim-scoped provenance,
  merged proof-gallery results, and independently checked shipped schemas.
- Two additional symbolic-only reciprocal paper-radius replays with a dedicated
  closed JSON contract. Nine deferred lanes and quarantined touches remain
  explicitly unsupported rather than promoted to certificates.

### Fixed

- Convexity verification uses the Alexander criterion rather than a starlikeness
  check. Incomplete coefficient lists and rounded closed-form expansions can no
  longer receive whole-function certificates; outside-unit-disk
  Becker/Nehari violations cannot certify a unit-disk conclusion.
- Canonical verification inputs preserve the exact structural identity of
  preconstructed closed forms, so functions sharing the first 39 coefficients
  but differing in a higher-order term cannot be conflated (#39).
- Coefficient-table H3 literature-sharp rows require theorem and locator
  citations and a published upper-bound qualifier; attained lower-bound rows
  cannot claim a global upper bound (#40).
- Catalog documentation distinguishes 39 supported keys from 38 distinct
  formulas (two keys name the same generator).

### Release boundary

- Public installers remain pinned to the published 0.5.0 wheel until 0.6.0
  GitHub assets and PyPI are live; the 0.5.0 PyPI manifest stays frozen.
  The 0.5.0 release and its immutable artifact snapshots are unchanged.

## 0.5.0 — 2026-09-27

### Added

- A derived, immutable 702-row directed-radius snapshot with 19
  `paper_proved_exact` rows linked to written manuscript proofs. These are
  theorem citations, not 19 machine-replay certificates: only eight reviewed
  lanes have package-owned replay. Six previously unidentified real-axis
  contacts are now numerically recognized; axis recognition is not global
  containment or sharpness evidence.
- A bounded canonical-scope analysis of the 28-source × 26-target raw-key
  grid: 702 stored rows, 650 canonical off-diagonal questions, 557 eligible
  closed-form-consistent questions, and an explicit 1,406-question future
  full-catalog scope. Canonical alias and self-pair exclusions are tracked;
  the grid is not a complete 38-class directed atlas.

### Limitations

- Eleven of the 19 paper-proof lanes have no package-owned machine replay.
  Twelve raw snapshot rows remain `audit_required` consistency failures;
  the canonical off-diagonal scope has 11 after exclusions. No such row is
  promoted to a verified theorem by this release.
- The published 0.4.0 snapshot remains immutable. Default public installers
  continue to target its wheel until 0.5.0 GitHub assets and PyPI are live.

## 0.4.0 — 2026-09-16

### Added

- Caller-defined exact `Generator` objects now flow through class
  admissibility, membership, containment, exact extremal coefficients, and all
  plot writers. Exported records and plot metadata use a collision-safe
  `user:<key>:<SHA-256 of exact formula>` identity while preserving the full
  formula and caller citation; built-in identities are unchanged. The new
  `custom_class.py` workflow demonstrates the complete path at exact
  starlikeness order `1/4`.
- Deterministic collaborator-bundle manifests record the package/source
  identity, entry point, canonical parameters, artifact sizes, and SHA-256
  digests. Verification is fail-closed for traversal, symlink, size, count,
  missing-file, and mutation errors and never executes the recorded entry
  point or upgrades a mathematical claim.
- A directed-radius atlas workflow exports all 28 classes, the 702 stored
  records, every absent directed pair, evidence labels, and local replayability
  as deterministic JSON and SVG. The fixed thirty-recipe research catalogue
  distinguishes replayable routes from explicitly bounded new-engine
  ABSTAINs.
- Source-linked research workflows with exact coefficients, explanatory SVGs,
  and changed-input examples, including a recent fifth-coefficient bound audit.
- Named-generator plots select their object explicitly: `phi` (the generator,
  constant term 1), `z*phi` (the normalized truncation, the legacy default), or
  `f_phi` (the canonical Ma–Minda extremal `z exp(int_0^z (phi-1)/t dt)`,
  computed exactly via `class_extremal_coefficients`). Python writers accept
  `object=`, the CLI accepts `--object`, and result metadata plus SVG/TikZ
  labels name the selected object and its truncation. `--coefficients` still
  means a normalized polynomial, reports `normalized_polynomial` in result
  metadata, and is rejected together with `--object`.

### Fixed

- `class_extremal_coefficients` (and `gfa extremal-coefficients`) no longer
  coerces exact algebraic or transcendental coefficients through `Rational`
  and no longer fails for `limacon_0.707`, `parabolic`, and `rational_kr`; all
  39 catalog generators return exact, float-free coefficients at order 4.
- Radius certificate replay separates unavailability from damage: an unchanged
  snapshot row without a bundled replay certificate is `not_replayable` with
  the `unsupported` failure state (exit code 3) and keeps its own evidence
  status, while `corrupt_artifact` (exit code 6) is reserved for malformed
  records and for any record that is not its unchanged trusted snapshot row,
  including a certificate removed from a reviewed lane. Ordinary CLI mode now
  prints one concise explanation plus a `--json` pointer instead of exiting
  silently.
- Schur reconstruction now includes the accepted fifth parameter and expands
  the rational Schwarz function to the requested member order. Previously a
  four-coefficient hand expansion silently omitted the fifth parameter and
  zero-padded nonzero higher-order tails for shorter parameter lists. Exact
  monomial anchors and direct rational-recursion regressions guard both cases.
- Include executable research examples in source distributions, with an archive
  contents gate to prevent shipping documentation without its replay scripts.

## 0.3.0 — 2026-09-12

### Added

- Short command aliases: `gfa coeffs`, `gfa fs`, `gfa disprove`, and
  `gfa certify` stand for `coefficients`, `fekete-szego`,
  `verify-counterexample`, and `verify-radius-certificate`.
- Misspelled generator keys earn a `did you mean ...?` suggestion, and
  witness points accept fraction syntax via `--at`
  (`gfa disprove --coefficients 1 --at=-3/4`).

### Changed

- Without `--json`, the `coefficients` and `fekete-szego` commands print a
  short human summary (the value plus its evidence label) instead of the full
  result envelope, and point to `--json` for the complete versioned record.
  `--json` output is unchanged.
- Installation is now the first action on the repository and future PyPI page,
  with one command per platform, a guided web installer, and no prerequisite
  Python setup.
- The supported installers now show four visible setup stages, bootstrap a
  managed Python explicitly, avoid pipe-to-shell execution, use unique temporary
  files, preserve failures through cleanup, and direct users to `gfa walkthrough`.
- PyPI project links now lead first to the live Atlas and guided installer while
  retaining direct source and issue links.

## 0.2.1 — 2026-09-03

### Added

- `gfa walkthrough`, a short first-run path through the generator catalog, an
  exact expansion, a Fekete–Szegő calculation, and a reviewed directed-radius
  certificate replay.

### Changed

- The walkthrough defines its notation and prints the mathematical scope,
  assumptions, evidence level, and novelty boundary instead of exposing the
  package's internal result envelope.

## 0.2.0 — 2026-08-11

### Added

- Tiered function verification (`screen` / `symbolic` / `rigorous`) for
  normalized functions from coefficients or preconstructed SymPy closed
  forms, with explicit epistemic labels that never present a numerical
  screen as a proof.
- Ma–Minda class operations: admissibility checks, membership screens,
  containment screens, and exact extremal coefficients. Screens are labelled
  as screens unless a certified theorem is attached.
- Counterexample witness search: grid search locates a candidate violation
  and interval arithmetic certifies the final point.
- Website plot reproduction as dependency-free SVG: conformal domain grids,
  coefficient magnitudes, real-part heatmaps, and phase portraits.
- Optional application labs behind the `lab` extra: Cryptography Lab S-box
  construction and benchmark metrics with deterministic AES and identity
  anchors, and Image Lab quality metrics and convolution transforms on
  deterministic generated arrays. Crypto outputs are benchmark metrics,
  never security claims; image outputs are empirical.
- `lab` extra and CI coverage for the optional labs.
- Python 3.10-compatible typing in the snapshot module and neutral-install
  checks for the public CLI.
- Certificate replay records that distinguish artifact lookup, candidate
  attainment, upper-bound consistency/certification, and independently proven
  sharpness. Non-sharp source records remain `certified_enclosure`.
- Citation-aware paper facets (`journal`, `doi`, `citation`) and optional
  acquisition URLs preserved in snapshot manifests.
- Bounded directed-radius recompute, identification, audit, and attainment CLI
  commands; Image Lab convolution now uses the website's reflected boundary
  indexing rather than edge replication.
- Valid 3x3, 5x5, and 7x7 image-lab tap handling and XML-valid SVG metadata.
- Correct signed Walsh LAT output, an immutable 435-row website crypto metric
  snapshot, exact website Image Lab boundary/luminance-SSIM semantics, and
  direct package-to-website lab regression probes.

## 0.1.1 — 2026-08-10

Contract-integrity repair release.

### Fixed

- The shipped Draft 2020-12 result schema now couples exact-result evidence,
  computational, verification, and failure states as strictly as the Python
  validator.
- The public counterexample API rejects strings, bytes, mappings, sets, and
  other non-sequence coefficient containers instead of coercing them.

## 0.1.0 — 2026-08-10

First software release.

### Included

- Exact Taylor coefficients for the built-in Ma–Minda generator catalog.
- Exact Ma–Minda Fekete–Szegő constants under declared assumptions.
- Certified interval re-evaluation of supplied starlikeness, Becker, and Nehari
  witnesses without claiming global counterexample discovery.
- Human-readable `gfa` commands with optional versioned JSON output.
- Closed result, verification, provenance, and failure contracts.
- Python-free installation through `uv` on macOS, Linux, and Windows.
- Distribution, clean-install, managed-Python, Linux, and Windows release gates.

### Scope

This release does not include registry search, radius-certificate replay,
mutable registry data, literature novelty decisions, or PyPI publication.
Plots, the application labs, and the remaining website capabilities were
added after this release.
