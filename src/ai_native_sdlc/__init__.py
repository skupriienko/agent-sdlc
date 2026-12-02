"""ai-native-sdlc: 6-Phase Artifact Loop Engine & Spec-Driven Development."""

from ai_native_sdlc.loop import (
    PHASE_TEMPLATES,
    PHASES,
    EpicReport,
    SDLCManager,
    sanitize_epic_name,
)

__version__ = "1.1.0"

__all__ = [
    "PHASES",
    "PHASE_TEMPLATES",
    "EpicReport",
    "SDLCManager",
    "__version__",
    "sanitize_epic_name",
]
