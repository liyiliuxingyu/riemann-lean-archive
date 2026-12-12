#!/usr/bin/env python3
"""Compare a single historical Lake log with 13 frozen plans and the ten-module slice.

This is a set calculation, not a new Lake run or a checkpoint acceptance test.
Run after verifying the archives. Optional --next-manifest emits a separate
selection. With --verify-next-sources, check source bodies and project configs.
"""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "import-sample"))
import select_sample as selector


def check(condition, label):
    if not condition:
        raise ValueError(label)


def names_sha(names):
    return hashlib.sha256("".join(n + "\n" for n in names).encode()).hexdigest()


def reach(graph, roots):
    found = set(roots)
    todo = list(found)
    while todo:
        for n in graph.get(todo.pop(), ()):
            if n not in found:
                found.add(n)
                todo.append(n)
    return found


def stale_names():
    folder = HERE.parent.parent / "exact-trees/evidence"
    row = json.loads((folder / "summary.json").read_bytes())["candidate"]
    data = gzip.decompress((folder / "candidate.log.gz").read_bytes())
    check(row["commit"] == selector.CANDIDATE and row["exit_code"] == 3
          and row["command"] == ["lake", "--no-build", "--rehash", "build", "Main"]
          and row["source_rebuilt"] is False and selector.sha(data) == row["log_sha256"], "Lake receipt")
    body, tail = data.decode().split("Some required targets logged failures:\n")
    matches = re.findall(r"(?m)^✖ \[\d+/\d+\] Building (\S+)\nerror: target is out-of-date and needs to be rebuilt$", body)
    names = set(matches)
    check(len(matches) == len(names) == len(tail.splitlines()) == 4436
          and set(tail.splitlines()) == {"- " + n for n in names}, "Lake failure list")
    return names


def tree(git_dir, rev):
    raw = subprocess.check_output(["git", "--git-dir", str(git_dir), "ls-tree", "-rz", rev, "--", selector.SRC])
    files = {}
    for row in raw.rstrip(b"\0").split(b"\0"):
        header, path = row.decode().split("\t")
        check(path.startswith(selector.SRC) and path.endswith(".lean"), "unexpected source")
        files[path[len(selector.SRC):-5].replace("/", ".")] = header.split()[-1]
    return files


def analyse(git_dir):
    eligible, edits, graph, _ = selector.eligible_inputs(git_dir)
    old, new = (tree(git_dir, rev) for rev in (selector.BASE, selector.CANDIDATE))
    changed = {n for n in new if old.get(n) != new[n]}
    scope = json.loads((HERE.parent / "full-scope/main-scope.json").read_bytes())["candidate"]["Main"]
    proofs = set(scope["direct_proof_files"])
    check(old.keys() <= new.keys() and changed == edits.keys() | proofs
          and names_sha(sorted(changed)) == scope["direct_changed_names_sha256"], "changed paths")
    stale = stale_names()
    slice_data = json.loads((HERE.parent / "candidate-slice/checkpoint/receipt.json").read_bytes())
    sliced = set(slice_data["ordered_modules"])
    check(slice_data["candidate"] == selector.CANDIDATE and sliced == set(selector.EXCLUDE), "slice names")

    # For a duplicate-import edit, stop at the first changed prerequisite.
    # Edges out of proof edits do not affect this test: they are already changed.
    parents = defaultdict(set)
    for n, deps in graph.items():
        for dep in deps:
            parents[dep].add(n)
    affected = reach(parents, changed)
    check(names_sha(sorted(affected)) == scope["reverse_affected_names_sha256"], "affected paths")
    roots = {n for n in edits if not graph.get(n, set()) & affected}
    check(roots == stale & edits.keys() and stale <= changed, "stale duplicate-import edits")
    check(stale - roots == {
        "Formalism.GammaFactorNonvanishing.GammaFactor",
        "ReciprocityTheory.GaloisValuations.ContinuousConstSMulQuotient",
    } <= sliced, "other stale names")

    targets, modules = [], set()
    for i in range(13):
        plan = json.loads((HERE / (f"batch-{i:04}.json" if i else "batch.json")).read_bytes())
        group = plan["targets"]
        check((plan["baseline"], plan["candidate"]) == (selector.BASE, selector.CANDIDATE)
              and plan["start"] == len(targets) == i * 128
              and plan["next_start"] == len(targets) + len(group)
              and set(plan["modules"]) == reach(graph, group), f"plan {i}")
        targets.extend(group)
        modules.update(plan["modules"])
    check(names_sha(targets) == "982d263f509de71de9b308275b671b832faea80c02f45a2f6ffa4bada095d337"
          and set(targets) == eligible.keys() == (modules & stale)
          and not modules & sliced, "selection")
    available = modules | sliced
    remaining = stale - available
    required = reach(graph, remaining)
    extra = required - available
    check(required & changed == remaining <= edits.keys(), "unexpected changed prerequisites")

    # A disjoint closure can be built by the existing empty-project driver.
    independent = {}
    small = set()
    for n in remaining:
        prior = reach(graph, [n]) - {n}
        if len(prior - available) <= 3:
            small.add(n)
        if not prior & available:
            independent[n] = sorted(prior)
    order = sorted(independent, key=lambda n: (len(independent[n]), selector.sha(n.encode()), n))
    first = order[:128]
    inputs = reach(graph, first)
    check(not inputs & available and inputs & changed == set(first), "window overlaps")
    rows = {}
    for n in sorted(inputs):
        row = {"baseline_blob": old[n], "candidate_blob": new[n], "imports": sorted(graph.get(n, ()))}
        if n in first:
            row.update(removed_lines=edits[n]["removed_lines"], prerequisites=independent[n])
        rows[n] = row
    window = {"selection": "stale-disjoint-v1", "baseline": selector.BASE, "candidate": selector.CANDIDATE,
              "source_index_sha256": selector.INDEX_SHA, "changes_sha256": selector.MANIFEST_SHA,
              "population": len(order), "ordered_population_sha256": names_sha(order),
              "start": 0, "next_start": len(first), "targets": first, "modules": rows}
    raw = (json.dumps(window, indent=2) + "\n").encode()
    report = {
        "scope": "Only the initial --no-build log. Assumes all 13 plans and the slice are available. No new Lake run.",
        "candidate": selector.CANDIDATE, "initial_stale": len(stale),
        "stale_duplicate_import_edits": len(roots), "stale_in_batches": len(stale & modules),
        "stale_in_slice": sorted(stale & sliced), "remaining_stale": len(remaining),
        "remaining_names_sha256_sorted_utf8_lf": names_sha(sorted(remaining)),
        "project_closure": len(required), "already_in_checkpoint_plans": len(required & available),
        "additional_unchanged_prerequisites": len(extra - remaining), "additional_modules": len(extra),
        "at_most_three_additional_prerequisites": {"targets": len(small),
            "additional_prerequisites": len(reach(graph, small) - small - available)},
        "disjoint_population": len(order), "next_disjoint_window": {
            "targets": len(first), "prerequisites": len(inputs) - len(first), "unique_modules": len(inputs),
            "max_prerequisites_per_target": max(len(independent[n]) for n in first),
            "manifest_sha256": selector.sha(raw)}}
    return report, raw


def check_window(git_dir, raw):
    import prepare
    git = ['git', '--git-dir', str(git_dir), 'show']
    audit = subprocess.check_output([*git, selector.CANDIDATE + ':' + selector.AUDIT])
    check(selector.sha(audit) == selector.MANIFEST_SHA, 'change manifest')
    changes = {row['path']: row for row in map(json.loads, audit.splitlines())}

    def fetch(revision, path, oid):
        full = 'project/lean/original/' + path
        data = subprocess.check_output([*git, revision + ':' + full])
        check(hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest() == oid, full)
        if full in changes:
            field = 'before_sha256' if revision == selector.BASE else 'after_sha256'
            check(selector.sha(data) == changes[full][field], full + ' change manifest')
        return data

    plan = json.loads(raw)
    with TemporaryDirectory() as root:
        previous = prepare.PLAN
        try:
            prepare.PLAN = plan
            prepare.sources(Path(root) / "project", fetch)
        finally:
            prepare.PLAN = previous
    return 2 * (len(plan['modules']) + len(prepare.upstream.CONFIG))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("git_dir", type=Path, help="Git object database with both pinned commits")
    p.add_argument("--next-manifest", type=Path, help="write the proposed first window to a new path")
    p.add_argument("--verify-next-sources", action="store_true", help="also check the two Git snapshots")
    args = p.parse_args()
    report, data = analyse(args.git_dir)
    if args.verify_next_sources:
        import contextlib
        with contextlib.redirect_stdout(sys.stderr):
            report['next_disjoint_window']['verified_git_references'] = check_window(args.git_dir, data)
    if args.next_manifest:
        with args.next_manifest.open("xb") as output:
            output.write(data)
    print(json.dumps(report, indent=2))
