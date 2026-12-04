#!/usr/bin/env python3
"""Materialize and verify the fixed PR #1 source slice and its external lockfile."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.parse import quote

PINS = json.loads(Path(__file__).with_name("slice-inputs.json").read_text())
CANDIDATE = PINS["versions"]["candidate"]
BASELINE = PINS["versions"]["baseline"]
CONFIG = ("lean-toolchain", "lake-manifest.json", "lakefile.toml")


def fetch_blob(commit, path, expected):
    url = f"https://raw.githubusercontent.com/{PINS['repository']}/{commit}/project/lean/original/{quote(path)}"
    data = subprocess.check_output(["curl", "--fail", "--silent", "--show-error", "--location",
                                    "--retry", "3", "--max-time", "180", url])
    actual = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
    if actual != expected:
        raise ValueError(f"Wrong Git blob for {commit}:{path}: {actual} != {expected}")
    return data


def sources(project):
    project.mkdir(parents=True, exist_ok=False)
    for path, oid in CANDIDATE["files"].items():
        data = fetch_blob(CANDIDATE["commit"], path, oid)
        if path in CONFIG and BASELINE["files"][path] != oid:
            raise ValueError(f"Configuration differs across the pinned endpoints: {path}")
        dest = project / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    if sum(1 for _ in (project / "src").rglob("*.lean")) != 10:
        raise ValueError("Expected ten candidate Lean modules")
    for path, oid in BASELINE["files"].items():
        fetch_blob(BASELINE["commit"], path, oid)
    print(f"{CANDIDATE['commit']}: ten source blobs and three configuration blobs verified.")
    print(f"{BASELINE['commit']}: nine existing source blobs and three configuration blobs verified.")


def dependencies(project):
    lock_data = (project / "lake-manifest.json").read_bytes()
    lock_oid = hashlib.sha1(f"blob {len(lock_data)}\0".encode() + lock_data).hexdigest()
    if lock_oid != CANDIDATE["files"]["lake-manifest.json"]:
        raise ValueError("Unexpected lake-manifest.json Git object")
    lock = json.loads(lock_data)
    if (len(lock["packages"]) != 9
            or {d["name"]: d["rev"] for d in lock["packages"]} != PINS["packages"]):
        raise ValueError("Expected nine locked external packages")
    for package in lock["packages"]:
        dest = project / lock["packagesDir"] / package["name"]
        dest.mkdir(parents=True, exist_ok=False)
        git = ["git", "-C", str(dest)]
        subprocess.run([*git, "init", "--quiet"], check=True)
        subprocess.run([*git, "remote", "add", "origin", package["url"]], check=True)
        subprocess.run([*git, "fetch", "--quiet", "--depth=1", "--no-tags", "origin", package["rev"]], check=True)
        subprocess.run([*git, "checkout", "--quiet", "--detach", package["rev"]], check=True)
        actual = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
        if actual != package["rev"]:
            raise ValueError(f"Wrong commit for {package['name']}: {actual}")
        print(f"{package['name']} {actual} {package['url']}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("sources", "dependencies"))
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    (sources if args.step == "sources" else dependencies)(args.project)
