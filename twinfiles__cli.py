import argparse
import json
import os
import shutil
import sys

from . import __version__
from .core import find_duplicates, wasted_bytes


def human(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


def move_extras(groups, dest):
    """Move every file except the first of each group into dest. Never deletes."""
    os.makedirs(dest, exist_ok=True)
    moved = 0
    for g in groups:
        for path in g["files"][1:]:
            target = os.path.join(dest, os.path.basename(path))
            base, ext = os.path.splitext(target)
            i = 1
            while os.path.exists(target):
                target = f"{base}.{i}{ext}"
                i += 1
            shutil.move(path, target)
            moved += 1
    return moved


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="twinfiles",
        description="Find duplicate files by content. Read-only unless --move-to is given.")
    p.add_argument("paths", nargs="+", help="folders to scan")
    p.add_argument("--min-size", type=int, default=1, metavar="BYTES",
                   help="ignore files smaller than this (default 1)")
    p.add_argument("--exclude", action="append", default=[], metavar="PATTERN",
                   help="skip files/folders matching this pattern, e.g. '.git' or '*.tmp' (repeatable)")
    p.add_argument("--json", action="store_true", help="print JSON instead of text")
    p.add_argument("--move-to", metavar="DIR",
                   help="move all but the first copy of each group into DIR (nothing is deleted)")
    p.add_argument("--version", action="version", version=__version__)
    a = p.parse_args(argv)

    for path in a.paths:
        if not os.path.isdir(path):
            print(f"twinfiles: not a folder: {path}", file=sys.stderr)
            return 2

    groups = find_duplicates(a.paths, a.min_size, a.exclude)

    if a.json:
        print(json.dumps({"groups": groups, "wasted_bytes": wasted_bytes(groups)}, indent=2))
    else:
        for i, g in enumerate(groups, 1):
            print(f"[{i}] {human(g['size'])} x {len(g['files'])}")
            for f in g["files"]:
                print(f"    {f}")
        print(f"{len(groups)} duplicate group(s), {human(wasted_bytes(groups))} reclaimable")

    if a.move_to and groups:
        n = move_extras(groups, a.move_to)
        print(f"Moved {n} file(s) to {a.move_to}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
