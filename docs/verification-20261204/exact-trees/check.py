"""Rehash Main on the exact archive and PR source worktrees using one restored .lake."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import time

REMOTE = "https://github.com/liyiliuxingyu/riemann-lean-archive.git"
BASE = "b32465bf0a42b702d7834fbb5f983fe413fa5aa6"
HEAD = "550ee3100e5b5460da2d373a80a5fffe2c2377f2"
PROJECT = Path("project/lean/original")
CONFIGS = {
    "lakefile.toml": "07e85dc8afcf28b4885a8f092154c8b74c8cf800",
    "lake-manifest.json": "b4d1ec31575a26b2159ec3a262b482bc051f3f6f",
    "lean-toolchain": "a8afa7d1b02d96f0671eba854a8dc4b416beb473",
}
TREES = {BASE: ("b41b516b1f7baee4d83ced235ecc71fd43c97695", 175187),
         HEAD: ("c23110c2fe6ed7f2f21dc8485f4f92843c25ddb0", 175188)}
CANDIDATE_CHANGED = 19902
COMMAND = ["lake", "--no-build", "--rehash", "build", "Main"]


def verify(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(repo, *args, input_bytes=None):
    prefix = ["git", "-C", str(repo)]
    return subprocess.check_output(prefix + list(args), input=input_bytes, timeout=900)


def write_receipt(path, record):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, indent=2) + "\n")
    tmp.replace(path)


def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def list_sources(database, commit):
    tree, expected_count = TREES[commit]
    verify(git(database, "rev-parse", f"{commit}:{PROJECT}/src").decode().strip() == tree,
           "unexpected committed source tree")
    result = {}
    for line in git(database, "ls-tree", "-rz", tree).split(b"\0")[:-1]:
        prefix, path = line.split(b"\t", 1)
        mode, kind, oid = prefix.split()
        verify(mode == b"100644" and kind == b"blob" and path.endswith(b".lean"),
               f"unexpected Git mode or type: {path!r}")
        result[os.fsdecode(path)] = oid.decode("ascii")
    verify(len(result) == expected_count, f"unexpected module count: {len(result)}")
    return result


def verify_materialized(worktree, commit, expected):
    project = worktree / PROJECT
    verify(git(worktree, "rev-parse", "HEAD").decode().strip() == commit, "unexpected checkout")
    # The archive's entire project has just this tree and these three configuration files.
    names = set(os.listdir(project))
    verify(names - {".lake"} == {"src", *CONFIGS}, f"unexpected project entries: {names}")
    verify(not (project / "src/Challenge.lean").exists(), "unexpected cache-client Challenge")
    for name, expected_oid in CONFIGS.items():
        path = project / name
        verify(stat.S_ISREG(path.lstat().st_mode) and blob(path.read_bytes()) == expected_oid and
               git(worktree, "rev-parse", f"HEAD:{PROJECT}/{name}").decode().strip() == expected_oid,
               f"configuration mismatch: {name}")
    source = project / "src"
    verify(stat.S_ISDIR(source.lstat().st_mode), "source root is not a directory")
    count = 0
    for directory, dirs, files in os.walk(source):
        base = Path(directory)
        for name in dirs:
            verify(not (base / name).is_symlink(), f"unexpected symlink: {base / name}")
        for name in files:
            path = base / name
            mode = path.lstat().st_mode
            verify(stat.S_ISREG(mode) and not mode & 0o111, f"unexpected file mode: {path}")
            label = path.relative_to(source).as_posix()
            verify(label in expected and blob(path.read_bytes()) == expected[label],
                   f"source blob mismatch: {label}")
            count += 1
    verify(count == len(expected), f"missing materialized files: {count} of {len(expected)}")
    return {"commit": commit, "src_tree": TREES[commit][0], "verified_source_files": count,
            "original_configuration_blobs": CONFIGS, "cache_client_challenge_present": False}


def batch_fetch(database, oids):
    # Explicit wants go in one protocol-v2 request. No per-file API calls or lazy object fetches.
    ids = sorted(set(oids))
    payload = ("\n".join(ids) + "\n").encode("ascii")
    git(database, "-c", "protocol.version=2", "-c", "http.postBuffer=16777216",
        "fetch", "--no-tags", "--no-write-fetch-head", "--stdin", REMOTE, input_bytes=payload)
    kinds = git(database, "cat-file", "--batch-check=%(objectname) %(objecttype)", input_bytes=payload)
    verify(kinds.splitlines() == [f"{oid} blob".encode() for oid in ids],
           "batch fetch did not deliver every requested blob")
    return len(ids)


def run_lake(project, env, output, info):
    started = time.monotonic()
    with output.open("wb") as log:
        completed = subprocess.run(COMMAND, cwd=project, env=env, stdout=log,
                                   stderr=subprocess.STDOUT, timeout=1800)
    text = output.read_text(errors="replace")
    code = completed.returncode
    if code == 0 and "All targets up-to-date" in text:
        classification = "up_to_date"
    elif code == 3 and "target is out-of-date and needs to be rebuilt" in text:
        classification = "needs_rebuild"
    else:
        classification = "unexpected_error"
    print(f"Lake exit {code}, classification {classification}, log {output.name}", flush=True)
    print("\n".join(text.splitlines()[-12:]), flush=True)
    return {**info, "command": COMMAND, "exit_code": code, "classification": classification,
            "source_rebuilt": False, "elapsed_seconds": round(time.monotonic() - started, 2),
            "log": output.name, "log_sha256": hashlib.sha256(output.read_bytes()).hexdigest()}


def run(root, evidence):
    evidence.mkdir(parents=True, exist_ok=False)
    receipt = {"baseline": {"classification": "not_run"}, "candidate": {"classification": "not_run"},
               "workflow_commit": os.environ.get("GITHUB_SHA"), "run_id": os.environ.get("GITHUB_RUN_ID"),
               "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT")}
    stage = "preflight"
    root = root.resolve()
    database, client, worktree = root / "archive.git", root / "client", root / "exact-archive-worktree"
    project = worktree / PROJECT
    os.environ.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    env = {**os.environ, "ELAN_HOME": str(root / "elan"), "ELAN_TOOLCHAIN": "leanprover/lean4:v4.33.1",
           "TMPDIR": str(root / "tmp"), "MATHLIB_CACHE_DIR": str(root / "mathlib-downloads"),
           "XDG_CACHE_HOME": str(root / "cache"), "LEAN_ABORT_ON_PANIC": "1"}
    env["PATH"] = str(root / "elan/bin") + ":" + env["PATH"]
    try:
        native = json.loads((evidence.parent / "result.json").read_text())
        verify(native["lake_no_build_rehash_main_passed"] and native["exit_code"] == 0,
               "cache-client rehash did not pass")
        verify(not worktree.exists() and shutil.disk_usage(root).free >= 3 * 1024**3,
               "expected a new worktree and at least 3 GiB free on the bounded volume")
        stage = "baseline-materialization"
        print(f"STAGE {stage}", flush=True)
        alternate = database / "objects/info/alternates"
        with alternate.open("x") as stream:
            stream.write(str((client / ".git/objects").resolve(strict=True)) + "\n")
        # The two configurations shared with the client are in the alternate; fetch the original third as well.
        batch_fetch(database, CONFIGS.values())
        base_sources = list_sources(database, BASE)
        git(database, "worktree", "add", "--no-checkout", "--detach", str(worktree), BASE)
        git(worktree, "sparse-checkout", "set", "--no-cone", "--stdin",
            input_bytes=f"/{PROJECT}/\n".encode())
        git(worktree, "checkout", "--quiet", "--detach", BASE)
        base_input = verify_materialized(worktree, BASE, base_sources)
        lake_path = client / ".lake"
        verify(lake_path.is_dir() and not lake_path.is_symlink() and not (project / ".lake").exists(),
               "missing restored .lake or occupied destination")
        lake_path.rename(project / ".lake")
        stage = "baseline-rehash"
        print(f"STAGE {stage}", flush=True)
        receipt["baseline"] = run_lake(project, env, evidence / "baseline.log", base_input)
        verify_materialized(worktree, BASE, base_sources)
        receipt["baseline"]["source_and_config_rechecked_after_command"] = True
        write_receipt(evidence / "baseline.json", receipt["baseline"])
        write_receipt(evidence / "summary.json", receipt)

        stage = "candidate-fetch"
        print(f"STAGE {stage}", flush=True)
        git(database, "fetch", "--no-tags", "--depth=1", "--filter=blob:none", REMOTE, HEAD)
        head_sources = list_sources(database, HEAD)
        changed = {name: oid for name, oid in head_sources.items() if base_sources.get(name) != oid}
        verify(not (base_sources.keys() - head_sources.keys()) and len(changed) == CANDIDATE_CHANGED and
               len(head_sources.keys() - base_sources.keys()) == 1, "unexpected candidate diff")
        fetched = batch_fetch(database, changed.values())
        verify(fetched == CANDIDATE_CHANGED, "unexpected candidate blob count")
        stage = "candidate-materialization"
        print(f"STAGE {stage}", flush=True)
        git(worktree, "checkout", "--quiet", "--detach", HEAD)
        head_input = verify_materialized(worktree, HEAD, head_sources)
        head_input["changed_source_paths"] = len(changed)
        head_input["unique_candidate_blobs_in_bulk_fetch"] = fetched
        stage = "candidate-rehash"
        print(f"STAGE {stage}", flush=True)
        receipt["candidate"] = run_lake(project, env, evidence / "candidate.log", head_input)
        verify_materialized(worktree, HEAD, head_sources)
        receipt["candidate"]["source_and_config_rechecked_after_command"] = True
        write_receipt(evidence / "candidate.json", receipt["candidate"])
        stage = "completed"
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        receipt["error"] = str(exc)
        print(f"Error during {stage}: {exc}", file=sys.stderr, flush=True)
    finally:
        receipt["last_stage"] = stage
        write_receipt(evidence / "summary.json", receipt)
    return 0 if (stage == "completed" and receipt["baseline"]["classification"] == "up_to_date" and
                 receipt["candidate"]["classification"] in {"up_to_date", "needs_rebuild"}) else 1


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("volume", type=Path)
    cli.add_argument("evidence", type=Path)
    options = cli.parse_args()
    raise SystemExit(run(options.volume, options.evidence))
