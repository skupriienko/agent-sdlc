"""Property-based tests using Hypothesis for ai_native_sdlc."""

from __future__ import annotations

import re
import tempfile
from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, invariant, rule

from ai_native_sdlc import PHASES, SDLCManager, sanitize_epic_name


@given(st.text(min_size=0, max_size=80))
@settings(max_examples=150)
def test_sanitize_epic_name_invariants(raw: str) -> None:
    try:
        clean = sanitize_epic_name(raw)
    except ValueError:
        assert not re.search(r"[a-zA-Z0-9]", raw)
        return

    assert len(clean) >= 1
    assert re.search(r"[a-zA-Z0-9]", clean)
    assert not clean.startswith("-")
    assert not clean.endswith("-")
    assert "/" not in clean
    assert "\\" not in clean
    assert re.fullmatch(r"[a-zA-Z0-9_-]+", clean)


class SDLCStateMachine(RuleBasedStateMachine):
    def __init__(self) -> None:
        super().__init__()
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name) / "artifacts"
        self.mgr = SDLCManager(self.base)
        self.epics: set[str] = set()

    def teardown(self) -> None:
        self._tmp.cleanup()

    @rule(name=st.from_regex(r"[a-z][a-z0-9_-]{0,15}", fullmatch=True))
    def create_epic(self, name: str) -> None:
        clean = sanitize_epic_name(name)
        epic_dir = self.mgr.init_epic(name)
        assert epic_dir.is_relative_to(self.mgr.base_dir)
        self.epics.add(clean)

    @rule(name=st.from_regex(r"[a-z][a-z0-9_-]{0,15}", fullmatch=True))
    def check_or_remove_phase(self, name: str) -> None:
        clean = sanitize_epic_name(name)
        rep = self.mgr.report(name)
        if clean in self.epics:
            assert set(rep.phases.keys()) == set(PHASES)
        else:
            assert rep.complete is False

    @invariant()
    def listed_epics_match_created(self) -> None:
        assert set(self.mgr.list_epics()) == self.epics


TestSDLCStateMachine = SDLCStateMachine.TestCase
