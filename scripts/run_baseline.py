"""Baseline replay on the development slice (runs before the seal; touches only the 8 slice projects)."""
import sys

from runner_common import PKG, Refused, check_inputs, run_stage

PYTHON = PKG / "environment/.venv/bin/python"


def main():
    try:
        check_inputs()
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    run_dir, out, receipt = run_stage(PKG, "baseline", "baseline", PYTHON, timeout=1800)
    print(f"{run_dir.relative_to(PKG)} returncode={receipt['returncode']} seconds={receipt['seconds']}")
    return 0 if receipt["returncode"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
