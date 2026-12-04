"""Keep a capacity trace outside the loop image and propagate the verifier's exit."""
import json
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

GIB = 1024**3
HOST_FLOOR = 3 * GIB
VOLUME_FLOOR = GIB


def free_bytes(path):
    fs = os.statvfs(path)
    return fs.f_bavail * fs.f_frsize


def stage(evidence):
    path = evidence / "stage.txt"
    return path.read_text().strip() if path.exists() else "starting-verifier"


def stop_group(process):
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        process.wait(10)
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()


def supervise(command, volume, image, evidence, interval=15, host_floor=HOST_FLOOR,
              volume_floor=VOLUME_FLOOR):
    started = time.monotonic()
    process = subprocess.Popen(command, start_new_session=True)
    outcome = "interrupted"
    status = 1

    def on_signal(number, _frame):
        raise InterruptedError(f"received signal {number}")

    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, on_signal)
    try:
        with (evidence / "capacity.jsonl").open("a", buffering=1) as log:
            while True:
                current = stage(evidence)
                snapshot = {
                    "utc": datetime.now(timezone.utc).isoformat(),
                    "stage": current,
                    "host_available_bytes": free_bytes(image.parent),
                    "volume_available_bytes": free_bytes(volume),
                    "image_allocated_bytes": image.stat().st_blocks * 512,
                }
                print(json.dumps(snapshot), file=log)
                if snapshot["host_available_bytes"] < host_floor or snapshot["volume_available_bytes"] < volume_floor:
                    outcome, status = "capacity-floor", 75
                    print(outcome, json.dumps(snapshot), file=sys.stderr, flush=True)
                    break
                try:
                    status = process.wait(interval)
                except subprocess.TimeoutExpired:
                    continue
                outcome = "completed" if status == 0 and stage(evidence) == "completed" else "failed"
                if outcome != "completed" and status == 0:
                    status = 1
                break
    finally:
        if outcome not in ("completed", "failed") or process.poll() is None:
            stop_group(process)
        receipt = {
            "schema": 1,
            "outcome": outcome,
            "exit_code": status,
            "last_stage": stage(evidence),
            "elapsed_seconds": round(time.monotonic() - started, 2),
            "lake_no_build_rehash_main_passed": outcome == "completed",
            "whole_project_rebuilt_from_source": False,
        }
        (evidence / "result.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return status if status >= 0 else 128 - status


if __name__ == "__main__":
    root, image, evidence, tools = map(Path, sys.argv[1:])
    raise SystemExit(supervise(["bash", tools / "restore.sh", root, evidence, tools], root, image, evidence))
