# Registry snapshots

Verify, install, and query an immutable caller-supplied registry snapshot. Snapshot
integrity authenticates the bytes and schema; it does not certify every stored
mathematical claim.

## Obtain and check a snapshot

The package does not include the mutable registry database, and no canonical snapshot URL is bundled.
Use a local SQLite file or a user-supplied HTTPS database and matching manifest.
The manifest can record the HTTPS address in `source_url`. The
[scientific artifacts](citations-and-artifacts.md) that ship with the package
are separate.

Run these examples in a directory containing `atlas.sqlite` and
`atlas.manifest.json`. Choose an unused destination for the installed copy.

```bash
gfa snapshot info atlas.sqlite --manifest atlas.manifest.json --json
gfa snapshot verify atlas.sqlite --manifest atlas.manifest.json --json
gfa snapshot install atlas.sqlite installed.sqlite --manifest atlas.manifest.json --json
```

For a download, replace the first `atlas.sqlite` argument of `snapshot install`
with the HTTPS address from your data provider. Installation checks the hash,
required tables, row counts and SQLite integrity before installing the file.

## Query the database

Use `--snapshot` for the database path. Passing `--manifest` checks the file
against that manifest on each open. Use the family key, paper ID and legacy
function name from your dataset in place of `sine`, `1` and `legacy-sine`.

```bash
gfa stats --snapshot atlas.sqlite --manifest atlas.manifest.json --json
gfa search sine --snapshot atlas.sqlite --manifest atlas.manifest.json
gfa families --snapshot atlas.sqlite --limit 5
gfa family sine --snapshot atlas.sqlite
gfa facts sine --snapshot atlas.sqlite
gfa evidence sine --snapshot atlas.sqlite
gfa runs sine --snapshot atlas.sqlite
gfa papers --query sine --snapshot atlas.sqlite
gfa paper 1 --snapshot atlas.sqlite
gfa paper-facets --snapshot atlas.sqlite --json
gfa applications --snapshot atlas.sqlite
gfa counterexamples sine --snapshot atlas.sqlite
gfa aliases --snapshot atlas.sqlite
gfa normalize-class "Sine class" --snapshot atlas.sqlite
gfa hierarchy convex --snapshot atlas.sqlite
gfa functions --snapshot atlas.sqlite --tag image_processing --json
gfa tags --snapshot atlas.sqlite --category application --json
```

To filter papers by DOI or other citation text, use `gfa papers --citation TEXT --snapshot atlas.sqlite`.
For a legacy record, use `gfa function legacy-sine --snapshot atlas.sqlite --json`.
The [command reference](commands.md#registry-snapshots) lists the Python method
for every query. To run several queries in one read-only connection:

```python
from geometric_function_atlas import RegistrySnapshot

with RegistrySnapshot.open("atlas.sqlite", manifest="atlas.manifest.json") as snapshot:
    print(snapshot.stats())
    print(snapshot.papers(query="sine"))
```

Facts, evidence and verification runs describe the selected dataset.
An application tag records an association in the literature or keywords,
not evidence of effectiveness. See [snapshot provenance](../PROVENANCE.md#registry-snapshots).

::: geometric_function_atlas.snapshot
    options:
      members_order: source
      show_root_heading: true
      show_source: false
