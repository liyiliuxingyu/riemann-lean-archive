#!/usr/bin/env python3
"""Freeze a deterministic window of qualified candidate modules from the two Git commits."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess


def sha(data):
    return hashlib.sha256(data).hexdigest()


def freeze(git_dir, selector_path, start, count):
    spec = importlib.util.spec_from_file_location("import_sample_selection", selector_path)
    selector = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(selector)
    closures, changes, dependencies, _ = selector.eligible_inputs(git_dir)
    if len(closures) != 1570 or not 0 <= start < len(closures) or not 1 <= count <= 128:
        raise ValueError("Expected 1,570 eligible targets and a window of at most 128")
    # Delay the eight separately examined modules to avoid counting their first build twice.
    eight = {record["module"] for record in json.loads(selector_path.with_name("sample.json").read_text())["selected"]}
    if len(eight) != 8 or not eight <= closures.keys():
        raise ValueError("The eight comparison modules must belong to the fixed selection")
    ordered = sorted(closures, key=lambda n: (n in eight, len(closures[n]), sha(n.encode()), n))
    targets = ordered[start:start + count]
    all_modules = set(targets).union(*(closures[n] for n in targets))

    def blob(revision, path):
        return subprocess.check_output(["git", "--git-dir", str(git_dir), "show", revision + ":" + path])

    def oid(data):
        return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

    modules = {}
    for name in sorted(all_modules):
        path = selector.SRC + name.replace(".", "/") + ".lean"
        old, new = (blob(rev, path) for rev in (selector.BASE, selector.CANDIDATE))
        record = {"baseline_blob": oid(old), "candidate_blob": oid(new), "imports": sorted(dependencies.get(name, ()))}
        if name in targets:
            audit = changes[name]
            indices = audit["removed_lines"]
            lines = old.splitlines(keepends=True)
            kept = {line.strip() for line in new.splitlines()}
            removed = set(indices)
            if (path != audit["path"] or sha(old) != audit["before_sha256"] or sha(new) != audit["after_sha256"]
                    or not indices or len(indices) != len(removed) or min(indices) < 1 or max(indices) > len(lines)
                    or b"".join(line for i, line in enumerate(lines, 1) if i not in removed) != new
                    or any(not lines[i-1].strip().startswith(b"import ") or lines[i-1].strip() not in kept for i in indices)):
                raise ValueError(f"Expected only duplicated imports removed: {name}")
            record.update(removed_lines=indices, prerequisites=closures[name])
        elif old != new:
            raise ValueError(f"Changed transitive prerequisite: {name}")
        if not set(record["imports"]) <= all_modules:
            raise ValueError(f"Missing project dependency: {name}")
        modules[name] = record
    return {"baseline": selector.BASE, "candidate": selector.CANDIDATE, "source_index_sha256": selector.INDEX_SHA,
            "changes_sha256": selector.MANIFEST_SHA, "population": len(ordered),
            "ordered_population_sha256": sha(("\n".join(ordered)+"\n").encode()), "start": start,
            "next_start": start + len(targets), "targets": targets, "modules": modules}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("git_dir", type=Path)
    p.add_argument("selector", type=Path, help="original import-sample/select_sample.py with its sample.json alongside")
    p.add_argument("output", type=Path)
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--count", type=int, default=128)
    args = p.parse_args()
    result = freeze(args.git_dir, args.selector, args.start, args.count)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(f"{len(result['targets'])} changed targets; {len(result['modules'])-len(result['targets'])} unchanged prerequisites")
