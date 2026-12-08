#!/usr/bin/env python3
"""Run all 25 finite mathematical checks; Python standard library and Node.js only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent


def fail(message):
    raise SystemExit(message)


def main():
    if sys.version_info < (3, 9):
        fail("Python 3.9 or newer is required.")
    if sys.flags.optimize or os.environ.get("PYTHONOPTIMIZE"):
        fail("Python optimization disables checker assertions: omit -O and unset PYTHONOPTIMIZE.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    parser.add_argument("--integrity-only", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "MANIFEST.json").read_text())
    for row in manifest["files"]:
        path = (ROOT / row["path"]).resolve()
        if ROOT not in path.parents or not path.is_file():
            fail("Missing or nonlocal input: " + row["path"])
        data = path.read_bytes()
        if len(data) != row["bytes"] or hashlib.sha256(data).hexdigest() != row["sha256"]:
            fail("Integrity mismatch: " + row["path"])
    print("PASS integrity: " + str(len(manifest["files"])) + " files", flush=True)
    if args.integrity_only:
        return
    node = shutil.which("node")
    if node is None:
        fail("Node.js is required; put node on PATH.")
    jobs = json.loads((ROOT / "jobs.json").read_text())
    if len(jobs) != 25 or len({j["name"] for j in jobs}) != 25:
        fail("Expected 25 distinct verification jobs.")
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    environment.pop("PYTHONOPTIMIZE", None)
    report = {"python": platform.python_version(),
              "node": subprocess.check_output([node, "--version"], text=True).strip(),
              "platform": platform.platform(), "checks": [], "passed": False}
    summary = args.output / "verification.json"
    for job in jobs:
        command = [node if job["runtime"] == "node" else sys.executable,
                   str(ROOT / job["program"])]
        if "certificate" in job:
            command += ["--certificate", str(args.output / job["certificate"])]
        print("RUN " + job["name"], flush=True)
        started = time.monotonic()
        result = subprocess.run(command, cwd=ROOT, env=environment,
                                capture_output=True, text=True)
        log = job["name"] + ".log"
        (args.output / log).write_text(result.stdout +
                                      ("\nSTDERR:\n" + result.stderr if result.stderr else ""))
        row = {"name": job["name"], "exit_code": result.returncode,
               "seconds": round(time.monotonic() - started, 3), "log": log}
        passed = result.returncode == 0
        if passed and "expected_json" in job:
            try:
                passed = json.loads(result.stdout) == json.loads((ROOT / job["expected_json"]).read_text())
            except (TypeError, ValueError):
                passed = False
            row["matches_expected_json"] = passed
        if passed and "certificate" in job:
            passed = ((args.output / job["certificate"]).read_bytes()
                      == (ROOT / job["expected_certificate"]).read_bytes())
            row["matches_expected_witnesses"] = passed
        row["passed"] = passed
        report["checks"].append(row)
        summary.write_text(json.dumps(report, indent=2) + "\n")
        if not passed:
            fail("FAIL " + job["name"] + "; inspect " + str(args.output / log))
        print("PASS " + job["name"], flush=True)
    report["passed"] = True
    report["total_seconds"] = round(sum(r["seconds"] for r in report["checks"]), 3)
    summary.write_text(json.dumps(report, indent=2) + "\n")
    print("PASS all 25 checks", flush=True)


if __name__ == "__main__":
    main()
