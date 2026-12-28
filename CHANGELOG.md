# Release history

For work, season and episode titles and descriptions, start with [feeds.json](feeds.json). Follow the **texts** links for all observed locales or **arabic** for filtered Arabic candidates. Compact indexes contain no episode text. [Field guide](docs/texts.md) · [Verified reader](examples/texts.py) · [Schema](schemas/text.schema.json)

[GitHub Releases](https://github.com/redwolf966/Watcher-Data/releases) holds versioned data files. The [current manifest](manifest.json) links the collection to its previous version. Each platform reports its own comparison base and added, updated, delisted and restored counts.

## 2026-12-28 multilingual corrections

- Updated Amazon, Shahid and Netflix text feeds. A changed season lineup can contribute text for episodes whose original identifiers and numbering still match. Unmatched episodes retain previous evidence.
- Some listings are published before a synopsis is available. An empty description is unknown. A locale key may contain the provider's fallback language. See [text interpretation](docs/texts.md).

## Schema version 1

- Per-platform JSON indexes and compressed JSON Lines snapshots.
- SQLite tables for works, seasons and episode associations.
- Incremental replacement records for platforms with a previous snapshot.
- Checksums, freshness indicators and a reader with verified rollback.
- Anonymous access to public releases and optional authentication for restricted releases.

For record-level history, follow the [incremental update guide](docs/incremental-updates.md).
