import json

import pytest

import run_extension
import runner_common
from pbt_strat import cli
from runner_common import Refused, integrity


def _fake_pkg(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("protocol\n")
    return tmp_path


def test_open_new_refuses_to_overwrite(tmp_path):
    target = tmp_path / "out.json"
    target.write_text("{}")
    with pytest.raises(FileExistsError):
        integrity.open_new(str(target))


def test_cli_refuses_existing_output(tmp_path):
    out = tmp_path / "baseline.json"
    out.write_text("{}")
    with pytest.raises(SystemExit):
        cli.main(["baseline", "--csv", "unused.csv", "--loc", "unused.txt", "--out", str(out)])


def test_extension_refuses_without_seal(tmp_path):
    pkg = _fake_pkg(tmp_path)
    with pytest.raises(Refused, match="no seal"):
        run_extension.preflight(pkg, pkg / "results/extension-run.json")


def test_extension_refuses_when_sealed_file_changes(tmp_path):
    pkg = _fake_pkg(tmp_path)
    integrity.seal(str(pkg), ["PROTOCOL.md"])
    (pkg / "PROTOCOL.md").write_text("edited after the seal\n")
    with pytest.raises(Refused, match="seal broken"):
        run_extension.preflight(pkg, pkg / "results/extension-run.json")


def test_extension_refuses_when_run_record_exists(tmp_path):
    pkg = _fake_pkg(tmp_path)
    integrity.seal(str(pkg), ["PROTOCOL.md"])
    record = pkg / "results/extension-run.json"
    record.write_text(json.dumps({"ran": True}))
    with pytest.raises(Refused, match="already exists"):
        run_extension.preflight(pkg, record)


def test_new_run_dir_never_reuses_a_directory(tmp_path, monkeypatch):
    monkeypatch.setattr(runner_common.time, "strftime", lambda fmt: "run-fixed")
    runner_common.new_run_dir(tmp_path, "extension")
    with pytest.raises(FileExistsError):
        runner_common.new_run_dir(tmp_path, "extension")


def test_inputs_are_pinned(tmp_path):
    fake = tmp_path / "results_w_cov_test.csv"
    fake.write_text("mutation,killed?\n")
    with pytest.raises(Refused, match="SHA-256"):
        runner_common.check_inputs(csv=fake, loc=runner_common.LOC)
