# Watcher Data

Explore Middle East streaming catalogs from Netflix, Prime Video, Shahid, StarzPlay and TOD. Search titles across languages, trace seasons and episodes by their original numbers, and check which audio and subtitle tracks were observed.

## Titles and descriptions

For work, season and episode titles and descriptions, start with [feeds.json](feeds.json). Follow the **texts** links for all observed locales or **arabic** for filtered Arabic candidates. Compact indexes contain no episode text. [Field guide](docs/texts.md) · [Verified reader](examples/texts.py) · [Schema](schemas/text.schema.json)

[Current manifest](manifest.json) · [Statistics](statistics.json) · [Releases](https://github.com/redwolf966/Watcher-Data/releases) · [Getting started](docs/getting-started.md) · [Data dictionary](docs/data-dictionary.md)

## Coverage

The [snapshot statistics](statistics.json) show how many titles, movies, series, seasons and episode associations each platform contributes. Counts include historical listings and multiple editions. The same work can appear on more than one platform.

Full records can include localized descriptions, cast and crew, genres, release and production dates, availability history and track variants. Coverage varies by provider and work. Check the [quality guide](docs/quality.md) before interpreting an absent translation or a partial season.

## Browse in a web browser

To search across the five catalogs, serve a clean checkout from its root with Python 3.12. Run this command inside the checkout, then open [the local catalog](http://127.0.0.1:8765/website/).

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Search runs in the browser using the supplied indexes. Downloads link to the matching release on GitHub. Stop the server with Ctrl+C.

## Find a title

For a quick lookup, open a platform index. Each index is a JSON array containing the native work ID, localized titles, type, year and episode count.

[Netflix](platforms/netflix/index.json) · [Prime Video](platforms/amazon/index.json) · [Shahid](platforms/shahid/index.json) · [StarzPlay](platforms/starzplay/index.json) · [TOD](platforms/tod/index.json)

For a complete record, run the [reader](tools/README.md) from this directory with Python 3.12 on a POSIX filesystem. Public releases work without credentials. For restricted releases, set `GITHUB_TOKEN` in your environment with read access to repository contents.

```sh
python3 tools/watcher.py sync netflix
python3 tools/watcher.py search netflix --title "moon" --limit 3
```

Choose `netflix`, `amazon`, `shahid`, `starzplay` or `tod`. Search emits one full JSON object per match. For offline use, pass `--manifest PATH` to sync with the corresponding assets on disk.

## Choose a download

Weekly releases can reuse an unchanged platform's earlier files. Follow each file's `version` in the manifest.

| Asset | Contents | Schema |
| --- | --- | --- |
| `index` | Compact records for discovery | [Index](schemas/index.schema.json) |
| `full` | Complete records grouped by work | [Title](schemas/title.schema.json) |
| `changes` | Replacement records since the platform's base version, when available | [Change](schemas/change.schema.json) |
| `sqlite` | Searchable tables plus full records | [SQL examples](examples/queries.sql) |

These assets use gzip. The first three contain UTF-8 JSON Lines. The [manifest schema](schemas/manifest.schema.json) describes asset sizes, checksums, counts and freshness.

**Keep the platform and owner with every ID.** Historical works remain searchable. Season and episode numbers can repeat. Confirm availability, coverage and track knowledge in the full record before drawing conclusions.

## Guides

- [Update and recover a local copy](docs/incremental-updates.md)
- [Interpret coverage and freshness](docs/quality.md)
- [Use records in an AI application](docs/ai-integration.md)
- [Python](examples/read.py), [JavaScript](examples/read.mjs) and [SQL](examples/queries.sql) examples
- [Sources](DATA-SOURCES.md), [usage](DATA-USAGE.md), [security](SECURITY.md) and [release history](CHANGELOG.md)
