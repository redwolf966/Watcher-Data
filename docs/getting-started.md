# Getting started

For work, season and episode titles and descriptions, start with [feeds.json](../feeds.json). Follow the **texts** links for all observed locales or **arabic** for filtered Arabic candidates. Compact indexes contain no episode text. [Field guide](../docs/texts.md) · [Verified reader](../examples/texts.py) · [Schema](../schemas/text.schema.json)

Choose a key from `netflix`, `amazon`, `shahid`, `starzplay` or `tod`. For browsing, [the repository indexes](../platforms/) are JSON arrays. To get details, use the standard-library reader with Python 3.12 and POSIX file locks and symbolic links.

## Get a local copy

Run commands at the repository root. Public releases require no credentials. Leave `GITHUB_TOKEN` unset for anonymous access. For restricted releases, supply it through your environment with read access to repository contents.

```sh
python3 tools/watcher.py sync shahid
python3 tools/watcher.py search shahid --title "moon" --limit 5
python3 tools/watcher.py search shahid --id "123456"
```

Replace the sample ID with an exact string from the index. Search matches work IDs or case-insensitive title fragments in any available language. An empty result means no match in that local copy.

For an offline bundle, place assets beside its manifest or under sibling directories named for their asset versions. The following command reads only local files.

```sh
python3 tools/watcher.py sync shahid --manifest bundle/manifest.json
```

## Read the result

```sh
python3 examples/read.py data/shahid/current/titles.jsonl
node examples/read.mjs data/shahid/current/titles.jsonl
```

Both examples show the first work and its episode associations. Pass an exact work ID as the last argument to select a specific work.

## Use SQLite

```sh
python3 tools/watcher.py download shahid --kind sqlite
python3 tools/watcher.py verify shahid --kind sqlite
gzip -dk downloads/watcher-shahid-data.db.gz
sqlite3 -readonly downloads/watcher-shahid-data.db < examples/queries.sql
```

The last two commands require gzip and the SQLite shell. Use a fresh output directory or rename the existing database before unpacking another version. For reproducibility, pass the same `--tag TAG` to both reader commands.

See [reader options](../tools/README.md) and [update instructions](incremental-updates.md).
