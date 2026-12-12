#!/usr/bin/env python3
"""Prepare only the pinned batch and delegate dependency setup to the original slice."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLICE = HERE.parent / "candidate-slice"


def shared_driver(name):
    spec = importlib.util.spec_from_file_location("grh_slice_" + name, SLICE / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


upstream = shared_driver("prepare")
BATCH_FILES = {"0000": "batch.json", **{f"{i:04}": f"batch-{i:04}.json" for i in range(1, 13)}}
PLAN_FILE = HERE / BATCH_FILES[os.environ.get("GRH_BATCH", "0000")]
PLAN = json.loads(PLAN_FILE.read_text())


def source_path(name):
    return "src/" + name.replace(".", "/") + ".lean"


def sources(project, fetch=upstream.fetch_blob):
    if (upstream.BASELINE["commit"], upstream.CANDIDATE["commit"]) != (PLAN["baseline"], PLAN["candidate"]):
        raise ValueError("Batch and installer reference different commits")
    project.mkdir(parents=True, exist_ok=False)
    inputs = []
    for path in upstream.CONFIG:
        oid = upstream.CANDIDATE["files"][path]
        if upstream.BASELINE["files"][path] != oid:
            raise ValueError("Baseline and candidate configuration differ")
        inputs.append((path, oid, oid, ()))
    for name, record in PLAN["modules"].items():
        inputs.append((source_path(name), record["baseline_blob"], record["candidate_blob"], record.get("removed_lines", ())))

    def materialize(item):
        path, old_id, new_id, removed = item
        old = fetch(PLAN["baseline"], path, old_id)
        new = fetch(PLAN["candidate"], path, new_id)
        before = old.splitlines(keepends=True)
        after = {line.strip() for line in new.splitlines()}
        n = set(removed)
        if (len(n) != len(removed) or any(i < 1 or i > len(before) for i in n)
                or any(not before[i-1].strip().startswith(b"import ") or before[i-1].strip() not in after for i in n)
                or b"".join(line for i, line in enumerate(before, 1) if i not in n) != new):
            raise ValueError(f"Unexpected delta: {path}")
        dest = project / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(new)

    with ThreadPoolExecutor(max_workers=4) as pool:
        for _ in pool.map(materialize, inputs):
            pass
    print(f"Verified {len(PLAN['targets'])} changed modules and {len(PLAN['modules'])-len(PLAN['targets'])} "
          f"unchanged project prerequisites, plus all three project configuration files, at both commits.", flush=True)


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("step", choices=("sources", "dependencies"))
    arg.add_argument("project", type=Path)
    opt = arg.parse_args()
    (sources if opt.step == "sources" else upstream.dependencies)(opt.project)
