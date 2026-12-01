"""Shared guards for the runners: seal check, pinned inputs, write-once run directories, receipts."""
import os
import sys
import time
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
ROOT = PKG.parents[1]
TOOLKIT = Path(os.environ.get("PRT_TOOLKIT", ROOT / "toolkit"))
sys.path.insert(0, str(TOOLKIT))

from prt import integrity  # noqa: E402

CSV = Path(os.environ.get("PBT_RESULTS_CSV", ROOT / "cache/coblenz-pbt-artifact/unzipped/results_w_cov_test.csv"))
LOC = Path(os.environ.get("PBT_LOC_TXT", ROOT / "cache/coblenz-pbt-artifact/python-pbt-eval/mutation-testing/data/loc.txt"))
PINNED = {
    "results_w_cov_test.csv": "44605add2f4bdad480d175e4055ca50cd551a2566cb04d4a14a5acd7a4bf9cd9",
    "loc.txt": "057676cd2ed48cbb1e6ee8f060355d8288b6c8b1fd9b75ea40e13c50197b6ee4",
}


class Refused(RuntimeError):
    pass


def check_seal(pkg):
    seal = Path(pkg) / "results/freeze.json"
    if not seal.exists():
        raise Refused("no seal at results/freeze.json; seal PROTOCOL.md and the code first")
    problems = integrity.check_seal(str(pkg))
    if problems:
        raise Refused(f"seal broken: {problems}")


def check_inputs(csv=CSV, loc=LOC):
    for path, key in ((csv, "results_w_cov_test.csv"), (loc, "loc.txt")):
        if not Path(path).exists():
            raise Refused(f"input missing: {path}")
        digest = integrity.sha256_file(str(path))
        if digest != PINNED[key]:
            raise Refused(f"input {path} has SHA-256 {digest}, expected {PINNED[key]}")


def new_run_dir(pkg, kind):
    run_dir = Path(pkg) / "results" / kind / time.strftime("run-%Y%m%dT%H%M%S")
    run_dir.mkdir(parents=True, exist_ok=False)
    return run_dir


def clean_env(pkg):
    """No credentials or user settings reach the analysis process; one thread keeps sums in a fixed order."""
    return {"PATH": "/usr/bin:/bin", "PYTHONPATH": str(Path(pkg) / "src"), "PYTHONHASHSEED": "0",
            "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1", "LC_ALL": "C"}


def run_stage(pkg, kind, stage, python, timeout):
    run_dir = new_run_dir(pkg, kind)
    progress = Path(pkg) / "results" / kind / "progress.jsonl"
    out = run_dir / f"{stage}.json"
    integrity.append_progress(str(progress), {"event": "start", "run": run_dir.name, "stage": stage, "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
    cmd = [str(python), "-m", "pbt_strat.cli", stage, "--csv", str(CSV), "--loc", str(LOC), "--out", str(out)]
    receipt = integrity.run_with_receipt(cmd, str(run_dir / f"receipt-{stage}.json.gz"), cwd=str(pkg), timeout=timeout,
                                         env=clean_env(pkg), inputs=[str(CSV), str(LOC)])
    with integrity.open_new(str(run_dir / "stdout.txt")) as f:
        f.write(receipt["stdout"])
    with integrity.open_new(str(run_dir / "stderr.txt")) as f:
        f.write(receipt["stderr"])
    integrity.append_progress(str(progress), {"event": "end", "run": run_dir.name, "stage": stage, "returncode": receipt["returncode"],
                                              "timed_out": receipt["timed_out"], "seconds": receipt["seconds"]})
    return run_dir, out, receipt
