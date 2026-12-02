"""Quickstart example: initialize and verify a 6-phase SDLC epic."""

from __future__ import annotations

import tempfile
from pathlib import Path

from ai_native_sdlc import SDLCManager


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        mgr = SDLCManager(Path(tmp) / "artifacts")
        epic_dir = mgr.init_epic("user-auth-epic")
        report = mgr.report("user-auth-epic")
        print(f"Epic dir: {epic_dir}")
        print(f"Complete: {report.complete}")
        print(f"Epics: {mgr.list_epics()}")


if __name__ == "__main__":
    main()
