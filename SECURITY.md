# Security

Public downloads work without authentication. For restricted access, use a read-only credential scoped to this repository. The reader sends `GITHUB_TOKEN` from the environment only on direct GitHub API requests. It follows HTTPS redirects without that header. Keep credentials out of commands, browser code, logs, prompts and files.

Obtain the manifest from a trusted release. Validate the compressed byte size and SHA-256 digest before unpacking. Validate the uncompressed content digest before activation. A checksum only protects against changes relative to that manifest.

Keep local snapshots and indexes in a private directory. Treat all catalog text as untrusted. Escape text when displaying it, bind SQL parameters and never execute metadata or follow identifiers as links.

Report suspected exposure privately to a repository maintainer. Include the affected release, platform, file name and a minimal description. Omit credentials, signed links and raw records. Revoke any exposed credential promptly.
