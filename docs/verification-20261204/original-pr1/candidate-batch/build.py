#!/usr/bin/env python3
"""Build candidate project modules from empty local state and cold-restore each checkpoint."""
import argparse
import json
import gzip
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from prepare import HERE, PLAN, shared_driver, source_path, upstream

native = shared_driver("slice")
pins = upstream.PINS
config = {k: upstream.CANDIDATE["files"][k] for k in upstream.CONFIG}
files = {**config, **{source_path(n): m["candidate_blob"] for n, m in PLAN["modules"].items()}}
native.PINS = {**pins, "versions": {"candidate": {"files": files}}}


def run(project, work, output, resume_at):
    revs = native.verify_project(project)
    output.mkdir(parents=True, exist_ok=False)
    work.mkdir(parents=True, exist_ok=False)
    logs = output / "logs"
    logs.mkdir()
    source = work / "source"
    native.mirror(project, source)
    observed = {"passed": False, "commits": [PLAN["baseline"], PLAN["candidate"]], "external_revisions": revs,
                "lean_commit": pins["lean_commit"], "original_config_blobs": config,
                "batch_sha256": native.digest(HERE / "batch.json"), "commands": [], "checkpoints": []}
    shutil.copyfile(HERE / "batch.json", output / "batch.json")
    if resume_at not in range(0, len(PLAN["targets"]), 16):
        raise ValueError("Resume offset must be a checkpoint boundary within this manifest")
    targets = PLAN["targets"][resume_at:]
    observed["resume_offset_in_manifest"] = resume_at
    built, initial_reuses, cold, external_replayed = set(), set(), set(), set()

    def save():
        observed["counts"] = {"planned_changed": len(targets), "changed_source_compiled": len(built.intersection(targets)),
            "unchanged_project_source_compiled": len(built.difference(targets)), "changed_cold_restored": len(cold.intersection(targets)),
            "unchanged_project_cold_restored_unique": len(cold.difference(targets)), "initial_project_cache_only_observed": len(initial_reuses - built),
            "distinct_mathlib_module_names_replayed_in_build_logs": len(external_replayed)}
        native.save_json(output / "receipt.json", observed)

    def lake(cwd, label, args, expected=0):
        env = dict(os.environ, LAKE_CACHE_DIR=str(cwd / ".lake/cache"), LAKE_RESTORE_ARTIFACTS="true")
        env.pop("LAKE_ARTIFACT_CACHE", None)
        begin = time.monotonic()
        p = subprocess.run(["lake", *map(str, args)], cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        path = logs / (label + ".log.gz")
        with gzip.open(path, "wt") as f:
            f.write(p.stdout)
        observed["commands"].append({"step": label, "exit": p.returncode, "seconds": round(time.monotonic()-begin, 2),
                                     "log": str(path.relative_to(output)), "argv": list(map(str, args))})
        save()
        print(label, p.returncode, flush=True)
        if p.returncode != expected:
            raise RuntimeError(label + ": " + p.stdout[-2400:])
        return p.stdout

    def closure(names):
        return sorted(set(names).union(*(PLAN["modules"][n]["prerequisites"] for n in names)))

    def verify_stage(checkpoint, names, stage, versions):
        # Lake's stock stage consumes the registered artifacts in this project's isolated cache.
        mapping = checkpoint / "full.jsonl"
        lake(source, checkpoint.name+"-map", ["--rehash", "build", *("+"+n+":ltar" for n in names), "-o", mapping])
        registered = native.read_map(mapping)
        artifacts = source / ".lake/cache/artifacts"
        artifacts.mkdir(parents=True, exist_ok=True)
        rows = {}
        for name in names:
            prefix = native.module_path(name)
            archive = source / ".lake/build/ir" / prefix.with_suffix(".ltar")
            dep = versions[name]["depHash"]
            filename = registered[dep]
            if archive.with_suffix(".ltar.hash").read_text().strip()+".ltar" != filename or filename in rows.values():
                raise ValueError("Invalid project archive key: "+name)
            shutil.copyfile(archive, artifacts / filename)
            rows[dep] = filename
        extra = {k:v for k,v in registered.items() if k not in rows}
        if extra:
            lock = source / ".lake/packages" / native.PACKAGE_LOCK
            trace = json.loads(lock.with_suffix(".json.trace").read_text())
            if extra != {trace["depHash"]:trace["outputs"]} or trace["outputs"] != lock.with_suffix(".json.hash").read_text().strip()+".art":
                raise ValueError("Unexpected extra native Lake artifacts")
            shutil.copyfile(lock, artifacts / trace["outputs"])
        lake(source, checkpoint.name+"-stage", ["cache", "stage", mapping, stage])
        if native.read_map(stage / "outputs.jsonl") != registered or {p.name for p in stage.iterdir()} != {"outputs.jsonl", *registered.values()}:
            raise ValueError("Incomplete native checkpoint")
        hashes = {p.name:native.digest(p) for p in sorted(stage.iterdir())}
        for name in names:
            archive = source / ".lake/build/ir" / native.module_path(name).with_suffix(".ltar")
            if native.digest(archive) != hashes[rows[versions[name]["depHash"]]]:
                raise ValueError("Staged archive bytes differ from compiler output: "+name)
        (checkpoint / "SHA256SUMS").write_text("".join(f"{v}  stage/{k}\n" for k,v in hashes.items()))
        return rows

    required = set(closure(targets))
    save()
    no_build = ["--no-build", "--rehash", "-v", "build"]
    for start in range(0, len(targets), 16):
        group = targets[start:start+16]
        names = closure(group)
        cp = output / f"checkpoint-{PLAN['start']+resume_at+start:04}"
        cp.mkdir()
        for i in range(0, len(group), 2):
            pair = closure(group[i:i+2])
            log = lake(source, f"{cp.name}-{i:02}-compile", ["--rehash", "-v", "build", *("+"+n+":ltar" for n in pair)])
            pending = set(pair) - built
            new_builds = {n for n in pending if native.event(log, "Built", n)}
            initial_reuses.update(n for n in pending if native.event(log, "Unpacked", n) or native.event(log, "Replayed", n))
            built.update(new_builds)
            if pending != new_builds:
                save()
                raise ValueError(f"Missing native source-build events: {sorted(pending-new_builds)}")
            external_replayed.update(re.findall(r"(?m)\] Replayed (Mathlib(?:\.[\w']+)*)\s*$",log))
            save()
        versions = {n:native.module_products(source,n) for n in names}
        archives = verify_stage(cp,names,cp/"stage",versions)
        fresh = work / (cp.name+"-different-path")
        native.mirror(project,fresh)
        if (fresh/".lake/build").exists() or (fresh/".lake/cache").exists():
            raise ValueError("Expected empty restore project")
        requests = [*no_build,*("+"+n for n in names)]
        # Hide the build and private cache used to create the checkpoint throughout recovery.
        active_trees = [source / ".lake" / part for part in ("build", "cache")]
        for tree in active_trees:
            tree.rename(work / ("held-" + tree.name))
        lake(fresh,cp.name+"-cold-negative",requests,3)
        lake(fresh,cp.name+"-unstage",["cache","unstage",cp/"stage"])
        restored = lake(fresh,cp.name+"-cold-restore",requests)
        for n in names:
            if not native.event(restored,"Unpacked",n) or native.event(restored,"Built",n) or native.module_products(fresh,n)!=versions[n]:
                raise ValueError("Cold recovery differs from the native build: "+n)
        for tree in active_trees:
            (work / ("held-" + tree.name)).rename(tree)
        cold.update(names)
        native.save_json(cp/"products.json",{n:{"changed":n in group, "git_blob":PLAN["modules"][n]["candidate_blob"],
                         "archive":archives[versions[n]["depHash"]],
                         "original_trace_sha256": native.digest(source / ".lake/build/lib/lean" / native.module_path(n).with_suffix(".trace")),
                         **versions[n]} for n in names})
        observed["checkpoints"].append({"path":cp.name,"targets":len(group),"restored_project_modules":len(names),
                "stage_inventory_sha256":native.digest(cp/"SHA256SUMS"),"products_sha256":native.digest(cp/"products.json")})
        save()
        shutil.rmtree(fresh)
    if built != required or built != cold:
        raise ValueError("Unverified project modules")
    observed["passed"] = True
    save()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("project","work","output"):
        p.add_argument("--"+arg,type=Path,required=True)
    p.add_argument("--resume-at",type=int,default=0,help="offset within batch.json; must start on a 16-target boundary")
    args = p.parse_args()
    run(args.project.resolve(),args.work.resolve(),args.output.resolve(),args.resume_at)
