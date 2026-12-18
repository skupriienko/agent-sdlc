"""Real-world pipeline: track partial epic completion and idempotent updates."""

from __future__ import annotations

import tempfile
from pathlib import Path

from agent_sdlc import SDLCManager


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        mgr = SDLCManager(Path(tmp) / "artifacts")
        epic_dir = mgr.init_epic("payment-gateway")

        # Customize intent.md and simulate missing receipt.md
        (epic_dir / "intent.md").write_text(
            "# 1. PLAN\n- Problem: Timeout on checkout\n", encoding="utf-8"
        )
        (epic_dir / "receipt.md").unlink()

        partial = mgr.report("payment-gateway")
        print(f"Partial complete={partial.complete}, receipt={partial.phases['receipt']}")

        # Re-running init_epic restores missing files without overwriting intent.md
        mgr.init_epic("payment-gateway")
        restored = mgr.report("payment-gateway")
        print(f"Restored complete={restored.complete}")
        assert "Timeout on checkout" in (epic_dir / "intent.md").read_text(encoding="utf-8")


if __name__ == "__main__":
    main()
