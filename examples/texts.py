"""Run from a checkout. Print verified JSON Lines to standard output."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from urllib.request import urlopen


def stream(directory, platform, kind, opener=urlopen):
    meta = directory["platforms"][platform]["feeds"][kind]
    prefix = "https://github.com/redwolf966/Watcher-Data/releases/download/"
    if not meta["url"].startswith(prefix) or kind not in {"arabic", "texts"}:
        raise ValueError("Unexpected feed")
    with tempfile.TemporaryFile() as file:
        with opener(meta["url"], timeout=90) as src:
            while block := src.read(1024 * 1024):
                file.write(block)
                if file.tell() > meta["bytes"]:
                    raise ValueError("Oversized feed")
        if file.tell() != meta["bytes"]:
            raise ValueError("Incomplete feed")
        file.seek(0)
        if hashlib.file_digest(file, "sha256").hexdigest() != meta["sha256"]:
            raise ValueError("Digest mismatch")
        file.seek(0)
        with gzip.GzipFile(fileobj=file) as decoded:
            if hashlib.file_digest(decoded, "sha256").hexdigest() != meta["contentSha256"]:
                raise ValueError("Content mismatch")
            decoded.seek(0)
            for line in decoded:
                row = json.loads(line)
                if row["platform"] != platform:
                    raise ValueError("Unexpected platform")
                yield row


if __name__ == "__main__":
    directory = json.loads((Path(__file__).resolve().parents[1] / "feeds.json").read_bytes())
    parser = argparse.ArgumentParser()
    parser.add_argument("platform", choices=directory["platforms"])
    parser.add_argument("kind", choices=("arabic", "texts"))
    args = parser.parse_args()
    for record in stream(directory, args.platform, args.kind):
        print(json.dumps(record, ensure_ascii=False))
