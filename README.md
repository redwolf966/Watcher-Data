# Watcher Data

A private collection of streaming catalog metadata for the Middle East. Explore localized titles, seasons, episodes, audio and subtitle observations from Netflix, Prime Video, Shahid, StarzPlay and TOD.

[Current manifest](manifest.json) · [Statistics](statistics.json) · [Releases](https://github.com/redwolf966/Watcher-Data/releases) · [Getting started](docs/getting-started.md) · [Data dictionary](docs/data-dictionary.md)

## Find a title

For a quick lookup, open a platform index. Each index is a JSON array containing the native work ID, localized titles, type, year and episode count.

[Netflix](platforms/netflix/index.json) · [Prime Video](platforms/amazon/index.json) · [Shahid](platforms/shahid/index.json) · [StarzPlay](platforms/starzplay/index.json) · [TOD](platforms/tod/index.json)

For a complete record, run the [reader](tools/README.md) from this directory with Python 3.12 on a POSIX filesystem. Set `GITHUB_TOKEN` in your environment with read access to repository contents.

```sh
python3 tools/watcher.py sync netflix
python3 tools/watcher.py search netflix --title "moon" --limit 3
```

Replace `netflix` with any platform key above. Search emits one full JSON object per match. For offline use, pass `--manifest PATH` to sync with the corresponding assets on disk.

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
