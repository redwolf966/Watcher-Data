# Release history

For work, season and episode titles and descriptions, start with [feeds.json](feeds.json). Follow the **texts** links for all observed locales or **arabic** for filtered Arabic candidates. Compact indexes contain no episode text. [Field guide](docs/texts.md) · [Verified reader](examples/texts.py) · [Schema](schemas/text.schema.json)

[GitHub Releases](https://github.com/redwolf966/Watcher-Data/releases) holds versioned data files. The [current manifest](manifest.json) links the collection to its previous version. Each platform reports its own comparison base and added, updated, delisted and restored counts.

## Schema version 1

- Per-platform JSON indexes and compressed JSON Lines snapshots.
- SQLite tables for works, seasons and episode associations.
- Incremental replacement records for platforms with a previous snapshot.
- Checksums, freshness indicators and a reader with verified rollback.
- Anonymous access to public releases and optional authentication for restricted releases.

For record-level history, follow the [incremental update guide](docs/incremental-updates.md).
