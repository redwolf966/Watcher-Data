#!/usr/bin/env python3
"""Read a Watcher release from GitHub or an offline manifest. Python 3.12, POSIX."""
import argparse
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import zlib

REPO = "redwolf966/Watcher-Data"
API = f"https://api.github.com/repos/{REPO}/releases/"
ERRORS = (OSError, EOFError, HTTPException, zlib.error, ValueError, TypeError, KeyError, AttributeError)


class Invalid(ValueError):
    """Safe diagnostics that never include URLs or response bodies."""


def component(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", value):
        raise Invalid("Invalid platform, asset name or release tag")
    return value


class ReleaseRedirects(HTTPRedirectHandler):
    """Follow signed asset redirects over HTTPS without forwarding API credentials."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        url = urlsplit(newurl)
        if url.scheme != "https" or not url.hostname or url.username is not None:
            raise Invalid("Unsafe release redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


urlopen = build_opener(ReleaseRedirects()).open


def request(endpoint, binary=False):
    accept = "application/octet-stream" if binary else "application/vnd.github+json"
    req = Request(API + endpoint, headers={"Accept": accept})
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        req.add_unredirected_header("Authorization", "Bearer " + token)
    try:
        return urlopen(req, timeout=60)
    except HTTPError as exc:
        exc.close()
        if exc.code in (401, 403, 404, 429):
            raise Invalid(f"Release request failed (HTTP {exc.code}). Check the tag, "
                          "repository access and API limits. Restricted releases need "
                          "GITHUB_TOKEN with read access.") from None
        raise Invalid(f"Release request failed (HTTP {exc.code})") from None


class Release:
    def __init__(self, args):
        self.local = args.manifest.resolve(strict=True) if args.manifest else None
        self.assets = {}
        if self.local:
            doc = json.loads(self.local.read_bytes())
        else:
            tag = self.lookup(args.tag)
            with self.open(tag, "manifest.json") as stream:
                doc = json.load(stream)
            if doc["version"] != tag:
                raise Invalid("Manifest does not match release tag")
        if doc["schemaVersion"] != 1 or doc["repository"] != REPO:
            raise Invalid("Unexpected manifest schema or repository")
        if args.platform not in doc["platforms"]:
            raise Invalid("Platform missing from manifest")
        self.info = doc["platforms"][args.platform]
        self.version = component(self.info["version"])

    def lookup(self, tag):
        endpoint = "tags/" + component(tag) if tag else "latest"
        with request(endpoint) as stream:
            release = json.load(stream)
        actual = component(release["tag_name"])
        if tag and actual != tag:
            raise Invalid("Unexpected release tag")
        self.assets[actual] = {a["name"]: a["id"] for a in release["assets"]}
        return actual

    def open(self, tag, name):
        if self.local:
            path = self.local.parent / name
            if not path.is_file():
                path = self.local.parent.parent / tag / name
            return path.open("rb")
        if tag not in self.assets:
            self.lookup(tag)
        return request(f"assets/{int(self.assets[tag][name])}", binary=True)

    def file(self, kind):
        if kind not in self.info["files"]:
            raise Invalid("Requested asset unavailable")
        meta = self.info["files"][kind]
        component(meta["version"])
        component(meta["name"])
        return meta

    def download(self, kind, directory, verify_only=False):
        meta = self.file(kind)
        path = directory / meta["name"]
        if verify_only:
            verify(path, meta)
            return path
        directory.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=directory) as stage:
            tmp = Path(stage) / "asset"
            with self.open(meta["version"], path.name) as stream, tmp.open("wb") as out:
                shutil.copyfileobj(stream, out)
            verify(tmp, meta)
            tmp.replace(path)
        return path


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(path, meta):
    if path.stat().st_size != meta["bytes"] or sha256(path) != meta["sha256"]:
        raise Invalid("Asset size or SHA-256 mismatch")


def canonical(record):
    return (json.dumps(record, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode()


def apply_changes(base, changes, target):
    """Merge sorted base rows and complete replacements, including tombstones."""
    updates = {}
    with gzip.open(changes) as stream:
        for line in stream:
            item = json.loads(line)
            key, record = item["id"], item["record"]
            if (item["op"] not in {"added", "updated", "restored", "delisted"}
                    or not isinstance(key, str) or key != record["id"] or key in updates):
                raise Invalid("Invalid change record")
            updates[key] = canonical(record)
    keys = iter(sorted(updates))
    pending = next(keys, None)
    with base.open("rb") as old, target.open("wb") as out:
        for line in old:
            key = json.loads(line)["id"]
            while pending is not None and pending < key:
                out.write(updates[pending])
                pending = next(keys, None)
            if pending == key:
                out.write(updates[key])
                pending = next(keys, None)
            else:
                out.write(line)
        if pending is not None:
            out.write(updates[pending])
        for key in keys:
            out.write(updates[key])


def state(directory):
    return json.loads((directory / "state.json").read_bytes())


def verified(directory, info):
    return sha256(directory / "titles.jsonl") == info["contentSha256"]


def activate(root, directory):
    # Both the receipt and the catalog change in one atomic symlink replacement.
    with tempfile.TemporaryDirectory(dir=root) as stage:
        link = Path(stage) / "next"
        link.symlink_to(directory.name, target_is_directory=True)
        link.replace(root / "current")


def rollback(root):
    name = state(root / "current")["previous"]
    if not name:
        raise Invalid("No verified previous generation")
    previous = root / component(name)
    receipt = state(previous)
    if not verified(previous, receipt):
        raise Invalid("Previous catalog failed verification")
    activate(root, previous)
    print("Restored", receipt["version"])


def sync(root, release):
    current = root / "current"
    previous = None
    if current.is_symlink():
        try:
            old = state(current)
            if verified(current, old):
                previous = component(os.readlink(current))
            elif old.get("previous"):
                previous = component(old["previous"])
                old = None
            else:
                old = None
        except ERRORS:
            old = None
    else:
        old = None
    expected = release.file("full")["contentSha256"]
    if old and old["version"] == release.version and old["contentSha256"] == expected:
        print("Already verified", release.version)
        return
    with tempfile.TemporaryDirectory(dir=root) as stage:
        work = Path(stage)
        candidate = work / "generation"
        candidate.mkdir()
        target = candidate / "titles.jsonl"
        incremental = False
        if old and old["version"] == release.info.get("baseVersion") and "changes" in release.info["files"]:
            try:
                changes = release.download("changes", work)
                apply_changes(current / "titles.jsonl", changes, target)
                incremental = sha256(target) == expected
            except ERRORS:
                pass
            if not incremental:
                print("Change verification failed, trying full snapshot", file=sys.stderr)
        if not incremental:
            with gzip.open(release.download("full", work)) as src, target.open("wb") as out:
                shutil.copyfileobj(src, out)
            if sha256(target) != expected:
                raise Invalid("Uncompressed catalog SHA-256 mismatch")
        receipt = dict(version=release.version, contentSha256=expected, previous=previous)
        (candidate / "state.json").write_bytes(canonical(receipt))
        generation = root / ("snapshot-" + work.name)
        candidate.rename(generation)
        activate(root, generation)
        print("Installed", release.version, "via", "changes" if incremental else "full")


def search(root, args):
    if args.limit < 1:
        raise Invalid("Use a positive result limit")
    with (root / "current" / "titles.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if args.title is not None:
                match = any(args.title.casefold() in title.casefold()
                            for title in row["titles"].values() if isinstance(title, str))
            else:
                match = args.id == row["id"]
            if match:
                print(line, end="")
                args.limit -= 1
                if not args.limit:
                    break


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("download", "verify", "sync", "rollback", "search"):
        sub = commands.add_parser(command)
        sub.add_argument("platform")
        single = command in {"download", "verify"}
        sub.add_argument("--out", type=Path, default=Path("downloads" if single else "data"))
        if single:
            sub.add_argument("--kind", choices=("full", "index", "sqlite", "changes", "texts", "arabic"), default="full")
        if single or command == "sync":
            source = sub.add_mutually_exclusive_group()
            source.add_argument("--manifest", type=Path, help="Use local files only")
            source.add_argument("--tag", help="GitHub release tag (default latest)")
        if command == "search":
            query = sub.add_mutually_exclusive_group(required=True)
            query.add_argument("--id", help="Exact work ID")
            query.add_argument("--title", help="Case-insensitive substring in any language")
            sub.add_argument("--limit", type=int, default=10)
    args = parser.parse_args(argv)
    root = args.out / component(args.platform)
    if args.command == "search":
        search(root, args)
    elif args.command in {"download", "verify"}:
        print(Release(args).download(args.kind, args.out, args.command == "verify"))
    else:
        root.mkdir(parents=True, exist_ok=True)
        with (root / ".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if args.command == "rollback":
                rollback(root)
            else:
                sync(root, Release(args))


if __name__ == "__main__":
    try:
        main()
    except Invalid as exc:
        sys.exit(str(exc))
    except ERRORS as exc:
        sys.exit(f"{type(exc).__name__}. Check access, source files and output directory.")
