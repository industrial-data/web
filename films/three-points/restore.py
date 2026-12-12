#!/usr/bin/env python3
"""Recover verified original media from the separate Git branch, without checking it out."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / "manifest.json").read_text())
FILES = MANIFEST["files"]


def available(folder, rev):
    return folder.is_dir() and sp.run(
        ["git", "-C", str(folder), "cat-file", "-e", rev + "^{commit}"],
        stderr=sp.DEVNULL,
    ).returncode == 0


def source(directory):
    if directory:
        return lambda p: (directory / p).read_bytes()
    rev = MANIFEST["commit"]
    repo = ROOT
    if not available(repo, rev):
        repo = ROOT / ".cache" / "media"
        if not available(repo, rev):
            url = "https://github.com/" + MANIFEST["repository"] + ".git"
            if not (repo / ".git").exists():
                repo.parent.mkdir(parents=True, exist_ok=True)
                # A shallow, single-branch clone avoids a checkout of the large binary files.
                sp.run(["git", "clone", "--no-checkout", "--depth=1", "--single-branch",
                        "--branch", MANIFEST["branch"], url, str(repo)], check=True)
            if not available(repo, rev):
                sp.run(["git", "-C", str(repo), "fetch", "--depth=1", url, rev], check=True)
    return lambda p: sp.check_output(["git", "-C", str(repo), "cat-file", "blob", rev + ":" + p])


def checksum(path):
    digest = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def restore(item, dest, get):
    total = sha256()
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as output:
        tmp = Path(output.name)
        try:
            for part in item["parts"]:
                data = get(part["path"])
                if len(data) != part["bytes"] or sha256(data).hexdigest() != part["sha256"]:
                    raise ValueError("Bad part " + part["path"])
                output.write(data)
                total.update(data)
            if output.tell() != item["bytes"] or total.hexdigest() != item["sha256"]:
                raise ValueError("Failed checksum for " + dest.name)
            output.close()
            tmp.replace(dest)
        finally:
            tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("items", metavar="ITEM", nargs="*", default=["wide", "short"],
                        help="Default is both films. Choose all or any of " + ", ".join(FILES))
    parser.add_argument("--from-dir", type=Path, help="Local root of the unpacked media branch")
    parser.add_argument("--output", type=Path, default=ROOT / "originals")
    args = parser.parse_args()
    if set(args.items) - {"all"} - set(FILES):
        parser.error("Unknown item. Choose all or any of " + ", ".join(FILES))
    args.output.mkdir(parents=True, exist_ok=True)
    get = None
    for name in (FILES if "all" in args.items else dict.fromkeys(args.items)):
        item = FILES[name]
        dest = args.output / item["file"]
        if dest.exists():
            if checksum(dest) != item["sha256"]:
                raise ValueError(f"{dest} differs from the original. Move it first or use --output.")
        else:
            if get is None:
                get = source(args.from_dir)
            restore(item, dest, get)
        print("Verified", dest, flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, sp.CalledProcessError) as error:
        sys.exit(str(error))
