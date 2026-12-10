#!/usr/bin/env python3
"""Use the Lean 4.33.1 distribution's leantar to check compiled bytes in a PR #1 batch."""
import argparse
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from verify_artifact import ROOT, check, verify


RELEASE_SHA256 = "890afd185370f85666025b883914ab4f4b339136f8c96167b69cfb62aecaf235"
LEANTAR_SHA256 = "06d613dffd2a6fd996b095bfd835c2bb720886f9eb7e13ed2adddd7df4507bf3"


def verify_checkpoint(archive, checkpoint, leantar, trace_rows):
    prefix = ROOT + checkpoint + "/"
    products = json.loads(archive.read(prefix + "products.json"))
    matched_bytes = Counter()
    identical_traces = 0
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        jobs = []
        locations = {}
        for index, (name, row) in enumerate(sorted(products.items())):
            work = root / str(index)
            lib, ir = work / "lib", work / "ir"
            lib.mkdir(parents=True)
            ir.mkdir()
            ltar = work / row["archive"]
            ltar.write_bytes(archive.read(prefix + "stage/" + row["archive"]))
            jobs.append({"file": str(ltar), "hash": row["depHash"], "base": [str(lib), str(ir)]})
            stem = name.rsplit(".", 1)[-1]
            locations[name] = {"olean": lib / (stem + ".olean"), "ilean": lib / (stem + ".ilean"),
                               "c": ir / (stem + ".c"), "trace": lib / (stem + ".trace")}
        subprocess.run([leantar, "--jobs", "2", "-f", "-x", "-j", "-"], cwd=root,
                       input=json.dumps(jobs), text=True, check=True,
                       env={**os.environ, "RUST_MIN_STACK": str(64 * 1024 * 1024)})
        for name, row in sorted(products.items()):
            paths = locations[name]
            for facet in ("olean", "ilean", "c"):
                data = paths[facet].read_bytes()
                actual = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                check(actual == row["facets"][facet], name + " unpacked " + facet)
                matched_bytes[facet] += len(data)
            raw = paths["trace"].read_bytes()
            trace = json.loads(raw)
            check(trace.get("schemaVersion") == "2025-09-10" and trace.get("depHash") == row["depHash"]
                  and trace.get("outputs") == row["trace_outputs"] and not trace.get("synthetic"),
                  name + " unpacked trace fields")
            actual_sha = hashlib.sha256(raw).hexdigest()
            original_sha = row["original_trace_sha256"]
            identical_traces += actual_sha == original_sha
            trace_rows.append({"checkpoint": checkpoint, "module": name, "original_trace_sha256": original_sha,
                               "unpacked_trace_sha256": actual_sha, "unpacked_fields": sorted(trace),
                               "log_levels": dict(Counter(item["level"] for item in trace.get("log", [])))})
    return {"checkpoint": checkpoint, "modules": len(products), "facet_bytes": dict(matched_bytes),
            "trace_dep_hash_and_outputs_match": len(products), "trace_bytes_match_original": identical_traces}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--artifact", required=True, type=Path)
    p.add_argument("--sha256", required=True, help="independently obtained Actions ZIP digest")
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--leantar", required=True, type=Path)
    p.add_argument("--resume-at", default=0, type=int)
    p.add_argument("--traces", type=Path, help="write deterministic per-module JSON Lines (.gz)")
    args = p.parse_args()
    try:
        binary = args.leantar.resolve()
        check(hashlib.sha256(binary.read_bytes()).hexdigest() == LEANTAR_SHA256, "unexpected leantar binary")
        report = verify(args.artifact, args.sha256, args.manifest, args.resume_at)
        rows = []
        with ZipFile(args.artifact) as archive:
            checkpoints = json.loads(archive.read(ROOT + "receipt.json"))["checkpoints"]
            groups = [verify_checkpoint(archive, cp["path"], binary, rows) for cp in checkpoints]
        report.update({"lean_release_sha256": RELEASE_SHA256, "leantar_sha256": LEANTAR_SHA256,
                       "leantar_version": subprocess.check_output([binary, "--version"], text=True).strip(),
                       "groups": groups, "facets_checked": 3 * len(rows),
                       "trace_fields_matched": len(rows),
                       "trace_bytes_equal_original": sum(g["trace_bytes_match_original"] for g in groups)})
        if args.traces:
            lines = "".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in rows)
            # Filename and mtime must not affect the compressed audit ledger.
            with args.traces.open("wb") as f:
                with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as gz:
                    gz.write(lines.encode("utf-8"))
            report["trace_rows_uncompressed_sha256"] = hashlib.sha256(lines.encode("utf-8")).hexdigest()
    except (OSError, EOFError, BadZipFile, KeyError, IndexError, TypeError, ValueError, subprocess.SubprocessError) as exc:
        print(json.dumps({"passed": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
