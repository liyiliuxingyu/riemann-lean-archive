#!/usr/bin/env python3
"""Download the two Chinese reading directories to a local ZIP, without Git."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import partial
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
from urllib.parse import quote
from urllib.request import Request, urlopen
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

REPOSITORY = "liyiliuxingyu/riemann-lean-archive"
API = f"https://api.github.com/repos/{REPOSITORY}"
RAW = f"https://raw.githubusercontent.com/{REPOSITORY}"
DIRECTORIES = ("natural-language", "holtz-2612.03144v1")


def get(url):
    request = Request(url, headers={"User-Agent": "riemann-lean-archive-reader"})
    with urlopen(request, timeout=60) as response:
        return response.read()


def tree(sha, recursive=False):
    suffix = "?recursive=1" if recursive else ""
    data = json.loads(get(f"{API}/git/trees/{sha}{suffix}"))
    if data["truncated"]:
        raise ValueError(f"incomplete Git tree: {sha}")
    return data["tree"]


def subtree(entries, name):
    for entry in entries:
        if entry["path"] == name and entry["type"] == "tree":
            return entry["sha"]
    raise ValueError(f"missing directory: {name}")


def reader_files(commit):
    docs = tree(subtree(tree(commit), "docs"))
    files = []
    for directory in DIRECTORIES:
        for entry in tree(subtree(docs, directory), recursive=True):
            if entry["type"] == "tree":
                continue
            path = PurePosixPath(entry["path"])
            if (entry["mode"] not in ("100644", "100755") or path.is_absolute()
                    or ".." in path.parts or "\\" in entry["path"]):
                raise ValueError(f"unsupported reading file: {entry['path']}")
            name = f"docs/{directory}/{path}"
            files.append((name, entry["sha"], entry["size"], entry["mode"]))
    return sorted(files)


def download_verified(commit, entry):
    name, expected, size, mode = entry
    data = get(f"{RAW}/{commit}/{quote(name)}")
    oid = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
    if len(data) != size or oid != expected:
        raise ValueError(f"Git blob verification failed: {name}")
    return name, data, mode


def write_archive(commit, output):
    files = reader_files(commit)
    with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        with ZipFile(temp_path, "w") as archive, ThreadPoolExecutor(max_workers=6) as pool:
            archive.comment = f"https://github.com/{REPOSITORY}/tree/{commit}".encode("ascii")
            for name, data, mode in pool.map(partial(download_verified, commit), files):
                info = ZipInfo(name)
                info.create_system = 3
                info.external_attr = int(mode, 8) << 16
                archive.writestr(info, data, compress_type=ZIP_DEFLATED)
        os.replace(temp_path, output)
    finally:
        temp_path.unlink(missing_ok=True)
    total = sum(size for _, _, size, _ in files)
    print(f"{commit}: {len(files)} verified files, {total:,} bytes")
    print(f"{output}: {output.stat().st_size:,} bytes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", help="full commit SHA (default: resolve main once)")
    parser.add_argument("--output", type=Path, default=Path("riemann-reader.zip"),
                        help="local ZIP to create or replace (default: riemann-reader.zip)")
    args = parser.parse_args()
    commit = args.commit
    if commit is None:
        commit = json.loads(get(f"{API}/git/ref/heads/main"))["object"]["sha"]
    if not re.fullmatch(r"[0-9a-fA-F]{40}", commit):
        parser.error("--commit must be a full 40-digit Git commit SHA")
    write_archive(commit.lower(), args.output)


if __name__ == "__main__":
    main()
