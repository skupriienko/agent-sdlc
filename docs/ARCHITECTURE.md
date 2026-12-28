# agent-sdlc — Architecture

`agent-sdlc` (`v1.1.3`) prevents AI coding agents from editing source files before agreeing on a specification, rollback plan, or test lock. It enforces a deterministic 6-phase Markdown artifact loop (`intent.md` -> `spec.md` -> `plan.md` -> `tasks.md` -> `test_lock.md` -> `receipt.md`) with strict `CWE-22` path confinement, idempotent initialization, and zero external runtime dependencies.

## System Topology & Dataflow

```text
+-------------------------------------------------------------------------+
|                    Caller: Human / AI Coding Agent / CI                 |
|             `sdlc init <epic>` | `sdlc check <epic>` | `sdlc list`      |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                 agent_sdlc.sanitize_epic_name(epic_name)                |
|   - Normalizes characters outside [a-zA-Z0-9_-]                         |
|   - Rejects empty / punctuation-only names                              |
|   - Blocks CWE-22 path traversal (`../`, absolute paths, null bytes)    |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                 SDLCManager (base_dir="./artifacts")                    |
|   - Verifies Path.resolve().is_relative_to(base_dir.resolve())          |
|   - init_epic(): idempotent creation (checks file_path.exists())        |
|   - report(): evaluates all 6 PHASES -> typed EpicReport                |
|   - list_epics(): returns sorted active epic directory names            |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                 6-Phase Git-Diffable Markdown Artifacts                 |
|   <base_dir>/<epic>/intent.md                                           |
|   <base_dir>/<epic>/spec.md                                             |
|   <base_dir>/<epic>/plan.md                                             |
|   <base_dir>/<epic>/tasks.md                                            |
|   <base_dir>/<epic>/test_lock.md                                        |
|   <base_dir>/<epic>/receipt.md                                          |
+-------------------------------------------------------------------------+
```

## Module Breakdown

### 1. `src/agent_sdlc/` — Core Package (`dependencies = []`)
- **`SDLCManager`**: Manages epic directories inside a confined `base_dir`. Every filesystem write verifies `Path.resolve().is_relative_to(base_dir.resolve())` before touching disk.
- **`sanitize_epic_name(epic_name)`**: Normalizes arbitrary user/agent strings by stripping or rejecting characters outside `[a-zA-Z0-9_-]`, preventing `CWE-22` directory traversal, symlink escapes, or empty directory names.
- **`PHASES`**: Immutable ordered tuple of the 6 required Markdown artifacts (`intent.md`, `spec.md`, `plan.md`, `tasks.md`, `test_lock.md`, `receipt.md`).
- **`EpicReport`**: Typed dataclass returned by `SDLCManager.report(epic_name)` reporting completion status (`complete`), present files, and missing phases.
- **`src/agent_sdlc/cli.py`**: Entrypoint registered as `sdlc` in `pyproject.toml`, exposing `init`, `check`, and `list`.

## 6-Phase Artifact Lifecycle

| # | Artifact File | Role in Agentic SDLC | Gate Condition |
| :---: | :--- | :--- | :--- |
| 1 | `intent.md` | Capture problem statement, user value, and non-goals | Must exist before specification drafting |
| 2 | `spec.md` | Define formal contract, edge cases, and acceptance criteria | Reviewed prior to architectural planning |
| 3 | `plan.md` | Specify file-level changes, invariants, and rollback strategy | Approved before task slicing |
| 4 | `tasks.md` | Break plan into atomic, reviewable execution checkboxes | Tracks progress across agent turns |
| 5 | `test_lock.md` | Lock failing witness tests before implementation changes | Prevents anti-reward-hacking test deletion |
| 6 | `receipt.md` | Record final verification evidence, commands, and exit codes | Required before `sdlc check` exits `0` |

## CLI & Python API Surface

| Surface | Signature / Command | Purpose | Exit Code / Return |
| :--- | :--- | :--- | :--- |
| CLI | `sdlc init <epic> [--dir PATH]` | Scaffold all 6 phase Markdown files idempotently | `0` on success |
| CLI | `sdlc check <epic> [--dir PATH]` | Print JSON completion report for `<epic>` | `0` if complete, `1` if incomplete |
| CLI | `sdlc list [--dir PATH] [--json]` | List all active epic directories sorted alphabetically | `0` on success |
| Python | `SDLCManager.init_epic(epic_name)` | Create missing phase files inside confined `base_dir` | `Path` to epic directory |
| Python | `SDLCManager.report(epic_name)` | Inspect existing vs missing phase artifacts | `EpicReport` |
| Python | `SDLCManager.list_epics()` | Enumerate active epic names | `list[str]` |
| Python | `sanitize_epic_name(epic_name)` | Normalize name and block `CWE-22` traversal | Safe `str` or `ValueError` |

## Design Invariants

- **Idempotency:** `init_epic()` checks `file_path.exists()` prior to writing templates; re-running `sdlc init` never overwrites existing human or agent edits.
- **Path Confinement (`CWE-22`):** Both `sanitize_epic_name()` and `Path.resolve().is_relative_to(base_dir.resolve())` must pass before any directory or file creation.
- **Plain Markdown Durability:** All artifacts are plain UTF-8 Markdown files committed directly to git—no SQLite DB, no SaaS API, and no vendor lock-in.
- **Zero Runtime Dependencies:** Installs cleanly on stock Python `>=3.10` (`dependencies = []`) inside air-gapped CI runners and ephemeral sandboxes.
- **Deterministic Exit Codes:** `sdlc check <epic>` exits `1` whenever any of the 6 phase files is missing, making it trivially composable in CI/CD and `pre-commit` gates.

## Verification & Quality Gates

Configured in `pyproject.toml`:
- `pytest -q -W error --cov=agent_sdlc --cov-branch tests/` (with `fuzz_long` marker support)
- `ruff check src tests examples` (line-length 100, Python 3.10 target)
- `mypy --strict src/agent_sdlc`
- `bandit -q -r src/agent_sdlc`
- `mutmut` configured with `paths_to_mutate = ["src/agent_sdlc/"]`

## Failure Modes & Effects Analysis (AIAG-VDA FMEA)

| ID | Failure Mode | Potential Effect | Severity (1-10) | Mitigation |
| :--- | :--- | :--- | :---: | :--- |
| **FM-01** | Agent passes `../../etc/evil` as epic name | Arbitrary file write (`CWE-22`) | 10 | `sanitize_epic_name()` + `is_relative_to()` check |
| **FM-02** | Re-running `sdlc init` on active epic | Overwrites approved spec/tasks | 9 | Idempotent `file_path.exists()` guard before write |
| **FM-03** | Empty or punctuation-only epic name | Creates artifacts directly in `base_dir` | 8 | Reject empty/punctuation-only normalized names |
| **FM-04** | Agent skips `test_lock.md` or `receipt.md` | Unverified patch reaches merge | 9 | `sdlc check` exits `1` if any of 6 `PHASES` missing |
| **FM-05** | Symlink inside `base_dir` escapes root | Out-of-bounds directory write | 9 | `Path.resolve().is_relative_to(base_dir.resolve())` |
| **FM-06** | Hidden database state out of sync with git | Lost context across branches | 7 | Pure git-diffable Markdown files on disk |
| **FM-07** | Heavy SDK install breaks sandboxed CI | Gate skipped or unavailable | 6 | Zero runtime dependencies (`dependencies = []`) |

## Operational Boundaries

- **Best Fit:** Multi-file feature epics, security-sensitive refactors, and long-horizon autonomous coding agent sessions across Claude Code, Cursor, and Kilo Code.
- **Not a Replacement For:** Full runtime agent orchestrators, distributed issue trackers (Jira/Linear), or trivial single-line typo fixes.

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, and Python API
- [spec.md](spec.md) — Normative specification
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Ecosystem research, competitor profiles, and primary citations
