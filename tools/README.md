# Read a release

For work, season and episode titles and descriptions, start with [feeds.json](../feeds.json). Follow the **texts** links for all observed locales or **arabic** for filtered Arabic candidates. Compact indexes contain no episode text. [Field guide](../docs/texts.md) · [Verified reader](../examples/texts.py) · [Schema](../schemas/text.schema.json)

Run these commands from the repository root with Python 3.12 on a POSIX filesystem that supports advisory locks and symbolic links. The tool uses the standard library.

Leave `GITHUB_TOKEN` unset for anonymous downloads of public releases. For restricted releases, supply a token with repository contents read access in the process environment. Keep credentials out of command arguments and files. The reader sends the token only on direct API requests and drops it on redirects.

The default source is the latest GitHub release. Use `--tag TAG` to pin a release. For offline use, supply `--manifest PATH` instead. Assets must sit beside that manifest or in a sibling directory named for the asset version. Only use manifests from a trusted source. Checksums detect damage but cannot authenticate the manifest.

## Download one asset

```sh
python3 tools/watcher.py download netflix --kind full
python3 tools/watcher.py verify netflix --kind full
```

Select `full`, `index`, `changes` or `sqlite` when available. Downloads go to `downloads/` unless you specify `--out DIR`. Each download checks the byte count and SHA-256 before replacing a file. Verify checks an existing file against the selected release. Pin the same tag on both commands if releases may change.

## Keep a local catalog

```sh
python3 tools/watcher.py sync netflix
python3 tools/watcher.py search netflix --title "moon" --limit 3
python3 tools/watcher.py search netflix --id "123456"
python3 examples/read.py data/netflix/current/titles.jsonl
node examples/read.mjs data/netflix/current/titles.jsonl
```

Search emits JSON Lines for exact work IDs or title substrings in any language. Both examples take an optional work ID after the file path. Run [the SQL examples](../examples/queries.sql) against the uncompressed SQLite asset.

Repeat sync to update. When the installed catalog matches the base version, the tool applies complete replacement rows from the changes file, including delisted works. It checks the resulting JSON Lines against the full snapshot's uncompressed SHA-256. A missing base or invalid change set triggers a full download. A failed full verification leaves the current pointer untouched. Successful verification covers the file contents only. Consult the catalog for availability and freshness.

Each install stores a snapshot directory under `data/netflix/` and switches `current` atomically. To change this root, pass the same `--out DIR` to sync, search and rollback. Resolve `current` once before opening multiple files from one snapshot. Older snapshots remain on disk for recovery. Run the following command to return to the previous verified generation.

```sh
python3 tools/watcher.py rollback netflix
```
