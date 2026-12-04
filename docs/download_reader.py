#!/usr/bin/env python3
"""Download the two Chinese reading directories to a local ZIP (Python 3.8+)."""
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
RAW = f"https://raw.githubusercontent.com/{REPOSITORY}"
REFS = f"https://github.com/{REPOSITORY}.git/info/refs?service=git-upload-pack"
DIRECTORIES = ("docs/natural-language/", "docs/holtz-2612.03144v1/")


def get(url):
    request = Request(url, headers={"User-Agent": "riemann-lean-archive-reader"})
    with urlopen(request, timeout=60) as response:
        return response.read()


def resolve_main():
    # Git's smart HTTP v0 advertisement lists branch tips in length-prefixed packets.
    data = get(REFS)
    pos = 0
    while pos + 4 <= len(data):
        length = int(data[pos:pos + 4], 16)
        pos += 4
        if length == 0:
            continue
        if length < 4 or pos + length - 4 > len(data):
            raise ValueError("invalid Git reference advertisement")
        packet = data[pos:pos + length - 4].split(b"\0", 1)[0].rstrip(b"\n")
        pos += length - 4
        match = re.fullmatch(rb"([0-9a-f]{40}) refs/heads/main", packet)
        if match:
            return match.group(1).decode("ascii")
    raise ValueError("the Git server did not advertise refs/heads/main")


def reader_files(commit):
    url = f"{RAW}/{commit}/docs/compact-delivery-manifest.json"
    manifest = json.loads(get(url))
    if manifest.get("schema") != "compact-delivery-v1" or manifest.get("repository") != REPOSITORY:
        raise ValueError("unexpected delivery manifest")
    files = {}
    for row in manifest["files"]:
        name = row["path"]
        if not name.startswith(DIRECTORIES):
            continue
        path = PurePosixPath(name)
        # A v1 manifest need not specify file modes. Reading files default to regular 0644.
        mode = row.get("git_mode", "100644")
        if (not path.name or str(path) != name or ".." in path.parts or "\\" in name
                or "\0" in name or name in files or mode not in ("100644", "100755")):
            raise ValueError(f"unsupported or duplicate reading file: {name}")
        size = row["bytes"]
        oid, digest = row["git_blob_sha1"], row["sha256"]
        if (type(size) is not int or size < 0 or not re.fullmatch(r"[0-9a-f]{40}", oid)
                or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            raise ValueError(f"invalid file metadata: {name}")
        files[name] = (name, size, oid, digest, mode)
    for directory in DIRECTORIES:
        if not any(name.startswith(directory) for name in files):
            raise ValueError(f"missing reading directory in delivery manifest: {directory}")
    return [files[name] for name in sorted(files)]


def download_verified(commit, entry):
    name, size, expected_oid, expected_digest, mode = entry
    data = get(f"{RAW}/{commit}/{quote(name)}")
    oid = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
    if (len(data) != size or oid != expected_oid
            or hashlib.sha256(data).hexdigest() != expected_digest):
        raise ValueError(f"file verification failed: {name}")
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
    total = sum(entry[1] for entry in files)
    print(f"{commit}: {len(files)} verified files, {total:,} bytes")
    print(f"{output}: {output.stat().st_size:,} bytes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", help="full commit SHA (default: resolve main once)")
    parser.add_argument("--output", type=Path, default=Path("riemann-reader.zip"),
                        help="local ZIP to create or replace (default: riemann-reader.zip)")
    args = parser.parse_args()
    commit = args.commit if args.commit is not None else resolve_main()
    if not re.fullmatch(r"[0-9a-fA-F]{40}", commit):
        parser.error("--commit must be a full 40-digit Git commit SHA")
    write_archive(commit.lower(), args.output)


if __name__ == "__main__":
    main()
