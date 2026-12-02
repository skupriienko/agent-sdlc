"""Dual-mode fuzz harness (atheris + pytest deterministic adversarial corpus)."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pytest

from ai_native_sdlc import SDLCManager, sanitize_epic_name

try:
    import atheris  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover
    atheris = None


def fuzz_one_input(data: bytes) -> None:
    """Fuzz target for sanitize_epic_name and SDLCManager path confinement."""
    if atheris is not None:
        fdp = atheris.FuzzedDataProvider(data)
        raw = fdp.ConsumeUnicodeNoSurrogates(64)
    else:
        raw = data.decode("utf-8", errors="ignore")

    with tempfile.TemporaryDirectory() as tmp:
        mgr = SDLCManager(Path(tmp) / "artifacts")
        try:
            clean = sanitize_epic_name(raw)
        except ValueError:
            return
        epic_dir = mgr.init_epic(clean)
        assert epic_dir.is_relative_to(mgr.base_dir)
        assert mgr.report(clean).complete is True


def _build_adversarial_corpus() -> list[bytes]:
    seeds: list[bytes] = [
        b"",
        b"___",
        b"---",
        b"../etc/passwd",
        b"..\\..\\windows\\system32",
        b"\x00\xff\xfe",
        b"a" * 200,
        b"epic/with/slashes",
        b"unicode-\xf0\x9f\x9a\x80-epic",
    ]
    for i in range(300):
        seeds.append(bytes([(i * 37 + j * 13) % 256 for j in range((i % 32) + 1)]))
    return seeds


def test_fuzz_corpus_regression() -> None:
    corpus = _build_adversarial_corpus()
    assert len(corpus) >= 300
    for sample in corpus:
        fuzz_one_input(sample)


@pytest.mark.fuzz_long
def test_atheris_smoke_skip_unless_available() -> None:
    if atheris is None:
        pytest.skip("atheris not installed in current environment")
    atheris.Setup(sys.argv[:1], fuzz_one_input)
