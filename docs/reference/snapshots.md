# Registry snapshots

Verify, install, and query an immutable caller-supplied registry snapshot. Snapshot
integrity authenticates the bytes and schema; it does not certify every stored
mathematical claim.

## Command line

The package does not include a registry database. Replace `atlas.sqlite` and
`atlas.manifest.json` with the paths to your snapshot and its matching manifest.

```bash
gfa registry snapshot info atlas.sqlite --manifest atlas.manifest.json
gfa registry snapshot verify atlas.sqlite --manifest atlas.manifest.json
gfa registry snapshot install atlas.sqlite local.sqlite --manifest atlas.manifest.json
gfa registry stats --snapshot local.sqlite --manifest atlas.manifest.json
gfa registry search sine --kind family --snapshot local.sqlite --limit 5
gfa registry papers --query sine --snapshot local.sqlite --json
```

`snapshot install` verifies the source before copying it to the destination.
You can also query the original file directly. Use `--snapshot PATH` with
each lookup. Add `--manifest PATH` to check the file against the manifest.

Run `gfa registry --help` to see the commands or `gfa registry papers --help`
to see the paper filters. The lookup commands cover:

- Families: `search`, `families`, `family`, `facts`, `evidence`, `runs`.
- Literature: `papers`, `paper`, `paper-facets`.
- Legacy records: `functions`, `function`, `tags`.
- Relationships: `applications`, `counterexamples`, `aliases`, `normalize-class`, `hierarchy`.

On older installations, omit `registry`. For example, run `gfa stats` instead
of `gfa registry stats` with the same flags. The grouped CLI accepts the old
names and prints the new spelling on stderr. `gfa artifact-snapshot` still
inspects data bundled with the package, not a registry database.

::: geometric_function_atlas.snapshot
    options:
      members_order: source
      show_root_heading: true
      show_source: false
