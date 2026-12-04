#!/usr/bin/env python3
"""Match the original source and build-cache inventory, and verify the Main archive."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import urllib.request

BASELINE = "b32465bf0a42b702d7834fbb5f983fe413fa5aa6"
PROJECT = "project/lean/original"
SOURCE = "b41b516b1f7baee4d83ced235ecc71fd43c97695"
CACHED_SOURCE = "24df20b62d9976ccd20da819bc20b16f808f0fdd"
CHALLENGE_BLOB = "9677ace64b3a5e8b1a571d82d52ee13c53b08026"
INPUTS = {
    "src": SOURCE,
    "lean-toolchain": "a8afa7d1b02d96f0671eba854a8dc4b416beb473",
    "lake-manifest.json": "b4d1ec31575a26b2159ec3a262b482bc051f3f6f",
    "lakefile.toml": "07e85dc8afcf28b4885a8f092154c8b74c8cf800",
}
SERVICE = "https://rh-cache.taucetiproject.org"
PUBLICATION = "e50d09817ad81469f737e8f637561e6ccf86c670"
MANIFEST = f"{SERVICE}/bootstrap/{PUBLICATION}/modules.jsonl.gz"
ARTIFACTS = f"{SERVICE}/artifacts/leanprover-community/riemann-hypothesis"
MANIFEST_SHA256 = "292caa386a620d935cfc736b56fcceaab9fe7073086693b62e899c1ee4725f04"
HEADER = {
    "schema": 1,
    "source_tree": CACHED_SOURCE,
    "toolchain": "leanprover/lean4:v4.33.1",
    "map_sha256": "fed2443b161bd8194d9507e5c9c0e555b865dbba6963a0d57172723a439e6941",
    "modules": 175187,
}


def verify(condition, message):
    if not condition:
        raise SystemExit(message)


def download(url, maximum):
    request = urllib.request.Request(url, headers={"User-Agent": "RiemannHypothesisCache/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response:
        data = response.read(maximum + 1)
    verify(len(data) <= maximum, f"Unexpected download size for {url}")
    return data


def source_modules(repo):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    for name, expected in INPUTS.items():
        actual = git("rev-parse", f"{BASELINE}:{PROJECT}/{name}").strip().decode("ascii")
        verify(actual == expected, f"Baseline Git object mismatch for {name}")

    # Reconstruct the cache publisher's root tree with the single added Challenge.
    # Git tree ordering compares a directory as if its name ended with a slash.
    entries = []
    for line in git("ls-tree", "-z", SOURCE).split(b"\0")[:-1]:
        metadata, name = line.split(b"\t", 1)
        mode, kind, oid = metadata.split()
        entries.append((name + (b"/" if kind == b"tree" else b""),
                        mode.lstrip(b"0") + b" " + name + b"\0" + bytes.fromhex(oid.decode())))
    entries.append((b"Challenge.lean", b"100644 Challenge.lean\0" + bytes.fromhex(CHALLENGE_BLOB)))
    tree = b"".join(entry for _, entry in sorted(entries))
    with_header = b"tree " + str(len(tree)).encode() + b"\0" + tree
    verify(hashlib.sha1(with_header).hexdigest() == CACHED_SOURCE, "Frozen cache tree does not match")
    paths = git("ls-tree", "-r", "-z", "--name-only", SOURCE).decode().split("\0")[:-1]
    verify(all(path.endswith(".lean") for path in paths), "Unexpected non-Lean path in src")
    modules = {path[:-5].replace("/", ".") for path in paths}
    verify(len(paths) == len(modules) == HEADER["modules"], "Unexpected or ambiguous source paths")
    return modules


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Git repo containing the archive baseline")
    args = parser.parse_args()
    remaining = source_modules(args.repo)
    packed = download(MANIFEST, 16 * 1024 * 1024)
    verify(hashlib.sha256(packed).hexdigest() == MANIFEST_SHA256, "Published manifest checksum mismatch")
    main_archive = None
    with gzip.GzipFile(fileobj=io.BytesIO(packed)) as stream:
        verify(json.loads(next(stream)) == HEADER, "Published manifest header mismatch")
        for line in stream:
            module, _, filename, checksum = json.loads(line)
            verify(module in remaining, f"Duplicate or non-archive module {module}")
            remaining.remove(module)
            if module == "Main":
                main_archive = filename, checksum
    verify(not remaining and main_archive, f"Manifest omits {len(remaining)} modules")
    filename, checksum = main_archive
    data = download(f"{ARTIFACTS}/{Path(filename).stem}.art", 1024 * 1024)
    verify(hashlib.sha256(data).hexdigest() == checksum, "Main artifact checksum mismatch")
    print(f"Archive baseline {BASELINE} matches all four published Git inputs.")
    print(f"All {HEADER['modules']:,} source modules match cache list SHA-256 {MANIFEST_SHA256}.")
    print(f"Main artifact verified: {len(data):,} bytes, SHA-256 {checksum}.")


if __name__ == "__main__":
    main()
