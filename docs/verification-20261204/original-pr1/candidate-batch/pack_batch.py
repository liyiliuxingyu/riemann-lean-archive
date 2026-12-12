#!/usr/bin/env python3
"""Archive a verified PR #1 Actions batch without re-running Lean or changing the upload."""
import argparse
from collections import Counter
import gzip
from io import BytesIO
import json
import os
from pathlib import Path
import re
import sys
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

sys.dont_write_bytecode = True
from verify_artifact import ROOT, EVENT, check, closure, decode, digest, verify

SETUP = {"candidate-slice-evidence/" + n + ".log" for n in ("setup", "mathlib-cache", "mathlib-rehash")}
CP_MEMBER = re.compile(r"SHA256SUMS|products\.json|full\.jsonl|stage/(?:outputs\.jsonl|[0-9a-f]{16}\.(?:ltar|art))")


def pack_checkpoint(src, name, out):
    prefix = ROOT + name + "/"
    dest = out / (name + ".zip")
    files = sorted(i.filename[len(prefix):] for i in src.infolist()
                   if i.filename.startswith(prefix) and not i.is_dir())
    with ZipFile(dest, "x") as data:
        for path in files:
            check(CP_MEMBER.fullmatch(path), "unrecognized checkpoint member " + path)
            member = src.getinfo(prefix + path)
            info = ZipInfo(path, member.date_time[:3] + (0, 0, 0))
            info.external_attr = 0o100644 << 16
            data.writestr(info, src.read(member), compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(dest) as data:
        check(data.namelist() == files and data.testzip() is None, name + " ZIP inventory or CRC")
        for path in files:
            check(data.read(path) == src.read(prefix + path), name + " member bytes " + path)
    return len(files)


def add_log(archive, path, body):
    info = tarfile.TarInfo(path)
    info.size = len(body)
    info.mode = 0o644
    archive.addfile(info, BytesIO(body))


def log_data(src, name):
    original = src.read(name)
    body = gzip.decompress(original) if name.endswith(".gz") else original
    return body, {"source": name, "source_sha256": digest(original), "path": name.removesuffix(".gz"),
                  "bytes": len(body), "sha256": digest(body)}


def pack_logs(src, receipt, out):
    paths = {ROOT + cmd["log"] for cmd in receipt["commands"]} | SETUP
    actual = {m.filename for m in src.infolist() if m.filename.endswith((".log.gz", ".log"))}
    check(paths == actual, "unexpected or missing logs " + repr(sorted(actual ^ paths)))
    rows = []
    dest = out / "command-logs.tar.xz"
    with tarfile.open(dest, "x:xz", preset=6) as data:
        for path in sorted(paths):
            body, row = log_data(src, path)
            add_log(data, row["path"], body)
            rows.append(row)
        inventory = (json.dumps(rows, indent=2) + "\n").encode()
        add_log(data, "LOGS.json", inventory)
    with tarfile.open(dest, "r|xz") as data:
        for row in rows:
            entry = data.next()
            check(entry and entry.isfile() and entry.name == row["path"], "log inventory " + row["path"])
            original, metadata = log_data(src, row["source"])
            check(data.extractfile(entry).read() == original and metadata == row, "log bytes " + entry.name)
        entry = data.next()
        check(entry and entry.name == "LOGS.json" and entry.isfile()
              and data.extractfile(entry).read() == inventory and data.next() is None, "LOGS.json readback")
    return len(rows), sum(r["bytes"] for r in rows)


def project_events(src, receipt, plan, resume_at, out):
    # A module is built once across the source tree and unpacked once per independent checkpoint.
    expected = {}
    built, unpacked = Counter(), Counter()
    targets = plan["targets"][resume_at:]
    required = closure(plan, targets)
    for start in range(0, len(targets), 16):
        group = targets[start:start + 16]
        cp = f"checkpoint-{plan['start'] + resume_at + start:04}"
        for i in range(0, len(group), 2):
            names = closure(plan, group[i:i + 2]) - built.keys()
            expected[f"{cp}-{i:02}-compile"] = Counter(("Built", n) for n in names)
            built.update(names)
        names = closure(plan, group)
        expected[cp + "-cold-restore"] = Counter(("Unpacked", n) for n in names)
        unpacked.update(names)
    observed = Counter()
    excerpts = []
    for cmd in receipt["commands"]:
        step = cmd["step"]
        log = gzip.decompress(src.read(ROOT + cmd["log"])).decode()
        events, lines = Counter(), []
        for line in log.splitlines():
            match = EVENT.match(line)
            if match and match[2] in plan["modules"]:
                events[match.groups()] += 1
                lines.append(line)
        want = expected.pop(step, Counter())
        check(events == want, f"{step} project events missing {want - events}, extra {events - want}")
        if lines:
            excerpts.append(f"[{step}] exit={cmd['exit']}")
            excerpts.extend(lines)
        observed.update(events)
    check(not expected and set(built) == set(unpacked) == required, "incomplete command coverage")
    check(observed == Counter({("Built", n): 1 for n in required}) +
          Counter({("Unpacked", n): k for n, k in unpacked.items()}), "aggregate project counts")
    body = ("\n".join(excerpts) + "\n").encode()
    dest = out / "project-events.log.gz"
    with dest.open("xb") as f:
        with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as zipped:
            zipped.write(body)
    restored = gzip.decompress(dest.read_bytes())
    check(restored == body and Counter(EVENT.findall(restored.decode())) == observed, "project events readback")
    return sum(built.values()), sum(unpacked.values())


def pack(artifact, sha256, manifest, out, resume_at=0):
    sha256 = sha256.removeprefix("sha256:")
    report = verify(artifact, sha256, manifest, resume_at)
    # Use the same checked bytes for every subsequent pass, including readback.
    raw, frozen = artifact.read_bytes(), manifest.read_bytes()
    check(digest(raw) == sha256 and digest(frozen) == report["manifest_sha256"], "inputs changed")
    plan = decode(frozen)
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="pack-batch-", dir=out.parent) as tmp, ZipFile(BytesIO(raw)) as src:
        folder = Path(tmp)
        original = src.read(ROOT + "receipt.json")
        receipt = decode(original)
        (folder / "receipt.json").write_bytes(original)
        check((folder / "receipt.json").read_bytes() == original, "receipt readback")
        report["built_events"], report["unpacked_events"] = project_events(src, receipt, plan, resume_at, folder)
        checkpoints = [cp["path"] for cp in receipt["checkpoints"]]
        report["checkpoint_members"] = sum(pack_checkpoint(src, cp, folder) for cp in checkpoints)
        sums = "".join(f"{digest((folder / (cp + '.zip')).read_bytes())}  {cp}.zip\n" for cp in checkpoints)
        (folder / "SHA256SUMS").write_bytes(sums.encode())
        report["command_logs"], report["log_bytes"] = pack_logs(src, receipt, folder)
        report["batch_logs"] = len(receipt["commands"])
        report["setup_logs"] = len(SETUP)
        check(report["command_logs"] == report["batch_logs"] + report["setup_logs"], "log multiplicity")
        out.mkdir(exist_ok=True)
        files = sorted(folder.iterdir())
        for path in files:
            check(not os.path.lexists(out / path.name), "refusing to replace " + str(out / path.name))
        for path in files:
            os.link(path, out / path.name)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--artifact", type=Path, required=True)
    p.add_argument("--sha256", required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--resume-at", type=int, default=0)
    args = p.parse_args()
    print(json.dumps(pack(**vars(args)), indent=2))


if __name__ == "__main__":
    main()
