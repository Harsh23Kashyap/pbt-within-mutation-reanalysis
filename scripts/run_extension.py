"""Sealed extension run on the 32-project evaluation cohort. Refuses to start if the seal is broken or a run record exists."""
import json
import sys
import time

from runner_common import PKG, Refused, check_inputs, check_seal, integrity, run_stage

PYTHON = PKG / "environment/.venv/bin/python"
RECORD = PKG / "results/extension-run.json"


def preflight(pkg=PKG, record=RECORD):
    check_seal(pkg)
    if record.exists():
        raise Refused(f"{record.name} already exists; a correction needs AMENDMENT-<n>.md and a new run directory")
    check_inputs()


def main():
    try:
        preflight()
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    run_dir, out, receipt = run_stage(PKG, "extension", "extension", PYTHON, timeout=3600)
    rec = {
        "ran": True, "exit_code": receipt["returncode"], "timed_out": receipt["timed_out"], "seconds": receipt["seconds"],
        "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "run_dir": str(run_dir.relative_to(PKG)),
        "outputs": [str(p.relative_to(PKG)) for p in sorted(run_dir.iterdir())],
        "failure_kept": receipt["returncode"] != 0,
    }
    with integrity.open_new(str(RECORD)) as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    print(json.dumps(rec))
    return 0 if receipt["returncode"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
