#!/usr/bin/env python3
"""Build the pinned small PR #1 module closures, then compare real Lean interfaces."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tomllib

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / "pins.json").read_text())
GAMMA = "Formalism.GammaFactorNonvanishing.GammaFactor"
CRITICAL = "Formalism.GammaFactorNonvanishing.CritLine"
CLAIM = "Development.AutomorphicArithmetic.CharacterBoxes.ClaimStrip"
SYMMETRY = "Development.AbelianVarietyTheory.Proofs.IwasawaDecomposition.DirichletLZeroSymmetry"
TOPOLOGY = "ReciprocityTheory.GaloisValuations.ContinuousConstSMulQuotient"
DECLARATIONS = {
    GAMMA: ["Formalism.VW.gammaFactor_ne_zero"],
    CLAIM: ["Claim.gamma_ne_zero", "Claim.prim_reflect", "Claim.strip", "Claim.zeta"],
    SYMMETRY: ["GlobalTheory.Mem.An.zsym_gammaFactor_ne_zero", "GlobalTheory.Mem.An.zeros_symm_one_sub"],
    TOPOLOGY: ["ReciprocityTheory.Gal.continuous_mkQ"],
}
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
EXTERNAL = {"Mathlib", "Mathlib.NumberTheory.LSeries.DirichletContinuation"}


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def module_path(module):
    return Path(*module.split(".")).with_suffix(".lean")


def lean_options(table, prefix=""):
    for key, value in table.items():
        key = prefix + key
        if isinstance(value, dict):
            yield from lean_options(value, key + ".")
        else:
            yield f"-D{key}={str(value).lower()}"


def read_blob(commit, path, oid, git_dir):
    if git_dir:
        data = subprocess.check_output(["git", "--git-dir", git_dir, "show", commit + ":project/lean/original/" + path])
    else:
        url = f"https://raw.githubusercontent.com/{PINS['repository']}/{commit}/project/lean/original/{path}"
        data = subprocess.check_output(["curl", "--fail", "--silent", "--show-error", "--location",
                                        "--retry", "3", "--max-time", "120", url])
    actual = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if actual != oid:
        raise ValueError(f"Source blob mismatch: {commit} {path}: {actual} vs {oid}")
    return data


def prepare(root, git_dir):
    report = root / "report"
    report.mkdir(parents=True, exist_ok=True)
    plan = {}
    for version, pin in PINS["versions"].items():
        project = root / version
        for rel, oid in pin["files"].items():
            dest = project / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(read_blob(pin["commit"], rel, oid, git_dir))
        counts = pin["project_closure_sizes"]
        modules = set()
        ordered = []
        active = set()

        def visit(name):
            if name in EXTERNAL:
                return set()
            if name in active or name == CRITICAL:
                raise ValueError(f"Invalid local dependency: {name}")
            path = "src/" + module_path(name).as_posix()
            if path not in pin["files"]:
                raise ValueError(f"Unexpected dependency outside the checked closure: {name}")
            active.add(name)
            closure = {name}
            for line in (project / path).read_text().splitlines():
                if line.startswith("import "):
                    closure |= visit(line.removeprefix("import ").strip())
            active.remove(name)
            if name not in modules:
                modules.add(name)
                ordered.append(name)
            return closure

        for name in DECLARATIONS:
            if counts[name] is not None and len(visit(name)) != counts[name]:
                raise ValueError(f"Local closure count mismatch: {version} {name}")
        if counts[CRITICAL] < 14000 or len(ordered) != {"baseline": 9, "candidate": 10}[version]:
            raise ValueError("Pinned project build scope changed")
        plan[version] = {"commit": pin["commit"], "verified_blobs": pin["files"],
                         "local_closure_including_target": counts, "ordered_build": ordered,
                         "excluded": {CRITICAL: "source verified; exceeds the small-runner build scope"}}
    save(report / "plan.json", plan)
    print("Validated the exact source blobs and compilation order for both snapshots.", flush=True)


def run_logged(args, log, *, cwd, env):
    print("+", " ".join(map(str, args)), flush=True)
    with log.open("a") as output:
        output.write("$ " + " ".join(map(str, args)) + "\n")
        output.flush()
        result = subprocess.run(args, cwd=cwd, env=env, stdout=output, stderr=subprocess.STDOUT)
    if result.returncode:
        print(log.read_text(errors="replace")[-5000:], flush=True)
        result.check_returncode()


def dependencies(root):
    project = root / "baseline"
    lock = json.loads((project / "lake-manifest.json").read_text())
    for dep in lock["packages"]:
        checkout = project / lock["packagesDir"] / dep["name"]
        if not checkout.exists():
            checkout.mkdir(parents=True)
            subprocess.run(["git", "init", "--quiet", checkout], check=True)
            subprocess.run(["git", "-C", checkout, "remote", "add", "origin", dep["url"]], check=True)
        subprocess.run(["git", "-C", checkout, "fetch", "--quiet", "--depth=1",
                        "--no-tags", "origin", dep["rev"]], check=True)
        subprocess.run(["git", "-C", checkout, "checkout", "--quiet", "--detach", dep["rev"]], check=True)


def external_environment(root, required=EXTERNAL):
    project = root / "baseline"
    lean = subprocess.check_output(["lean", "--version"], text=True).strip()
    lean_commit = subprocess.check_output(["lean", "--githash"], text=True).strip()
    if not re.search(r"version 4\.33\.1(?:,|\s)", lean) or lean_commit != PINS["lean_commit"]:
        raise ValueError(f"Unexpected Lean release: {lean}")
    if (project / "lean-toolchain").read_text().strip() != "leanprover/lean4:v4.33.1":
        raise ValueError("Unexpected toolchain pin")
    deps = json.loads((project / "lake-manifest.json").read_text())["packages"]
    if next(d["rev"] for d in deps if d["name"] == "mathlib") != PINS["mathlib"]:
        raise ValueError("Wrong Mathlib lock")
    for dep in deps:
        depdir = project / ".lake/packages" / dep["name"]
        actual = subprocess.check_output(["git", "-C", depdir, "rev-parse", "HEAD"], text=True).strip()
        if actual != dep["rev"]:
            raise ValueError(f"Dependency revision mismatch: {dep['name']}")
    external_path = subprocess.check_output(["lake", "env", "printenv", "LEAN_PATH"], cwd=project, text=True).strip()
    external = [str((project / p).resolve()) for p in external_path.split(os.pathsep) if p]
    for module in required:
        obj = module_path(module).with_suffix(".olean")
        if not any((Path(p) / obj).is_file() for p in external):
            raise FileNotFoundError(f"Missing upstream olean: {module}")
    records = {"toolchain": lean, "lean_archive_sha256": PINS["lean_archive_sha256"], "mathlib": PINS["mathlib"],
               "external_dependency_commits": {d["name"]: d["rev"] for d in deps}, "versions": {}}
    return external, records


def build(root):
    report = root / "report"
    plan = json.loads((report / "plan.json").read_text())
    external, records = external_environment(root)
    env = dict(os.environ)
    all_api = {}
    for version, info in plan.items():
        src = root / version / "src"
        cfg = tomllib.loads((root / version / "lakefile.toml").read_text())
        flags = [*cfg["moreLeanArgs"], *lean_options(cfg["leanOptions"])]
        out = root / version / "built"
        out.mkdir(exist_ok=False)
        env["LEAN_PATH"] = os.pathsep.join([str(out), *external])
        compiled = []
        records["versions"][version] = {"commit": info["commit"], "compiled": compiled,
                                         "excluded": info["excluded"], "project_options": flags}
        for name in info["ordered_build"]:
            rel = module_path(name)
            olean = out / rel.with_suffix(".olean")
            olean.parent.mkdir(parents=True, exist_ok=True)
            run_logged(["lean", "-j2", *flags, "--root=" + str(src), "-o", olean, src / rel],
                       report / (version + "-compile.log"), cwd=src, env=env)
            compiled.append(name)
            save(report / "compiled.json", records)
        entries = {}
        for name, decls in DECLARATIONS.items():
            if name not in compiled:
                continue
            check = subprocess.run(["lean", "--run", HERE / "Probe.lean", name, *decls],
                                   cwd=src, env=env, capture_output=True, text=True)
            with (report / (version + "-probe.stderr")).open("a") as err:
                err.write(check.stderr)
            check.check_returncode()
            items = [json.loads(line) for line in check.stdout.splitlines() if line]
            if [row["declaration"] for row in items] != decls:
                raise ValueError(f"Incorrect probe output for {name}")
            for row in items:
                if not row["is_theorem"] or not set(row["axioms"]) <= ALLOWED_AXIOMS:
                    raise ValueError(f"Unexpected declaration kind or axioms in {row['declaration']}")
                entries[row["declaration"]] = row
        save(report / (version + "-api.json"), entries)
        all_api[version] = entries
    old, new = all_api["baseline"], all_api["candidate"]
    if set(new) - set(old) != set(DECLARATIONS[GAMMA]) or set(old) - set(new):
        raise ValueError("Unexpected change in probed declarations")
    differences = {}
    for name, a in old.items():
        b = new[name]
        if (a["type_expr_bound_name_hygiene_erased"], a["level_parameters"]) != (
                b["type_expr_bound_name_hygiene_erased"], b["level_parameters"]):
            raise ValueError("Theorem type changed: " + name)
        if a["axioms"] != b["axioms"]:
            differences[name] = [a["axioms"], b["axioms"]]
    save(report / "comparison.json", {"common_declarations_with_matching_types": sorted(old),
         "axiom_set_differences": differences, "candidate_only_probe": DECLARATIONS[GAMMA],
         "full_project_built": False, "excluded_project_module": CRITICAL})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["prepare", "dependencies", "build"])
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--git-dir", help="Read fixed Git blobs from a local object store")
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    if args.step == "prepare":
        prepare(workspace, args.git_dir)
    elif args.step == "dependencies":
        dependencies(workspace)
    else:
        build(workspace)
