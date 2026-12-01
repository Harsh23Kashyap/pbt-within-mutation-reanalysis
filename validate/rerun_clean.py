#!/usr/bin/env python3
"""Clean rerun of every registered method and control for study-007.

1. Builds a fresh environment from environment/uv.lock with the uv cache disabled.
2. Reruns the baseline and extension CLI stages into a new directory, with the cleared
   environment PROTOCOL.md describes and no bytecode cache (python -B and an empty
   PYTHONPYCACHEPREFIX).
3. Compares each output with the first run by PROTOCOL.md `## Rerun tolerance`: point
   estimates to 1e-9 relative, bootstrap bounds exactly, counts and labels exactly.

Writes results/rerun.json once. The producer code runs only as a subprocess.

Usage: python3 validate/rerun_clean.py
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
ROOT = PKG.parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
from prt import integrity  # noqa: E402

CSV = ROOT / "cache/coblenz-pbt-artifact/unzipped/results_w_cov_test.csv"
LOC = ROOT / "cache/coblenz-pbt-artifact/python-pbt-eval/mutation-testing/data/loc.txt"
FIRST = {"baseline": "results/baseline/run-20261201T104252/baseline.json",
         "extension": "results/extension/run-20261201T105606/extension.json"}
BOOT_KEYS = {"ci", "cluster_ci", "ratio_ci", "degenerate_fraction", "half_width", "interval",
             "log_or_full_mh_interval", "log_or_paper_pooled_interval"}
TIMING = re.compile(r"^(seconds.*|started|finished)$")
REL = 1e-9
RECORD = PKG / "results/rerun.json"


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


def parts(path):
    return [p for p in re.split(r"[.\[\]]", path) if p and not p.isdigit()]


def compare(first, second, name):
    a, b = dict(leaves(first)), dict(leaves(second))
    compared, excluded, differences = [], [], []
    tally = {"bootstrap exact": 0, "point 1e-9 relative": 0, "exact (count, label, flag)": 0, "bitwise equal": 0}
    for path in sorted(set(a) | set(b)):
        full = f"{name}:{path}"
        if any(TIMING.match(p) for p in parts(path)):
            excluded.append(full)
            continue
        if path not in a or path not in b:
            differences.append({"field": full, "first": a.get(path, "<absent>"), "rerun": b.get(path, "<absent>")})
            continue
        x, y = a[path], b[path]
        compared.append(full)
        tally["bitwise equal"] += json.dumps(x) == json.dumps(y)
        is_float = isinstance(x, float) and isinstance(y, float)
        if is_float and BOOT_KEYS & set(parts(path)):
            tally["bootstrap exact"] += 1
            ok = x == y or (math.isnan(x) and math.isnan(y))
        elif is_float:
            tally["point 1e-9 relative"] += 1
            ok = (x == y or (math.isnan(x) and math.isnan(y))
                  or (math.isfinite(x) and math.isfinite(y) and abs(x - y) <= REL * max(abs(x), abs(y))))
        else:
            tally["exact (count, label, flag)"] += 1
            ok = x == y
        if not ok:
            differences.append({"field": full, "first": x, "rerun": y})
    return compared, excluded, differences, tally


def main():
    if RECORD.exists():
        sys.exit(f"refusing to overwrite {RECORD.relative_to(PKG)}")
    stamp = time.strftime("%Y%m%dT%H%M%S")
    run_dir = PKG / "results" / "rerun" / f"run-{stamp}"
    run_dir.mkdir(parents=True, exist_ok=False)
    venv = PKG / "environment" / f".venv-rerun-{stamp}"
    pycache = run_dir / "empty-pycache-prefix"
    pycache.mkdir()
    progress = PKG / "results" / "rerun" / "progress.jsonl"
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    commands, receipts = [], []

    build_env = {**os.environ, "UV_PROJECT_ENVIRONMENT": str(venv), "UV_NO_CACHE": "1"}
    uv = shutil.which("uv") or "/opt/homebrew/bin/uv"
    build = [uv, "sync", "--project", str(PKG / "environment"), "--frozen", "--no-cache", "--python", "3.13"]
    commands.append("UV_PROJECT_ENVIRONMENT=" + str(venv) + " UV_NO_CACHE=1 " + " ".join(build))
    integrity.append_progress(str(progress), {"event": "start", "step": "build environment", "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
    rec = integrity.run_with_receipt(build, str(run_dir / "receipt-build-env.json.gz"), cwd=str(PKG), timeout=1800, env=build_env)
    receipts.append(str((run_dir / "receipt-build-env.json.gz").relative_to(PKG)))
    integrity.append_progress(str(progress), {"event": "end", "step": "build environment", "returncode": rec["returncode"], "seconds": rec["seconds"]})
    python = venv / "bin" / "python"
    if rec["returncode"] != 0 or not python.exists():
        print(rec["stderr"][-2000:], file=sys.stderr)
        sys.exit("environment build failed; receipt kept")
    freeze = subprocess.run([uv, "pip", "freeze", "--no-cache", "--python", str(python)], capture_output=True, text=True).stdout
    version = subprocess.run([str(python), "-c", "import sys; print(sys.version.split()[0])"], capture_output=True, text=True).stdout.strip()
    with integrity.open_new(str(run_dir / "pip-freeze.txt")) as f:
        f.write(freeze)

    clean = {"PATH": "/usr/bin:/bin", "PYTHONPATH": str(PKG / "src"), "PYTHONHASHSEED": "0",
             "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1", "LC_ALL": "C",
             "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": str(pycache)}
    all_compared, all_excluded, all_diffs, tallies, outputs = [], [], [], {}, []
    for stage in ("baseline", "extension"):
        out = run_dir / f"{stage}.json"
        cmd = [str(python), "-B", "-m", "pbt_strat.cli", stage, "--csv", str(CSV), "--loc", str(LOC), "--out", str(out)]
        commands.append("env -i " + " ".join(f"{k}={v}" for k, v in clean.items()) + " " + " ".join(cmd))
        integrity.append_progress(str(progress), {"event": "start", "step": stage, "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
        receipt_path = run_dir / f"receipt-{stage}.json.gz"
        rec = integrity.run_with_receipt(cmd, str(receipt_path), cwd=str(PKG), timeout=3600, env=clean, inputs=[str(CSV), str(LOC)])
        receipts.append(str(receipt_path.relative_to(PKG)))
        integrity.append_progress(str(progress), {"event": "end", "step": stage, "returncode": rec["returncode"], "seconds": rec["seconds"]})
        for kind in ("stdout", "stderr"):
            with integrity.open_new(str(run_dir / f"{stage}-{kind}.txt")) as f:
                f.write(rec[kind])
        if rec["returncode"] != 0 or not out.exists():
            all_diffs.append({"field": f"{stage}.json", "first": "present", "rerun": f"exit {rec['returncode']}"})
            continue
        outputs.append(str(out.relative_to(PKG)))
        first = json.load(open(PKG / FIRST[stage]))
        compared, excluded, diffs, tally = compare(first, json.load(open(out)), f"{stage}.json")
        all_compared += compared
        all_excluded += excluded
        all_diffs += diffs
        tallies[stage] = {**tally, "leaves_compared": len(compared)}

    leftovers = [str(p.relative_to(PKG)) for p in pycache.rglob("*") if p.is_file()]
    shutil.rmtree(venv)
    record = {
        "label": "clean rerun",
        "environment": (f"fresh venv built from environment/uv.lock with the uv cache disabled (uv sync --frozen --no-cache), "
                        f"Python {version}; analysis run with a cleared environment (PATH /usr/bin:/bin, no credentials, one BLAS thread, "
                        f"PYTHONHASHSEED 0), python -B and an empty PYTHONPYCACHEPREFIX; venv removed after the run"),
        "started": started,
        "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "run_dir": str(run_dir.relative_to(PKG)),
        "first_runs": FIRST,
        "outputs": outputs,
        "receipts": receipts,
        "packages": [l for l in freeze.splitlines() if l.strip()],
        "bytecode_files_written": leftovers,
        "commands": commands,
        "compared": all_compared,
        "excluded_fields": all_excluded,
        "tolerances": {"point estimates": "relative 1e-9 (PROTOCOL.md Rerun tolerance)",
                       "bootstrap bounds and degenerate fractions": "exact (same lockfile)",
                       "counts, labels and flags": "exact"},
        "tally": tallies,
        "matched": not all_diffs and len(outputs) == 2,
        "differences": all_diffs,
    }
    with integrity.open_new(str(RECORD)) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({"matched": record["matched"], "differences": len(all_diffs), "tally": tallies}))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
