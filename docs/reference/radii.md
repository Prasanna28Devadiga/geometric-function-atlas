# Directed radii

Browse immutable directed-radius records, inspect provenance, recompute supported
values, and replay or audit the evidence attached to a released row.

## Released radius data

The released dataset covers **28 catalog keys**: 756 possible non-diagonal
key directions, 702 stored records, and 54 missing key pairs. These are
alias-inclusive counts, not counts of distinct mathematical classes or
independent radius problems. In particular, `janowski_A0_B-1` and `order_0.5`
both define the exact same generator $1/(1-z)$; their two directed records
between each other are identity/containment rows, not distinct-class radius
problems. The 54 missing key pairs are all incoming directions to the
`nephroid` and `three_leaf` targets from other keys.

Identifying only that proven alias (without filling any missing rows) gives
27 distinct generator expressions, 702 original records mapping to 651
canonical ordered cells: one diagonal identity cell and 650 distinct
non-diagonal directed cells. Of those 650, 133 are stored trivial-containment
rows and 517 are nontrivial under the discovery input's `trivial == false`
predicate. This quotient is an **audit view**, not a replacement for the
released snapshot or a certification of those 517 radii. The package APIs
continue to expose the original keys, directions, statuses, and provenance.

Direction matters. For example,
`sine→sigmoid` has the exact value $\arcsin((e-1)/(e+1))$ with a local
certificate, while `sigmoid→sine` has radius $1$ by full containment.

The `radius_atlas.py` example exports all rows and columns as JSON and SVG for
data inspection. It is a view of the stored records, not a substitute for the
proof of any individual radius.

## Written proofs and local checks

The `2026.09.27-paper-review` snapshot labels 19 directed radii
`paper_proved_exact` on the basis of written manuscript theorems. The
published 0.4.0 snapshot remains unchanged.

- Eight directions have bundled replay certificates.
- Two reciprocal directions have local checks of symbolic identities, not
  the written global-containment arguments. They report `symbolic_replay_only`,
  `certified: false` and `global_containment_check: not_mechanized`.
- The other nine written proofs do not support local replay.

Six axis contacts have numerical recognition, not a global containment or
sharpness certificate. The full catalog has 39 keys for 38 distinct formulas.
The stored grid uses only 28 source and 26 target keys. Of the 650 distinct
non-diagonal questions, 557 are eligible closed-form-consistent questions.
Twelve raw records remain `audit_required` consistency failures, or 11 in the
canonical off-diagonal view. Neither count is a proof tally.

## Look up a radius and check the certificate

```python
from geometric_function_atlas import (
    audit_radius,
    identify_radius,
    list_radii,
    radius,
    recompute_radius,
    replay_radius_certificate,
    verify_radius_attainment,
    verify_radius_certificate,
)

rows = list_radii(status="audit_required")
record = radius("sine", "sigmoid")
assert record.direction == "sine->sigmoid"
assert replay_radius_certificate(record).certified is True
assert verify_radius_certificate("sine", "sigmoid").certified is True
assert recompute_radius("sine", "sigmoid").certified is True
assert identify_radius("asin((E-1)/(E+1)") == ()  # malformed input is not a match
assert audit_radius("sine", "sigmoid")["attainment_verified"] is True
assert verify_radius_attainment("sine", "sigmoid").certified is True
```

```bash
gfa radii --status audit_required --json
gfa radius sine sigmoid --json
gfa radius-recompute sine sigmoid --json
gfa radius-identify --value 'asin((E-1)/(E+1))' --json
gfa radius-audit sine sigmoid --json
gfa radius-attainment sine sigmoid --json
gfa verify-radius-certificate sine sigmoid --json
```

The radius certificate replay checks the declared branch, containment,
contact/attainment evidence, exact candidate, and bounded symbolic steps. The
closed replay JSON contract is `schema/radius-replay.schema.json`, not the
generic `result.schema.json`; see [the exact validator call](../RESULT_CONTRACT.md#failure-states-and-cli-exit-codes).
Eight historical lanes report `global_containment_check: bounded_chain_replayed`
for their bounded checks (not a fully formalized global theorem); other routes
report `not_mechanized`. A stored decimal or a candidate expression does not
prove global sharpness. An unchanged snapshot row without a bundled replay route
is reported as `not_replayable` (`unsupported`, exit code 3) and keeps its own
evidence status; a malformed record, a certificate removed from a reviewed
lane, or any other record that is not its unchanged trusted snapshot row is
`corrupt_artifact`.

::: geometric_function_atlas.radii
    options:
      members_order: source
      show_root_heading: true
      show_source: false
