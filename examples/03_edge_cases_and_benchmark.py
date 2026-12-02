"""Edge cases and throughput benchmark for ai_native_sdlc."""

from __future__ import annotations

import tempfile
import time
from pathlib import Path

from ai_native_sdlc import SDLCManager, sanitize_epic_name


def main() -> None:
    for bad in ["___", "../etc/passwd", "---"]:
        try:
            res = sanitize_epic_name(bad)
            print(f"Sanitized {bad!r} -> {res!r}")
        except ValueError as exc:
            print(f"Rejected {bad!r}: {exc}")

    with tempfile.TemporaryDirectory() as tmp:
        mgr = SDLCManager(Path(tmp) / "artifacts")
        t0 = time.perf_counter()
        for i in range(100):
            mgr.init_epic(f"bench-{i:03d}")
        elapsed = time.perf_counter() - t0
        print(f"Initialized 100 epics in {elapsed:.4f}s (count={len(mgr.list_epics())})")


if __name__ == "__main__":
    main()
