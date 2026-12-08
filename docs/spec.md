# agent-sdlc Technical Specification

## 1. Scope & Guarantees
`agent-sdlc` provides a zero-dependency Python 3.10+ engine (`agent_sdlc`) and CLI (`sdlc`) that enforces a 6-phase Spec-Driven Development (SDD) artifact loop on disk:

1. `intent.md` — problem statement and scope boundary
2. `spec.md` — formal interface and acceptance contract
3. `plan.md` — implementation and rollback strategy
4. `tasks.md` — atomic work breakdown
5. `test_lock.md` — pre-edit verification lock
6. `receipt.md` — completion evidence and sign-off

## 2. Public Interfaces
- `PHASES: tuple[str, ...]` — ordered tuple of the six phase filenames.
- `PHASE_TEMPLATES: dict[str, str]` — default Markdown scaffolding per phase.
- `sanitize_epic_name(epic_name: str) -> str` — normalizes non-`[a-zA-Z0-9_-]` characters to `-`, strips leading/trailing `-`, and raises `ValueError` if no ASCII alphanumeric character remains.
- `SDLCManager(base_dir: Path | str = Path("."))`
  - `init_epic(epic_name: str) -> Path` — idempotently creates `<base_dir>/<sanitized>/` and writes missing phase files without overwriting existing content; verifies `Path.resolve().is_relative_to(base_dir.resolve())`.
  - `report(epic_name: str) -> EpicReport` — returns typed `EpicReport(epic, path, missing, present, complete)`.
  - `list_epics() -> list[str]` — returns sorted non-hidden directory names under `base_dir`.
- CLI (`sdlc`):
  - `sdlc init <epic> [--dir PATH]`
  - `sdlc check <epic> [--dir PATH]` (exits `0` when all 6 phases exist, `1` otherwise)
  - `sdlc list [--dir PATH] [--json]`

## 3. Security & Non-Goals
- **CWE-22 Path Confinement:** All epic directories are validated with `Path.resolve()` and `is_relative_to()` against `base_dir`.
- **Non-Goals:** `agent-sdlc` does not execute tasks, manage git branches, or store state in an external database.
