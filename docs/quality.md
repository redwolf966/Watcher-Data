# Quality and limitations

A file can pass every integrity check while an individual season remains incomplete. Check each layer independently.

| Question | Evidence |
| --- | --- |
| Did I receive the published data? | Trusted manifest, byte count, compressed SHA-256 and uncompressed content digest |
| Was the platform refreshed? | Platform `freshness`, `verifiedAt`, `lastRunAt` and record-level failure markers |
| Is a work currently listed? | `availability.status`, `listed` and the relevant observation times |
| Are all episodes accounted for? | Completeness status, declared totals, fetched counts and missing entries |
| Does a particular episode have a track? | That episode's own scope, knowledge flags, status and language variants |

## Interpret freshness

- **Verified** indicates success for the reported refresh scope. Check individual observations before asserting when an episode was last verified.
- **Partial** indicates that some data may have been retained. Look for `lastRefreshFailed`, stale track status, `modelStale` and `localeStale`.
- **Unknown** means no reliable assessment is available. Missing timestamps remain unknown.

A retained row may still be useful for historical lookup. Keep its original observation time. A release timestamp describes publication.

## Read language evidence

A localized title alone says nothing about available audio or subtitles. Check each field independently. A known, observed empty array records an empty result. A missing array, false or null knowledge flag, or unavailable status leaves the answer uncertain. Stale observations describe earlier evidence. A union across episodes cannot establish a track on every episode.

## Count carefully

Work totals can include historical records, different editions and formats besides movies and series. Episode counts measure associations. Report distinct identifiers separately. A missing season reference, numbering gap or temporary failure alone cannot establish removal. Preserve the original numbering and inspect completeness even when counts look plausible.
