"""Mutation testing readiness and sharp boundary tests for ai_native_sdlc."""

from __future__ import annotations

from pathlib import Path

import pytest
import tomllib

from ai_native_sdlc import PHASES, SDLCManager, sanitize_epic_name


def test_mutmut_configuration_present() -> None:
    pyproj_path = Path(__file__).resolve().parents[2] / "pyproject.toml"
    cfg = tomllib.loads(pyproj_path.read_text(encoding="utf-8"))
    mut = cfg["tool"]["mutmut"]
    assert mut["paths_to_mutate"] == ["src/ai_native_sdlc/"]
    assert mut["tests_dir"] == ["tests/"]
    assert "-m" in mut["pytest_add_cli_args_test_selection"]


def test_boundary_killers_for_sanitization_and_completion(tmp_path: Path) -> None:
    # Kills mutations changing [a-zA-Z0-9] or strip("-")
    assert sanitize_epic_name("-a-") == "a"
    assert sanitize_epic_name("0") == "0"
    assert sanitize_epic_name("Z") == "Z"
    with pytest.raises(ValueError):
        sanitize_epic_name("_")
    with pytest.raises(ValueError):
        sanitize_epic_name("-_-")

    # Kills mutations in all(status.values()) or phase count
    mgr = SDLCManager(tmp_path / "artifacts")
    epic_dir = mgr.init_epic("mut-epic")
    assert len(PHASES) == 6
    assert mgr.report("mut-epic").complete is True
    (epic_dir / "tasks.md").unlink()
    rep = mgr.report("mut-epic")
    assert rep.complete is False
    assert sum(1 for v in rep.phases.values() if v) == 5
