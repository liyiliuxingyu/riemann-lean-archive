#!/usr/bin/env python3
"""Check a complete archived candidate batch offline. The Actions ZIP is not rehashed."""
import argparse
from collections import Counter
import gzip
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from zipfile import BadZipFile, ZipFile, ZipInfo

sys.dont_write_bytecode = True
from verify_artifact import EVENT, ROOT, SHA256, check, closure, decode, digest, unique_rows, verify_products
from verify_unpacked import LEANTAR_SHA256, RELEASE_SHA256, verify_checkpoint


# The first workflow had one fixed plan and no GRH_BATCH variable.
FIRST_MANIFEST = "53b901a2b4e017b83566b2036964057823ca60db01be0ab15e410df3887303cb"


def check_pins(receipt, plan):
    pins = decode((Path(__file__).resolve().parent.parent / "candidate-slice/slice-inputs.json").read_bytes())
    versions = pins["versions"]
    check(all(versions[side]["commit"] == plan[side] for side in ("baseline", "candidate")),
          "source revisions differ from the pinned project")
    check(receipt["lean_commit"] == pins["lean_commit"] and receipt["external_revisions"] == pins["packages"]
          and pins["lean_archive_sha256"] == RELEASE_SHA256, "toolchain or dependency revision")
    configs = ("lean-toolchain", "lake-manifest.json", "lakefile.toml")
    for side in ("baseline", "candidate"):
        check(receipt["original_config_blobs"] == {k: versions[side]["files"][k] for k in configs},
              side + " config files")


class Checkpoint:
    """Expose one stored ZIP with the path prefix expected by the two original checkers."""
    def __init__(self, archive, name):
        self.archive = archive
        self.prefix = ROOT + name + "/"

    def read(self, path):
        check(path.startswith(self.prefix), "wrong checkpoint: " + path)
        return self.archive.read(path[len(self.prefix):])

    def infolist(self):
        return [ZipInfo(self.prefix + name) for name in self.archive.namelist()]


def check_logs(folder, receipt, plan, groups):
    # Derive the expected events independently, including multiplicity and command boundaries.
    expected, built, argv = {}, set(), {}
    # Only the runner's temporary directory is variable. Derive it from the first map.
    mapping = next((c["argv"][-1] for c in receipt["commands"] if c["step"].endswith("-map")), "")
    output = Path(mapping).parent.parent
    check(output.is_absolute() and output.name == ROOT.rstrip("/") and ".." not in output.parts,
          "checkpoint output path")
    for cp, group in groups.items():
        for i in range(0, len(group), 2):
            pair = closure(plan, group[i:i+2])
            step = f"{cp}-{i:02}-compile"
            expected[step] = Counter(("Built", n) for n in pair - built)
            argv[step] = ["--rehash", "-v", "build", *("+" + n + ":ltar" for n in sorted(pair))]
            built.update(pair)
        for op in ("map", "stage", "cold-negative", "unstage"):
            expected[cp + "-" + op] = Counter()
        names = sorted(closure(plan, group))
        expected[cp + "-cold-restore"] = Counter(("Unpacked", n) for n in names)
        path, stage = str(output / cp / "full.jsonl"), str(output / cp / "stage")
        argv[cp + "-map"] = ["--rehash", "build", *("+" + n + ":ltar" for n in names), "-o", path]
        argv[cp + "-stage"] = ["cache", "stage", path, stage]
        argv[cp + "-unstage"] = ["cache", "unstage", stage]
        cold = ["--no-build", "--rehash", "-v", "build", *("+" + n for n in names)]
        argv[cp + "-cold-negative"] = argv[cp + "-cold-restore"] = cold
    check([c["step"] for c in receipt["commands"]] == list(expected), "command sequence")
    for cmd in receipt["commands"]:
        step = cmd["step"]
        check(cmd["log"] == f"logs/{step}.log.gz" and
              cmd["exit"] == (3 if step.endswith("-cold-negative") else 0), step + " receipt")
        check(cmd["argv"] == argv[step], step + " arguments")

    sources = {ROOT + c["log"]: c["step"] for c in receipt["commands"]}
    for name in ("mathlib-cache", "mathlib-rehash", "setup"):
        sources[f"candidate-slice-evidence/{name}.log"] = None
    observed, excerpts, mathlib = {}, {}, set()
    with tarfile.open(folder / "command-logs.tar.xz", "r|xz") as logs:
        for entry in logs:
            check(entry.isfile() and entry.name not in observed, "invalid or repeated log " + entry.name)
            data = logs.extractfile(entry).read()
            if entry.name == "LOGS.json":
                inventory = unique_rows((r["source"], r) for r in decode(data))
                check(logs.next() is None, "unexpected files after LOGS.json")
                break
            observed[entry.name] = (len(data), digest(data))
            if entry.name == "candidate-slice-evidence/setup.log":
                check(data.rstrip().endswith(b"Driver exit 0") and receipt["lean_commit"].encode() in data,
                      "setup or Lean revision")
                for name, rev in receipt["external_revisions"].items():
                    check(f"{name} {rev} ".encode() in data, name + " setup revision")
            elif entry.name == "candidate-slice-evidence/mathlib-rehash.log":
                check(b"All targets up-to-date" in data, "Mathlib cache rehash")
            if entry.name.startswith(ROOT):
                step = sources[entry.name + ".gz"]
                log = data.decode()
                if step.endswith("-compile"):
                    mathlib.update(re.findall(r"(?m)\] Replayed (Mathlib(?:\.[\w']+)*)\s*$", log))
                if step.endswith("-cold-negative"):
                    check("target is out-of-date and needs to be rebuilt" in log, step + " missing negative test")
                if step.endswith("-cold-restore"):
                    check("All targets up-to-date" in log, step + " incomplete recovery")
                lines = [line for line in log.splitlines()
                         if (m := EVENT.match(line)) and m[2] in plan["modules"]]
                check(Counter(EVENT.match(line).groups() for line in lines) == expected[step], step + " events")
                if lines:
                    excerpts[step] = [f"[{step}] exit=0", *lines]
        else:
            raise ValueError("missing LOGS.json")
    check(inventory.keys() == sources.keys() and len(observed) == len(sources), "log inventory")
    for src, row in inventory.items():
        path = src.removesuffix(".gz")
        check(row["path"] == path and observed[path] == (row["bytes"], row["sha256"])
              and re.fullmatch(SHA256, row["source_sha256"])
              and (src != path or row["source_sha256"] == row["sha256"]), path + " metadata")
    events = "".join(line + "\n" for step in expected for line in excerpts.get(step, []))
    check(gzip.decompress((folder / "project-events.log.gz").read_bytes()) == events.encode(), "event excerpt")
    check(receipt["counts"]["distinct_mathlib_module_names_replayed_in_build_logs"] == len(mathlib),
          "Mathlib replay count")
    return len(observed), sum(size for size, _ in observed.values()), Counter(action for action, _ in EVENT.findall(events))


def check_upload(folder, receipt, native, modules, log_count, log_bytes, events, members):
    record = decode((folder / "archive.json").read_bytes())
    lines = [s.split(" ", 1)[1] for s in (folder / "job-events.log").read_text().splitlines()]
    expected = [f"{c['step']} {c['exit']}" for c in receipt["commands"]]
    check([s for s in lines if s.startswith("checkpoint-")] == expected, "hosted command results")
    sha, size = record["artifact_sha256"], record["artifact_bytes"]
    run, oid, name = record["run_id"], record["artifact_id"], record["artifact_name"]
    batch = f"{native['first_offset']//128:04}"
    first = native["manifest_sha256"] == FIRST_MANIFEST
    batch_env = {s.strip() for s in lines if s.strip().startswith("GRH_BATCH:")}
    check(batch_env == (set() if first else {"GRH_BATCH: " + batch}), "hosted job batch")
    check(re.fullmatch(r"[0-9a-f]{40}", record["workflow_commit"])
          and f"Uploaded bytes {size}" in lines
          and [s for s in lines if s.startswith("SHA256 digest of uploaded artifact is ")]
              == [f"SHA256 digest of uploaded artifact is {sha}"], "upload digest or size")
    check(record["workflow_commit"] in lines and record["passed"] is True and record["conclusion"] == "success"
          and name == f"original-pr1-batch-{batch}-{run}-{record['attempt']}" and sha == native["artifact_sha256"]
          and f"Artifact {name} has been successfully uploaded! Final size is {size} bytes. Artifact ID is {oid}" in lines
          and lines[-1].endswith(f"/actions/runs/{run}/artifacts/{oid}"), "upload provenance")
    for key in ("manifest_sha256", "first_offset", "end_offset_exclusive", "changed_targets",
                "built_modules", "unpacked_modules", "checkpoints"):
        check(record[key] == native[key], key + " in archive record")
    check(record["batch_logs"] == len(receipt["commands"]) and record["setup_logs"] == 3
          and record["checkpoint_members"] == members, "archive member counts")
    check(record["command_logs"] == log_count and record["log_bytes"] == log_bytes and
          record["built_events"] == events["Built"] and record["unpacked_events"] == events["Unpacked"]
          and record["project_names_sha256_sorted_utf8_lf"] == digest(("\n".join(sorted(modules)) + "\n").encode()),
          "archive module or log inventory")


def check_archive(manifest, evidence, leantar=None):
    frozen = manifest.read_bytes()
    plan = decode(frozen)
    targets, modules = plan["targets"], plan["modules"]
    check(targets and len(set(targets)) == len(targets) == plan["next_start"] - plan["start"]
          and closure(plan, targets) == modules.keys(), "frozen plan")
    groups = {f"checkpoint-{plan['start']+i:04}": targets[i:i+16] for i in range(0, len(targets), 16)}
    receipt = decode((evidence / "receipt.json").read_bytes())
    check_pins(receipt, plan)
    check(receipt["passed"] is True and receipt["resume_offset_in_manifest"] == 0
          and receipt["batch_sha256"] == digest(frozen)
          and receipt["commits"] == [plan["baseline"], plan["candidate"]], "batch identity")
    counts = receipt["counts"]
    check(counts["changed_source_compiled"] == counts["changed_cold_restored"] ==
          counts["planned_changed"] == len(targets)
          and counts["unchanged_project_source_compiled"] == counts["unchanged_project_cold_restored_unique"]
          == len(modules)-len(targets) and counts["initial_project_cache_only_observed"] == 0, "batch counts")
    log_count, log_bytes, events = check_logs(evidence, receipt, plan, groups)

    # Preserve the published locations of the first batch's native receipt and traces.
    first = digest(frozen) == FIRST_MANIFEST
    native_file = evidence.parent / "receipt-0000.json" if first else evidence / "native-receipt.json"
    ledger_file = evidence.parent / "traces-0000.jsonl.gz" if first else evidence / "native-traces.jsonl.gz"
    native = decode(native_file.read_bytes())
    ledger = gzip.decompress(ledger_file.read_bytes())
    traces = [decode(line) for line in ledger.splitlines()]
    check(native["passed"] is True and native["manifest_sha256"] == digest(frozen)
          and native["first_offset"] == plan["start"] and native["end_offset_exclusive"] == plan["next_start"]
          and native["changed_targets"] == len(targets) and native["checkpoints"] == len(groups)
          and native["built_modules"] == native["unpacked_modules"] == len(modules)
          and native["lean_release_sha256"] == RELEASE_SHA256 and native["leantar_sha256"] == LEANTAR_SHA256
          and native["trace_rows_uncompressed_sha256"] == digest(ledger)
          and re.fullmatch(SHA256, native["artifact_sha256"]), "native receipt")
    if leantar:
        leantar = leantar.resolve()
        check(digest(leantar.read_bytes()) == LEANTAR_SHA256, "unexpected leantar binary")
    sums = unique_rows((path, sha) for sha, path in
                       (line.split("  ", 1) for line in (evidence / "SHA256SUMS").read_text().splitlines()))
    check(sums.keys() == {cp + ".zip" for cp in groups} == {p.name for p in evidence.glob("checkpoint-*.zip")}
          and [cp["path"] for cp in receipt["checkpoints"]] == list(groups), "checkpoint inventory")
    reports, replay = [], []
    index = members = 0
    for record in receipt["checkpoints"]:
        cp = record["path"]
        raw = (evidence / (cp + ".zip")).read_bytes()
        check(digest(raw) == sums[cp + ".zip"], cp + " ZIP SHA-256")
        with ZipFile(BytesIO(raw)) as archive:
            names = archive.namelist()
            members += len(names)
            check(len(names) == len(set(names)) and {n for n in names if not n.startswith("stage/")}
                  == {"products.json", "full.jsonl", "SHA256SUMS"} and archive.testzip() is None, cp + " ZIP")
            view = Checkpoint(archive, cp)
            verify_products(view, record, groups[cp], plan)
            products = decode(archive.read("products.json"))
            sizes, equal = Counter(), 0
            for name, row in sorted(products.items()):
                trace = traces[index]
                index += 1
                check(trace["checkpoint"] == cp and trace["module"] == name
                      and trace["original_trace_sha256"] == row["original_trace_sha256"]
                      and re.fullmatch(SHA256, trace["unpacked_trace_sha256"]), name + " trace row")
                equal += trace["original_trace_sha256"] == trace["unpacked_trace_sha256"]
                sizes.update({k: v["bytes"] for k, v in row["facets"].items()})
            reports.append(dict(checkpoint=cp, modules=len(products), facet_bytes=dict(sizes),
                                trace_dep_hash_and_outputs_match=len(products), trace_bytes_match_original=equal))
            if leantar:
                check(verify_checkpoint(view, cp, leantar, replay) == reports[-1], cp + " native products")
    check(native["groups"] == reports and index == len(traces) == native["trace_fields_matched"]
          and 3*index == native["facets_checked"] and native["trace_bytes_equal_original"]
          == sum(g["trace_bytes_match_original"] for g in reports), "native counts")
    upload = (evidence / "archive.json", evidence / "job-events.log")
    check(all(p.is_file() for p in upload), "missing upload receipt or job events")
    check_upload(evidence, receipt, native, modules, log_count, log_bytes, events, members)
    if leantar:
        check(traces == replay, "independent trace replay")
    return dict(passed=True, manifest_sha256=digest(frozen), logs=log_count, checkpoints=len(groups),
                changed_targets=len(targets), unique_modules=len(modules), built_events=events["Built"],
                unpacked_events=events["Unpacked"], trace_rows=index, facets_rehashed=3*len(replay),
                actions_zip_rehashed=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--leantar", type=Path, help="also unpack and rehash every compiler output")
    try:
        print(json.dumps(check_archive(**vars(parser.parse_args())), indent=2))
    except (OSError, EOFError, BadZipFile, tarfile.TarError, KeyError, IndexError, TypeError, ValueError,
            subprocess.SubprocessError) as error:
        print(json.dumps({"passed": False, "error": str(error)}))
        sys.exit(1)
