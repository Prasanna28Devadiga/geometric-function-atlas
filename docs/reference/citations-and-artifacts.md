# Citations and baked artifacts

Export citation records and inspect or replay the package's immutable scientific
artifacts. Artifact verification and literature novelty are separate questions.

## Format a citation

Supply bibliographic fields directly. This example shows the syntax, not a
lookup in the [registry database](snapshots.md).

```bash
gfa citation --key example --title "Example paper" --year 2024 --author "A. Author"
```

## Versioned scientific artifacts

The website's proof, bounds, expansion, open-problem, reconciliation, and
reference records are shipped as a checksummed read-only package snapshot.
These are lookups or bounded certificate replays; they do not turn a numerical
screen into a proof, an enclosure into a sharp result, or a literature
no-match into a novelty claim.

```python
from geometric_function_atlas import (
    coefficient_bound,
    expansion,
    get_proof,
    list_proofs,
    open_problems,
    reconciliation,
    snapshot_info,
    snapshot_verify,
    verify_certificate,
)

artifact = snapshot_info()
assert artifact["artifact_version"]
assert snapshot_verify()["checks"]["success"] is True
assert expansion("starlike")["class_key"] == "starlike"
assert coefficient_bound("starlike")["count"] > 0
assert list_proofs()["count"] > 0
assert get_proof("starlike__fekete_szego_mu1")["name"]
assert open_problems("enclosure")["counts"]["enclosures"] == 12
assert reconciliation()["total"] > 0
assert verify_certificate("starlike__fekete_szego_mu1")["matched"] is True
```

The following commands inspect the bundled data. With the published 0.7.0
wheel, use `gfa artifact-classes --json` instead of `gfa class catalog --json`.

```bash
gfa artifact-snapshot info --json
gfa artifact-snapshot verify --json
gfa class catalog --json
gfa class starlike --json
gfa expansion starlike --json
gfa coefficient-bound starlike --json
gfa proofs --search fekete --json
gfa proof starlike__fekete_szego_mu1 --json
gfa open-problems --kind enclosure --json
gfa reconciliation --json
gfa references --json
gfa verify-certificate starlike__fekete_szego_mu1 --json
gfa verify-certificate booth_0.3__fekete_szego_mu0.25 --json
gfa coefficient-table hankel3_1 --json
gfa coefficient-table a3 --json
gfa coefficient-table a2a3 --json
```

::: geometric_function_atlas.citation
    options:
      members_order: source
      show_root_heading: true
      show_source: false

::: geometric_function_atlas.artifacts
    options:
      members_order: source
      show_root_heading: true
      show_source: false
