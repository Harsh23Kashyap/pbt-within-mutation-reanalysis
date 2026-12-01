import json

import numpy as np

from pbt_strat import cli, data


def _write_synthetic(tmp_path, n_projects=14, n_mut=6, seed=3):
    rng = np.random.default_rng(seed)
    names = [f"proj_{i}" for i in range(n_projects)]
    (tmp_path / "loc.txt").write_text("Project Name,Lines of Python Code\n" + "".join(f"{n},100\n" for n in names))
    header = ["mutation", "killed?", "function", "coverage_percent", *data.CATEGORY_COLUMNS, "unit"]
    lines = [",".join(header)]
    for p_i, name in enumerate(names):
        n_unit, n_pbt = int(rng.integers(5, 40)), int(rng.integers(1, 5))
        for m in range(n_mut):
            empty = rng.random() < 0.3
            for u in range(n_unit):
                killed = rng.random() < 0.05
                lines.append(",".join([f"{m}_{name}", str(killed), f"unit_{u}", "80", *["0"] * 12, "1"]))
            for t in range(n_pbt):
                killed = (not empty) and rng.random() < 0.3
                flags = ["1" if k == t % 12 else "0" for k in range(12)]
                lines.append(",".join([f"{m}_{name}", str(killed), f"pbt_{t}", "80", *flags, "" if empty else "0"]))
    (tmp_path / "results.csv").write_text("\n".join(lines) + "\n")
    return tmp_path / "results.csv", tmp_path / "loc.txt"


def test_extension_path_runs_on_synthetic_data(tmp_path, monkeypatch):
    csv, loc = _write_synthetic(tmp_path)
    monkeypatch.setattr(cli.reported, "TABLE2", {n: (10, 5.0, 1, 1, 1) for n in data.read_project_names(loc)})
    out = tmp_path / "extension.json"
    assert cli.main(["extension", "--csv", str(csv), "--loc", str(loc), "--out", str(out)]) == 0
    rec = json.loads(out.read_text())
    assert set(rec["primary"]["ratios"]) == {"log_r_total", "log_r_coding", "log_r_strat"}
    assert rec["primary"]["projects"] == 6
    assert rec["secondary"]["all_40_projects"]["rows"] > 0
    assert "paper_coding_matches_fig21" in rec["secondary"]["all_40_projects"]


def test_baseline_path_runs_on_synthetic_data(tmp_path, monkeypatch):
    csv, loc = _write_synthetic(tmp_path)
    names = data.read_project_names(loc)
    fake = {n: (10, 5.0, 1, 1, 1) for n in names}
    monkeypatch.setattr(cli.reported, "TABLE2", fake)
    out = tmp_path / "baseline.json"
    assert cli.main(["baseline", "--csv", str(csv), "--loc", str(loc), "--out", str(out)]) == 0
    rec = json.loads(out.read_text())
    assert rec["table2"]["cells"] == 24
