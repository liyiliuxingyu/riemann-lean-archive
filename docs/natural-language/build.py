"""Build the Chinese CTeX manuscript and reject unresolved layout diagnostics."""
from pathlib import Path
import argparse
import json
import os
import re
import subprocess

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=ROOT / "build")
    parser.add_argument("--tex-env", type=Path, help="Optional JSON of existing TEXMF* settings")
    args = parser.parse_args()
    out = args.outdir.resolve()
    if out == ROOT or out == ROOT / "sections":
        parser.error("Choose a separate build directory.")
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    texmf = ROOT.parents[1] / "project" / "texmf"
    if texmf.is_dir():
        env.setdefault("TEXMFHOME", str(texmf))
    if args.tex_env:
        env.update({key: str(value) for key, value in
                    json.loads(args.tex_env.read_text(encoding="utf-8")).items()
                    if key in {"TEXMF", "TEXMFHOME", "TEXMFVAR", "TEXMFCONFIG",
                               "TEXINPUTS", "TEXFORMATS"}})
    env.update(SOURCE_DATE_EPOCH="1796083200", FORCE_SOURCE_DATE="1", TZ="UTC")
    subprocess.run(["latexmk", "-norc", "-xelatex", "-interaction=nonstopmode",
                    "-halt-on-error", "-file-line-error", "-latexoption=-no-shell-escape",
                    "-outdir=" + str(out), "main.tex"], cwd=ROOT, env=env, check=True)
    log = (out / "main.log").read_text(encoding="utf-8", errors="replace")
    bad = [line for line in log.splitlines() if re.search(
        r"Missing character:|Overfull \\[hv]box|undefined references|"
        r"(?:Reference|Citation) .* undefined|Font Warning:|Token not allowed in a PDF string",
        line, re.IGNORECASE)]
    if bad:
        raise SystemExit("\n".join(bad))
    print(out / "main.pdf")

if __name__ == "__main__":
    main()
