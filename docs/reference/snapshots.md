# Registry snapshots

Verify, install, and query an immutable caller-supplied registry snapshot. Snapshot
integrity authenticates the bytes and schema; it does not certify every stored
mathematical claim.

## Command line

The examples use the grouped CLI. Run `gfa registry --help` to list its
commands or `gfa registry papers --help` to see the paper filters.
With the published 0.7.0 wheel, omit `registry`. For example, use `gfa stats`
instead of `gfa registry stats` with the same flags. The grouped CLI accepts
the old names and prints the new spelling on stderr.

## Obtain and check a snapshot

The package does not include the registry database, and no canonical snapshot URL is bundled.
Use a local SQLite file or a user-supplied HTTPS database and matching manifest.
The manifest can record the HTTPS address in `source_url`.
Use `gfa artifact-snapshot info` for the separate
[scientific artifacts](citations-and-artifacts.md) that ship with the package.

Run these examples in a directory containing `atlas.sqlite` and
`atlas.manifest.json`. Choose an unused destination for the installed copy.

```bash
gfa registry snapshot info atlas.sqlite --manifest atlas.manifest.json --json
gfa registry snapshot verify atlas.sqlite --manifest atlas.manifest.json --json
gfa registry snapshot install atlas.sqlite installed.sqlite --manifest atlas.manifest.json --json
```

For a download, replace the first `atlas.sqlite` argument of `snapshot install`
with the HTTPS address from your data provider. Installation checks the hash,
required tables, row counts and SQLite integrity before installing the file.

## Query the database

Use `--snapshot` for the original database or the installed copy. Passing
`--manifest` checks the file against that manifest on each open. Use the
family key, paper ID and legacy function name from your dataset in place of
`sine`, `1` and `legacy-sine`.

You can search families, inspect evidence and runs, filter papers, or look
up legacy records, tags and relationships. To search only families and limit
the results to five, add `--kind family --limit 5` to `gfa registry search`.

```bash
gfa registry stats --snapshot atlas.sqlite --manifest atlas.manifest.json --json
gfa registry search sine --snapshot atlas.sqlite --manifest atlas.manifest.json
gfa registry search sine --kind family --limit 5 --snapshot installed.sqlite
gfa registry families --snapshot atlas.sqlite --limit 5
gfa registry family sine --snapshot atlas.sqlite
gfa registry facts sine --snapshot atlas.sqlite
gfa registry evidence sine --snapshot atlas.sqlite
gfa registry runs sine --snapshot atlas.sqlite
gfa registry papers --query sine --snapshot atlas.sqlite --json
gfa registry paper 1 --snapshot atlas.sqlite
gfa registry paper-facets --snapshot atlas.sqlite --json
gfa registry applications --snapshot atlas.sqlite
gfa registry counterexamples sine --snapshot atlas.sqlite
gfa registry aliases --snapshot atlas.sqlite
gfa registry normalize-class "Sine class" --snapshot atlas.sqlite
gfa registry hierarchy convex --snapshot atlas.sqlite
gfa registry functions --snapshot atlas.sqlite --tag image_processing --json
gfa registry tags --snapshot atlas.sqlite --category application --json
```

To filter papers by DOI or other citation text, use `gfa registry papers --citation TEXT --snapshot atlas.sqlite`.
For a legacy record, use `gfa registry function legacy-sine --snapshot atlas.sqlite --json`.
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
