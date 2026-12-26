# Data dictionary

For work, season and episode titles and descriptions, start with [feeds.json](../feeds.json). Follow the **texts** links for all observed locales or **arabic** for filtered Arabic candidates. Compact indexes contain no episode text. [Field guide](../docs/texts.md) · [Verified reader](../examples/texts.py) · [Schema](../schemas/text.schema.json)

All text files use UTF-8. Parse each decompressed JSON Lines record independently. The repository's `platforms/<platform>/index.json` holds a JSON array of those compact index records. Read the platform from the surrounding path or manifest when using an index.

## Manifest

| Field | Meaning |
| --- | --- |
| `schemaVersion`, `repository` | Contract revision and expected release repository |
| `templateSha256` | Digest of the repository template used for this release |
| `version`, `previousVersion`, `publishedAt` | Collection tag, prior tag when present and publication timestamp |
| `platforms` | Per-platform entries keyed by native catalog source |
| `version`, `baseVersion` within a platform | Contributing release tag and changes comparison base |
| `titles`, `movies`, `series`, `seasons`, `episodes` | Work rows, selected type totals, season entries and nested episode associations |
| `languages` | Locales with title text in this platform snapshot |
| `freshness`, `verifiedAt`, `lastRunAt` | Reported refresh status and available timestamps |
| `changes` | Counts by event type for this platform version |
| `files` | Asset descriptors keyed by `full`, `index`, `sqlite` and optionally `changes` |
| `name`, `version`, `bytes`, `sha256`, `contentSha256` | File name, release tag, compressed size and digests of compressed and uncompressed bytes respectively |

## Works and indexes

Every compact index entry includes the following fields. Full records add `platform`, `region` and the detail fields below.

| Field | Meaning |
| --- | --- |
| `id` | Opaque work ID. Keep leading zeros and all digits. Use the pair `(platform, id)`. |
| `titles` | Native language codes mapped to localized names. Missing translations can be absent or null. |
| `type` | Provider classification, including movies, series and other formats |
| `year` | Work year when supplied. Read `yearSource` when available. |
| `episodeCount` | Sum of nested episodes in this work, excluding separate history |

A full record covers the Middle East. Optional fields vary by provider. `catalogType`, `detailType` and `typeConflict` retain source differences. Keep `releaseDate`, `productionDate`, `modifiedDate` and `addedToDate` separate. Date text may be a localized label. Duration fields retain provider conventions.

Localized descriptions, genres, studios and credits can appear beside the title. Credit arrays include `cast`, `directors`, `writers`, `creators` and `producers`. Entries may contain a native ID and a map of names or a plain text value. Preserve each language variant.

## Season and episode ownership

- Each `seasons[]` entry has `id`, original `number` and `episodes[]`. Season references can be unknown. Keep a native URI exactly as text.
- Each episode has `id`, original `n`, `seasonId` and `seasonNumber`. Retain parent context when searching by ID. Zero, gaps and duplicate numbers are valid. A number cannot establish identity.
- Prime Video may expose one card per selected edition. A linked season can have its own `videoId`. Preserve the work ID owning the episode association. A shared episode ID can occur under separate owners.
- `episodeTombstones` carries historical records keyed by episode ID when present. Keep these records separate from the active roster.

## Availability, coverage and tracks

`availability` can include `status`, `listed`, `firstSeenAt`, `lastSeenAt`, `lastCheckedAt`, `missingSince` and `delistedAt`. A checked timestamp can advance without a new successful observation.

`completeness` and optional `episodeCollectionCompleteness` report expected and fetched season or episode counts, verification status, missing entries and timestamps where known. Null or missing counts are unknown.

`audio` and `subtitles` contain strings or track objects. Optional `audioVariants` and `subtitlesVariants` preserve labels and markers such as forced, SDH, CC, commentary and audio description. Check `audioKnown`, `subtitlesKnown`, `tracksScope` and `tracksStatus` at the requested level. See [quality](quality.md).

## SQLite

Each database covers one platform. `titles.id` identifies a work, `titles.titles_json` holds its language map and `titles.record_json` holds the full record. Join `seasons` to `episodes` by both `work_id` and `slot`. The slot is the season's position within that snapshot. Keep the native `season_id`, `number`, episode `id` and `n` for interpretation. Read [the example queries](../examples/queries.sql).
