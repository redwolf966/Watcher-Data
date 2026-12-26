# Data sources

Watcher Data combines provider catalog metadata into separate snapshots for the Middle East. Coverage depends on the listings and details available at observation time. A platform may expose only some fields or editions.

| Key | Provider | Reading the record |
| --- | --- | --- |
| `netflix` | Netflix | Work details and season rosters can have different verification times. |
| `amazon` | Prime Video | A season card can own its own episode list. Keep its video ID with each episode. |
| `shahid` | Shahid | Playlist IDs and season IDs have separate meanings. |
| `starzplay` | StarzPlay | A native season identifier can be a URI or unknown. Treat the URI as opaque text. |
| `tod` | TOD | Localized listings and detail observations can age independently. |

A work can have translated names, credits, genres and track labels. Language coverage varies by field. Provider identifiers are local to their source. No cross-platform equivalence is asserted.

Use [the manifest](manifest.json) to identify the contributing version of each platform and [the quality guide](docs/quality.md) for limitations.
