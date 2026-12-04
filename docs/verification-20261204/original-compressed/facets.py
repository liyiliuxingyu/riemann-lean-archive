"""Check all four installed project outputs named in the publisher's pinned list."""
import gzip
import hashlib
import json
import stat
import sys
import urllib.request
from pathlib import Path

PUBLICATION = "e50d09817ad81469f737e8f637561e6ccf86c670"
URL = f"https://rh-cache.taucetiproject.org/bootstrap/{PUBLICATION}/modules.jsonl.gz"
PIN = "292caa386a620d935cfc736b56fcceaab9fe7073086693b62e899c1ee4725f04"
TOTAL = 175187


def check_facets(build, rows):
    facets = {ext: {"count": 0, "bytes": 0} for ext in ("olean", "ilean", "trace", "c")}
    modules = set()
    for module, _, _, _ in rows:
        if module in modules:
            raise ValueError(f"duplicate module: {module}")
        modules.add(module)
        stem = Path(*module.split("."))
        for ext, summary in facets.items():
            directory = "ir" if ext == "c" else "lib/lean"
            path = build / directory / stem.with_suffix("." + ext)
            st = path.lstat()
            if not stat.S_ISREG(st.st_mode) or not st.st_size:
                raise ValueError(f"Empty or irregular build output: {path}")
            summary["count"] += 1
            summary["bytes"] += st.st_size
    return {"modules": len(modules), "facets": facets}


def main():
    root, report = map(Path, sys.argv[1:])
    request = urllib.request.Request(URL, headers={"User-Agent": "RiemannHypothesisCache/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response:
        manifest = response.read(16 * 1024 * 1024 + 1)
    if hashlib.sha256(manifest).hexdigest() != PIN:
        raise ValueError("Frozen manifest digest mismatch")
    lines = gzip.decompress(manifest).splitlines()
    if json.loads(lines[0])["modules"] != TOTAL or len(lines) != TOTAL + 1:
        raise ValueError("Frozen module count mismatch")
    result = check_facets(root / ".lake/build", map(json.loads, lines[1:]))
    result["manifest_sha256"] = PIN
    report.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
