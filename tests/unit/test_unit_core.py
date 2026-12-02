"""Unit tests for ai_native_sdlc core logic."""

from __future__ import annotations

from pathlib import Path

import pytest

from ai_native_sdlc import (
    PHASE_TEMPLATES,
    PHASES,
    EpicReport,
    SDLCManager,
    __version__,
    sanitize_epic_name,
)


def test_version_matches_expected() -> None:
    assert __version__ == "1.1.0"


def test_phases_order_and_templates_complete() -> None:
    assert PHASES == ["intent", "spec", "plan", "tasks", "test_lock", "receipt"]
    assert set(PHASE_TEMPLATES.keys()) == set(PHASES)
    for phase in PHASES:
        assert len(PHASE_TEMPLATES[phase].strip()) > 0


def test_sanitize_epic_name_valid_cases() -> None:
    assert sanitize_epic_name("user-auth") == "user-auth"
    assert sanitize_epic_name("epic_01") == "epic_01"
    assert sanitize_epic_name("  feature/login  ") == "feature-login"
    assert sanitize_epic_name("---a---") == "a"


def test_sanitize_epic_name_rejects_underscores_only() -> None:
    with pytest.raises(ValueError, match="alphanumeric"):
        sanitize_epic_name("___")


def test_sanitize_epic_name_rejects_punctuation_and_empty() -> None:
    for bad in ["", "   ", "---", "..", "../..", "///", "___---___"]:
        with pytest.raises(ValueError):
            sanitize_epic_name(bad)


def test_sanitize_epic_name_blocks_traversal_separators() -> None:
    sanitized = sanitize_epic_name("../../etc/passwd")
    assert "/" not in sanitized
    assert "\\" not in sanitized
    assert ".." not in sanitized
    assert sanitized == "..-..-etc-passwd" or sanitized.endswith("etc-passwd")


def test_epic_report_to_dict() -> None:
    phases = {p: True for p in PHASES}
    rep = EpicReport(epic="demo", complete=True, phases=phases)
    d = rep.to_dict()
    assert d == {"epic": "demo", "complete": True, "phases": phases}


def test_init_epic_creates_all_six_files(tmp_path: Path) -> None:
    mgr = SDLCManager(tmp_path / "artifacts")
    epic_dir = mgr.init_epic("billing-v2")
    assert epic_dir == (tmp_path / "artifacts" / "billing-v2").resolve()
    for phase in PHASES:
        f = epic_dir / f"{phase}.md"
        assert f.is_file()
        assert f.read_text(encoding="utf-8") == PHASE_TEMPLATES[phase]


def test_init_epic_is_idempotent_preserving_edits(tmp_path: Path) -> None:
    mgr = SDLCManager(tmp_path / "artifacts")
    epic_dir = mgr.init_epic("idempotent-epic")
    intent_file = epic_dir / "intent.md"
    intent_file.write_text("# Custom Intent\n", encoding="utf-8")
    mgr.init_epic("idempotent-epic")
    assert intent_file.read_text(encoding="utf-8") == "# Custom Intent\n"


def test_report_incomplete_when_phase_missing(tmp_path: Path) -> None:
    mgr = SDLCManager(tmp_path / "artifacts")
    epic_dir = mgr.init_epic("partial-epic")
    (epic_dir / "receipt.md").unlink()
    rep = mgr.report("partial-epic")
    assert rep.epic == "partial-epic"
    assert rep.complete is False
    assert rep.phases["receipt"] is False
    assert rep.phases["intent"] is True


def test_check_epic_backward_compatible_dict(tmp_path: Path) -> None:
    mgr = SDLCManager(tmp_path / "artifacts")
    mgr.init_epic("compat-epic")
    res = mgr.check_epic("compat-epic")
    assert res["epic"] == "compat-epic"
    assert res["complete"] is True
    assert all(res["phases"][p] is True for p in PHASES)


def test_list_epics_empty_and_sorted(tmp_path: Path) -> None:
    mgr = SDLCManager(tmp_path / "nonexistent")
    assert mgr.list_epics() == []

    mgr.init_epic("zeta")
    mgr.init_epic("alpha")
    (mgr.base_dir / ".hidden").mkdir()
    (mgr.base_dir / "stray.txt").write_text("x", encoding="utf-8")
    assert mgr.list_epics() == ["alpha", "zeta"]
