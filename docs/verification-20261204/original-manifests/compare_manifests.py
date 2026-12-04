#!/usr/bin/env python3
"""Compare the pinned HF and two MIT SHA-256 manifests without loading any olean."""
import argparse
import hashlib
import json
import re
import sys
import tempfile
import urllib.request
from collections import Counter
from itertools import combinations
from pathlib import Path

HF_REV = "9036e64326acf4acfae159b96664e9708445c1d1"
HF = f"https://huggingface.co/datasets/JackMcCarthy/riemann-hypothesis-build/resolve/{HF_REV}"
MIT = "https://math.mit.edu/~drew/grh"
# Digest and size pin the downloaded *manifest*, not the compiled files.
INPUTS = {
    "hf": ("hf.sha256", f"{HF}/olean-manifest.sha256",
           "fb3609ad73a17102e6e3e2346c5358a9c0957bcf5945442a7e5ffaa00c441ff5", 64388496,
           ".lake/build/lib/lean/"),
    "mit_original": ("mit-original.sha256", f"{MIT}/project-oleans.sha256",
                     "375cbee2fc3fc0f5088ef2e6dc9a5ac5530924310dc62422ec65aac9dc4c1d25", 28865695,
                     "./"),
    "mit_sandbox": ("mit-sandbox.sha256", f"{MIT}/sandbox-project-oleans.sha256",
                    "51319e37e06fd80dc16cdbe3380e13967603cc36d529389f835ca48076c24859", 28865695,
                    "./"),
}
LINE = re.compile(rb"([0-9a-f]{64})  ([^\r\n]+)\n")
SAMPLE = "Main.olean"


def retrieve(path, url, offline, expected_hash, expected_size):
    if path.exists():
        return
    if offline:
        raise ValueError(f"missing offline input: {path}")
    partial = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            partial = Path(tmp.name)
            size = 0
            digest = hashlib.sha256()
            with urllib.request.urlopen(url, timeout=120) as response:
                while chunk := response.read(1 << 20):
                    size += len(chunk)
                    if size > expected_size:
                        raise ValueError(f"download exceeds pinned size: {url}")
                    digest.update(chunk)
                    tmp.write(chunk)
        if (size, digest.hexdigest()) != (expected_size, expected_hash):
            raise ValueError(f"download does not match pinned fingerprint: {url}")
        partial.replace(path)
    finally:
        if partial is not None:
            partial.unlink(missing_ok=True)


def read_manifest(path, prefix, source, expected_hash, expected_size):
    digest = hashlib.sha256()
    length = 0
    oleans = {}
    ileans = set()
    with path.open("rb") as stream:
        for number, line in enumerate(stream, 1):
            length += len(line)
            digest.update(line)
            match = LINE.fullmatch(line)
            if match is None:
                raise ValueError(f"{path}:{number}: unexpected checksum record")
            name = match[2].decode("utf-8")
            if not name.startswith(prefix):
                raise ValueError(f"{path}:{number}: unrecognized prefix")
            name = name[len(prefix):]
            if any(part in ("", ".", "..") for part in name.split("/")):
                raise ValueError(f"{path}:{number}: noncanonical project path")
            if name.endswith(".olean") and name not in oleans:
                oleans[name] = match[1].decode("ascii")
            elif source == "hf" and name.endswith(".ilean") and name not in ileans:
                ileans.add(name)
            else:
                raise ValueError(f"{path}:{number}: unexpected extension or duplicate: {name}")
    if (digest.hexdigest(), length) != (expected_hash, expected_size):
        raise ValueError(f"manifest fingerprint mismatch: {path} ({digest.hexdigest()}, {length})")
    if source == "hf" and {s[:-6] for s in oleans} != {s[:-6] for s in ileans}:
        raise ValueError("HF .ilean records and .olean records have different module stems")
    return oleans, {"sha256": digest.hexdigest(), "bytes": length,
                    "olean": len(oleans), "ilean": len(ileans)}


def path_digest(names):
    """SHA-256 of sorted, normalized UTF-8 relative paths, each followed by LF."""
    digest = hashlib.sha256()
    for name in names:
        digest.update(name.encode("utf-8") + b"\n")
    return digest.hexdigest()


def compare(folder, offline, tsv):
    folder.mkdir(parents=True, exist_ok=True)
    tables = {}
    report = {"inputs": {}, "pairwise": {}}
    for source, (filename, url, fingerprint, size, prefix) in INPUTS.items():
        path = folder / filename
        retrieve(path, url, offline, fingerprint, size)
        tables[source], stats = read_manifest(path, prefix, source, fingerprint, size)
        report["inputs"][source] = {"url": url, **stats,
                                    "module_paths_sha256": path_digest(sorted(tables[source]))}

    all_names = sorted(set().union(*(m.keys() for m in tables.values())))
    common = sorted(set.intersection(*(set(m) for m in tables.values())))
    report["union_count"] = len(all_names)
    report["intersection_count"] = len(common)
    partitions = Counter()
    for name in common:
        a, b, c = (tables[k][name] for k in INPUTS)
        key = ("all_equal" if a == b == c else "only_mit_pair_equal" if b == c
               else "only_hf_and_original_equal" if a == b
               else "only_hf_and_sandbox_equal" if a == c else "all_distinct")
        partitions[key] += 1
    report["three_way_partition_on_intersection"] = dict(sorted(partitions.items()))

    for first, second in combinations(tables, 2):
        left, right = tables[first], tables[second]
        shared = sorted(left.keys() & right.keys())
        different = [name for name in shared if left[name] != right[name]]
        pair = {
            "only_first_count": len(left.keys() - right.keys()),
            "only_second_count": len(right.keys() - left.keys()),
            "shared_count": len(shared), "equal_hash": len(shared) - len(different),
            "different_hash": len(different), "different_paths_sha256": path_digest(different),
        }
        if len(different) <= 10:
            pair["different_modules"] = {
                name: {k: d.get(name) for k, d in tables.items()} for name in different}
        report["pairwise"][first + "__" + second] = pair
    report["Main.olean"] = {k: d.get(SAMPLE) for k, d in tables.items()}
    if tsv is not None:
        with tsv.open("w", encoding="utf-8", newline="\n") as report_file:
            print("path", *tables, sep="\t", file=report_file)
            for name in all_names:
                values = [d.get(name, "-") for d in tables.values()]
                if len(set(values)) != 1:
                    print(name, *values, sep="\t", file=report_file)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, help="cache the three manifests here")
    parser.add_argument("--offline", action="store_true", help="use only existing input files")
    parser.add_argument("--differences-tsv", type=Path, help="optional detailed per-path output")
    args = parser.parse_args()
    if args.offline and args.input_dir is None:
        parser.error("--offline requires --input-dir")
    with tempfile.TemporaryDirectory(prefix="grh-manifests-") as tmp:
        result = compare(args.input_dir or Path(tmp), args.offline, args.differences_tsv)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
