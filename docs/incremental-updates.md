# Incremental updates

Weekly releases use a collection version and independent platform versions. A manifest's `previousVersion` describes collection history. Each platform's `baseVersion` identifies the exact input for its changes file. Files may live in older releases. Resolve each asset using its own `version` and `name`.

## Use the reader

```sh
python3 tools/watcher.py sync amazon
python3 tools/watcher.py rollback amazon
```

Sync validates the installed file and skips an unchanged version. If the local base matches, it attempts the changes file. A missing base, invalid changes or a mismatched result triggers a full download. The initial snapshot counts all works as added and has no changes file.

Sync stages each generation under `data/amazon/` and atomically replaces the `current` link after verification. Resolve that link once to read `state.json` and `titles.jsonl` together. A failed transfer leaves the active generation in place. Repeat sync after interruption. Rollback verifies the previous local snapshot and switches the link back. Snapshot directories remain on disk. Allow space for the old catalog, the staged catalog and compressed downloads.

## Implement another reader

1. Pin a trusted [manifest](../schemas/manifest.schema.json). Validate its schema version and the selected platform. Check the installed content digest and version before applying changes.
2. Verify asset `bytes` and `sha256` against the compressed file. Decode gzip and read UTF-8 JSON Lines. Each [event](../schemas/change.schema.json) carries a work ID and a complete replacement record. Reject duplicate keys, a mismatched platform or an ID differing from `record.id`.
3. Insert `added` records. Replace existing rows for `updated`, `delisted` and `restored`. Keep delisted records. Never interpret a missing change row or network failure as a removal.
4. Sort records by exact string ID in Unicode code point order. Serialize each with Python's `json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)`, encode as UTF-8 and append one LF per record.
5. Verify the resulting bytes against `files.full.contentSha256`. If reconstruction fails, fetch and verify the full file. Validate ownership and counts, then publish the data and receipt together under a single writer.

An unchanged platform can retain its earlier change counts. Compare platform versions before counting new events across weekly releases.
