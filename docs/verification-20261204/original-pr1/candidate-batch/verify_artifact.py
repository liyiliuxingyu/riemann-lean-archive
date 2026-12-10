#!/usr/bin/env python3
"""Check PR #1 batch evidence offline against a pinned artifact digest and frozen plan."""
import argparse
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile


ROOT = "candidate-batch-evidence/"
SHA256 = r"[0-9a-f]{64}"
LAKE_HASH = r"[0-9a-f]{16}"
EVENT = re.compile(r"^\S+ \[\d+/\d+\] (Built|Unpacked) ([\w.']+)(?:\s|$)", re.MULTILINE)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique_rows(rows):
    result = {}
    for key, value in rows:
        check(key not in result, f"duplicate key: {key}")
        result[key] = value
    return result


def decode(data):
    return json.loads(data, object_pairs_hook=unique_rows)


def closure(plan, targets):
    names = set(targets)
    for target in targets:
        names.update(plan["modules"][target]["prerequisites"])
    return names


def verify_products(archive, checkpoint, group, plan):
    prefix = ROOT + checkpoint["path"] + "/"
    sums = archive.read(prefix + "SHA256SUMS")
    products_bytes = archive.read(prefix + "products.json")
    check(digest(sums) == checkpoint["stage_inventory_sha256"], prefix + "SHA256SUMS digest")
    check(digest(products_bytes) == checkpoint["products_sha256"], prefix + "products.json digest")
    products = decode(products_bytes)
    names = closure(plan, group)
    check(set(products) == names, prefix + "product module set")
    check(checkpoint["targets"] == len(group) and checkpoint["restored_project_modules"] == len(names),
          prefix + "checkpoint counts")

    raw_map = archive.read(prefix + "full.jsonl")
    check(archive.read(prefix + "stage/outputs.jsonl") == raw_map, prefix + "raw maps differ")
    schema, *rows = [decode(line) for line in raw_map.splitlines()]
    check(schema == "2026-03-17", prefix + "Lake schema")
    mapping = unique_rows(rows)
    for dep, artifact in mapping.items():
        check(re.fullmatch(LAKE_HASH, dep) and re.fullmatch(LAKE_HASH + r"\.(ltar|art)", artifact),
              prefix + "invalid Lake map entry")

    staged = {"stage/" + name for name in mapping.values()} | {"stage/outputs.jsonl"}
    members = {i.filename[len(prefix):] for i in archive.infolist()
               if i.filename.startswith(prefix + "stage/") and not i.is_dir()}
    hashes = unique_rows((name, sha) for sha, name in
                         (line.split("  ", 1) for line in sums.decode().splitlines()))
    check(set(hashes) == staged == members, prefix + "stage inventory")
    for name, sha in hashes.items():
        check(digest(archive.read(prefix + name)) == sha, prefix + name + " digest")

    module_archives = set()
    for name, row in products.items():
        check(row["git_blob"] == plan["modules"][name]["candidate_blob"]
              and row["changed"] is (name in group), name + " source identity")
        artifact = row["archive"]
        check(mapping[row["depHash"]] == artifact and artifact.endswith(".ltar")
              and artifact not in module_archives, name + " archive mapping")
        module_archives.add(artifact)
        check(re.fullmatch(SHA256, row["original_trace_sha256"]), name + " trace digest")
        facets = row["facets"]
        check(set(facets) == {"olean", "ilean", "c"}, name + " compiler facets")
        for facet, info in facets.items():
            check(type(info["bytes"]) is int and info["bytes"] > 0 and re.fullmatch(SHA256, info["sha256"]),
                  f"{name} invalid {facet} metadata")
        outputs = row["trace_outputs"]
        check(isinstance(outputs["o"], list) and len(outputs["o"]) == 1 and
              re.fullmatch(LAKE_HASH + r"\.olean", outputs["o"][0]) and
              re.fullmatch(LAKE_HASH + r"\.ilean", outputs["i"]) and
              re.fullmatch(LAKE_HASH + r"\.c", outputs["c"]), name + " trace outputs")
    check(module_archives == {v for v in mapping.values() if v.endswith(".ltar")}
          and len(mapping) == len(set(mapping.values())), prefix + "unmatched archive mapping")


def verify(archive_path, expected_digest, manifest_path, resume_at):
    with archive_path.open("rb") as file:
        hasher = hashlib.sha256()
        for block in iter(lambda: file.read(1024 * 1024), b""):
            hasher.update(block)
    check(hasher.hexdigest() == expected_digest, "artifact SHA-256 differs")
    frozen = manifest_path.read_bytes()
    plan = decode(frozen)
    targets = plan["targets"]
    check(resume_at in range(0, len(targets), 16), "invalid resume offset")
    selected = targets[resume_at:]
    check(len(set(targets)) == len(targets) and plan["next_start"] - plan["start"] == len(targets)
          and closure(plan, targets) == set(plan["modules"]), "invalid frozen plan")
    built, restored = set(), set()

    with ZipFile(archive_path) as archive:
        members = archive.namelist()
        check(len(set(members)) == len(members), "duplicate ZIP member")
        check(archive.testzip() is None, "ZIP CRC error")
        check(archive.read(ROOT + "batch.json") == frozen, "embedded batch differs from frozen manifest")
        receipt = decode(archive.read(ROOT + "receipt.json"))
        check(receipt["passed"] is True and receipt["batch_sha256"] == digest(frozen)
              and receipt["resume_offset_in_manifest"] == resume_at
              and receipt["commits"] == [plan["baseline"], plan["candidate"]], "invalid receipt")
        checkpoints = unique_rows((c["path"], c) for c in receipt["checkpoints"])
        commands = unique_rows((c["step"], c) for c in receipt["commands"])

        def events(step, exit_code=0):
            cmd = commands.pop(step)
            path = "logs/" + step + ".log.gz"
            check(cmd["exit"] == exit_code and cmd["log"] == path, step + " command receipt")
            log = gzip.decompress(archive.read(ROOT + path)).decode()
            return {(action, name) for action, name in EVENT.findall(log) if name in plan["modules"]}

        for index in range(0, len(selected), 16):
            group = selected[index:index + 16]
            cp = f"checkpoint-{plan['start'] + resume_at + index:04}"
            verify_products(archive, checkpoints.pop(cp), group, plan)
            for pair in range(0, len(group), 2):
                name = cp + f"-{pair:02}-compile"
                observed = events(name)
                required = closure(plan, group[pair:pair + 2])
                fresh = {n for action, n in observed if action == "Built"}
                check(required - built <= fresh <= required and not any(a == "Unpacked" for a, _ in observed),
                      name + " source-build events differ")
                built.update(fresh)
            for operation, code in (("map", 0), ("stage", 0), ("cold-negative", 3), ("unstage", 0)):
                events(cp + "-" + operation, code)
            names = closure(plan, group)
            check(events(cp + "-cold-restore") == {("Unpacked", n) for n in names}, cp + " cold restore events")
            restored.update(names)
        check(not checkpoints and not commands, "unexpected checkpoints or commands")
        check(built == restored == closure(plan, selected), "incomplete module coverage")
        counts = receipt["counts"]
        expected = {"planned_changed": len(selected), "changed_source_compiled": len(selected),
                    "changed_cold_restored": len(selected), "unchanged_project_source_compiled": len(built)-len(selected),
                    "unchanged_project_cold_restored_unique": len(restored)-len(selected),
                    "initial_project_cache_only_observed": 0}
        check(all(counts[k] == v for k, v in expected.items()), "receipt counts disagree")
    return {"passed": True, "artifact_sha256": expected_digest, "manifest_sha256": digest(frozen),
            "first_offset": plan["start"] + resume_at, "end_offset_exclusive": plan["next_start"],
            "changed_targets": len(selected), "built_modules": len(built), "unpacked_modules": len(restored),
            "checkpoints": (len(selected) + 15) // 16}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--sha256", required=True, help="trusted digest supplied outside the ZIP")
    parser.add_argument("--manifest", type=Path, required=True, help="frozen repository batch JSON file")
    parser.add_argument("--resume-at", type=int, default=0, help="require this specific manifest offset (default: full batch)")
    args = parser.parse_args()
    try:
        report = verify(args.artifact, args.sha256, args.manifest, args.resume_at)
    except (OSError, EOFError, BadZipFile, KeyError, IndexError, TypeError, ValueError) as exc:
        print(json.dumps({"passed": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
