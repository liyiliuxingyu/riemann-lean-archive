#!/usr/bin/env python3
"""Recheck the compact Comparator receipts without rebuilding or running a kernel."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from zipfile import BadZipFile, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = 48546471916
SOURCE = "a8065bb75e8aa3830094518a1783f4e9fb394ab5"
CHECKERS = [
    ("nanoda_configured", "nanoda"), ("lean_paranoid", "Lean paranoid"),
    ("lean4lean", "lean4lean"), ("nanoda_paranoid", "nanoda"),
    ("con_leche", "con-leche"), ("con_ron", "con-ron"), ("lean_default", "Lean default"),
]


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def check_public(path, original, expected):
    with path.open("rb") as f:
        require(path.stat().st_size == original["compressed_bytes"] and
                hashlib.file_digest(f, "sha256").hexdigest() == original["compressed_sha256"],
                f"compressed input differs: {path}")
    h, size = hashlib.sha256(), 0
    with subprocess.Popen(["zstd", "-qdc", "--", path], stdout=subprocess.PIPE) as p:
        for chunk in iter(lambda: p.stdout.read(1 << 20), b""):
            h.update(chunk)
            size += len(chunk)
        require(p.wait() == 0, f"decompression failed: {path}")
    require({"bytes": size, "sha256": h.hexdigest()} == expected, f"export differs: {path}")


def verify(folder, public_dir=None):
    receipt = json.loads((folder / "receipt.json").read_bytes())
    require(receipt["source_commit"] == SOURCE and receipt["run_id"] == RUN and
            receipt["run_attempt"] == 1 and receipt["conclusion"] == "success", "run identity")
    source = "project/lean/compact/"
    inputs = receipt["input_objects"]
    required = {source + name for name in ("src", "Challenge.lean", "comparator.json",
                                          "lake-manifest.json", "lakefile.toml", "lean-toolchain")}
    required.update({".github/workflows/compact-comparator.yml", "docs/compact-comparator/run.sh"})
    require(inputs.keys() == required, "input object inventory")
    tree = subprocess.check_output(["git", "ls-tree", "HEAD", "--", *sorted(required)], cwd=ROOT, text=True)
    objects = {line.split("\t")[1]: line.split()[2] for line in tree.splitlines()}
    require(inputs == objects, "current Comparator input objects differ from the accepted run")

    spans = receipt["transfer_log"]
    jobs = spans["jobs"]
    require(spans["file"] == "transfer.log" and jobs["export"]["id"] == 149151834451
            and jobs["verify"]["id"] == 149292918819, "transfer provenance")
    transfer = [s.split(" ", 1)[1] for s in (folder / "transfer.log").read_text().splitlines()]
    require(len(transfer) == sum(last-first+1 for j in jobs.values() for first, last in j["ranges"]),
            "transfer excerpt length")
    artifacts = receipt["artifacts"]
    require(set(artifacts) == {"exports", "export_evidence", "verify_evidence"}, "artifact list")
    for key, item in artifacts.items():
        name, size, oid, sha = (item[k] for k in ("name", "bytes", "id", "sha256"))
        final = f"Artifact {name} has been successfully uploaded! Final size is {size} bytes. Artifact ID is {oid}"
        end = transfer.index(final)
        require(end >= 5 and transfer[end-5] == f"Uploaded bytes {size}"
                and transfer[end-3] == f"SHA256 digest of uploaded artifact is {sha}"
                and transfer[end+1].endswith(f"/actions/runs/{RUN}/artifacts/{oid}"),
                name + " upload ID, size or digest")
        if key == "exports":
            expected = f"- {name} (ID: {oid}, Size: {size}, Expected Digest: sha256:{sha})"
            require(item["download_digest_matches"] is True and item["locally_rehashed"] is False
                    and item["decompressed_exports_rehashed_in_verify_job"] is True
                    and f"  run-id: {RUN}" in transfer and "  digest-mismatch: error" in transfer
                    and transfer[transfer.index(expected)+1:transfer.index(expected)+3] ==
                    [f"SHA256 digest of downloaded artifact is {sha}", "Artifact download completed successfully."],
                    "outer ZIP transfer mismatch")
            continue
        job = key.split("_")[0]
        path = folder / f"{job}-evidence.zip"
        require(item["locally_rehashed"] is True and path.stat().st_size == size
                and hashlib.sha256(path.read_bytes()).hexdigest() == sha,
                name + " original ZIP digest")
        files = {"run.log": f"{job}-run.log", "exports.txt": "exports.txt"}
        if job == "verify":
            files["comparator.log"] = "comparator.log"
        with ZipFile(path) as archive:
            require(sorted(archive.namelist()) == sorted(files) and archive.testzip() is None, name + " ZIP")
            for member, saved in files.items():
                require(archive.read(member) == (folder / saved).read_bytes(), name + " member " + member)

    exports = receipt["exports"]
    old = json.loads((HERE.parent / "verification-20261203/evidence.json").read_bytes())
    records = old["local_export_comparison"]["inputs"]
    require(set(exports) == {"Challenge", "Main"}, "export names")
    lines = []
    for module, file in (("Challenge", "challenge.ndjson"), ("Main", "compact-solution.ndjson")):
        entry = exports[module]
        require(entry == {k: records[file][k] for k in ("bytes", "sha256")}, module + " comparison")
        lines.append(f"{entry['sha256']} {entry['bytes']} {module}\n")
        if public_dir:
            check_public(public_dir / (file + ".zst"), records[file], entry)
    report = "".join(lines).encode()
    require((folder / "exports.txt").read_bytes() == report, "exports.txt")
    build, check = ((folder / f"{job}-run.log").read_bytes() for job in ("export", "verify"))
    for log in (build, check):
        require(log.splitlines()[2] == SOURCE.encode() and report in log, "source or export log")
    require(b"Build completed successfully (9843 jobs)." in build, "build completion")
    raw = (folder / "comparator.log").read_bytes()
    require(raw in check, "Comparator output absent from verify job")
    verdict = receipt["acceptance"]
    end = "Your solution is okay!"
    require(verdict == {**{k: True for k, _ in CHECKERS}, "final_line": end}, "acceptance fields")
    log = raw.decode().splitlines()
    require([s for s in log if s.endswith(" kernel accepts the solution")] ==
            [f"{checker} kernel accepts the solution" for _, checker in CHECKERS], "kernel verdicts")
    require(log[-1] == end and log.count(end) == 1, "final acceptance")
    return dict(passed=True, run=RUN, zip_files_rehashed=2, transfer_digests_match=True,
                checks=len(CHECKERS), final_line=end, public_exports_rehashed=2 if public_dir else 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-dir", type=Path, help="also stream and verify both MIT .ndjson.zst files")
    try:
        print(json.dumps(verify(HERE / f"run-{RUN}", parser.parse_args().public_dir), indent=2))
    except (OSError, ValueError, KeyError, BadZipFile, IndexError, TypeError, subprocess.SubprocessError) as exc:
        print(json.dumps({"passed": False, "error": str(exc)}))
        sys.exit(1)
