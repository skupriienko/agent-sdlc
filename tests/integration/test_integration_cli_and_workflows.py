"""Integration tests for ai_native_sdlc CLI and file workflows."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def _run_cli(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    src_dir = str(Path(__file__).resolve().parents[2] / "src")
    env["PYTHONPATH"] = f"{src_dir}{os.pathsep}{env.get('PYTHONPATH', '')}"
    return subprocess.run(
        [sys.executable, "-m", "ai_native_sdlc.cli", *args],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_init_check_and_list_workflow(tmp_path: Path) -> None:
    base = tmp_path / "artifacts"

    init_res = _run_cli(["init", "auth-flow", "--dir", str(base)], tmp_path)
    assert init_res.returncode == 0
    assert "Initialized 6-phase SDLC artifacts" in init_res.stdout

    check_res = _run_cli(["check", "auth-flow", "--dir", str(base)], tmp_path)
    assert check_res.returncode == 0
    payload = json.loads(check_res.stdout)
    assert payload["epic"] == "auth-flow"
    assert payload["complete"] is True

    list_res = _run_cli(["list", "--dir", str(base)], tmp_path)
    assert list_res.returncode == 0
    assert list_res.stdout.strip().splitlines() == ["auth-flow"]

    list_json = _run_cli(["list", "--dir", str(base), "--json"], tmp_path)
    assert list_json.returncode == 0
    assert json.loads(list_json.stdout) == ["auth-flow"]


def test_cli_check_exits_nonzero_when_incomplete(tmp_path: Path) -> None:
    base = tmp_path / "artifacts"
    _run_cli(["init", "broken-epic", "--dir", str(base)], tmp_path)
    (base / "broken-epic" / "spec.md").unlink()

    check_res = _run_cli(["check", "broken-epic", "--dir", str(base)], tmp_path)
    assert check_res.returncode == 1
    payload = json.loads(check_res.stdout)
    assert payload["complete"] is False
    assert payload["phases"]["spec"] is False


def test_cli_list_empty_dir(tmp_path: Path) -> None:
    base = tmp_path / "empty_artifacts"
    res = _run_cli(["list", "--dir", str(base)], tmp_path)
    assert res.returncode == 0
    assert res.stdout.strip() == ""
