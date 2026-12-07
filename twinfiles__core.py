"""Find duplicate files by content. Standard library only."""
import fnmatch
import hashlib
import os
from collections import defaultdict

CHUNK = 1024 * 1024


def _hash(path, limit=None):
    h = hashlib.sha256()
    read = 0
    with open(path, "rb") as f:
        while True:
            size = CHUNK if limit is None else min(CHUNK, limit - read)
            if size <= 0:
                break
            data = f.read(size)
            if not data:
                break
            h.update(data)
            read += len(data)
    return h.hexdigest()


def walk(roots, min_size=1, excludes=()):
    """Yield (path, size) for regular files, skipping symlinks and excluded names."""
    seen = set()
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames
                           if not any(fnmatch.fnmatch(d, p) for p in excludes)]
            for name in filenames:
                if any(fnmatch.fnmatch(name, p) for p in excludes):
                    continue
                path = os.path.join(dirpath, name)
                if os.path.islink(path):
                    continue
                try:
                    st = os.stat(path)
                except OSError:
                    continue
                key = (st.st_dev, st.st_ino)
                if key in seen:  # same file reached twice (hard link or repeated root)
                    continue
                seen.add(key)
                if st.st_size >= min_size:
                    yield path, st.st_size


def find_duplicates(roots, min_size=1, excludes=()):
    """Return a list of groups: {"size": int, "sha256": str, "files": [paths]}.

    Files are narrowed by size, then by a hash of the first 64 KiB,
    then confirmed with a full SHA-256, so big unique files are rarely read in full.
    """
    by_size = defaultdict(list)
    for path, size in walk(roots, min_size, excludes):
        by_size[size].append(path)

    groups = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_head = defaultdict(list)
        for p in paths:
            try:
                by_head[_hash(p, 65536)].append(p)
            except OSError:
                pass
        for candidates in by_head.values():
            if len(candidates) < 2:
                continue
            by_full = defaultdict(list)
            for p in candidates:
                try:
                    by_full[_hash(p)].append(p)
                except OSError:
                    pass
            for digest, files in by_full.items():
                if len(files) > 1:
                    groups.append({"size": size, "sha256": digest,
                                   "files": sorted(files)})
    groups.sort(key=lambda g: (-g["size"] * (len(g["files"]) - 1), g["files"][0]))
    return groups


def wasted_bytes(groups):
    return sum(g["size"] * (len(g["files"]) - 1) for g in groups)
