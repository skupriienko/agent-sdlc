# agent-sdlc

[![Version](https://img.shields.io/badge/version-1.1.1-blue.svg)](https://github.com/skupriienko/agent-sdlc/releases)
[![CI](https://github.com/skupriienko/agent-sdlc/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/agent-sdlc/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

AI coding agents often edit source files before agreeing on a specification, rollback plan, or test lock. `agent-sdlc` prevents premature code drift by enforcing a deterministic 6-phase Markdown artifact loop (`intent.md` -> `spec.md` -> `plan.md` -> `tasks.md` -> `test_lock.md` -> `receipt.md`) with strict CWE-22 path confinement and zero runtime dependencies.

## Quickstart

```bash
pip install -e .
sdlc init user-auth-epic
sdlc check user-auth-epic
sdlc list
```

```python
from agent_sdlc import SDLCManager

manager = SDLCManager(base_dir="./artifacts")
epic_dir = manager.init_epic("payment-gateway")
report = manager.report("payment-gateway")
print(report.complete, manager.list_epics())
```

Runnable examples:

```bash
python examples/01_quickstart.py
python examples/02_real_world_pipeline.py
python examples/03_edge_cases_and_benchmark.py
```

## CLI & Python API

| Surface | Signature / Command | Purpose |
| :--- | :--- | :--- |
| CLI | `sdlc init <epic> [--dir PATH]` | Scaffold all 6 phase Markdown files idempotently |
| CLI | `sdlc check <epic> [--dir PATH]` | Print JSON completion report; exit `1` if incomplete |
| CLI | `sdlc list [--dir PATH] [--json]` | List all active epic directories |
| Python | `SDLCManager.init_epic(epic_name)` | Create missing phase files inside confined `base_dir` |
| Python | `SDLCManager.report(epic_name)` | Return typed `EpicReport` |
| Python | `SDLCManager.list_epics()` | Return sorted list of epic names |
| Python | `sanitize_epic_name(epic_name)` | Normalize name and block CWE-22 traversal |

## Technical Architecture & Specialist Reference

- **Artifact Model:** Six plain Markdown files (`PHASES`) stored per epic directory so plans remain git-diffable and tool-agnostic without a database.
- **Path Confinement:** `sanitize_epic_name()` normalizes characters outside `[a-zA-Z0-9_-]`, rejects empty/punctuation-only names, and `SDLCManager` verifies `Path.resolve().is_relative_to(base_dir.resolve())` before any filesystem write.
- **Idempotency:** `init_epic()` checks `file_path.exists()` before writing templates so existing human or agent edits are never overwritten.
- **Specifications:** See [docs/spec.md](docs/spec.md) and [docs/ARCHITECTURE_AND_RATIONALE.md](docs/ARCHITECTURE_AND_RATIONALE.md).

## Testing & Verification

```bash
pytest -q -W error --cov=agent_sdlc --cov-branch tests/
ruff check src tests examples
mypy --strict src/agent_sdlc
bandit -q -r src/agent_sdlc
```

## When NOT to Use

- Do not use `agent-sdlc` for trivial one-line fixes where six artifact files add unnecessary ceremony.
- Do not use it as a runtime workflow orchestrator; it manages static Markdown planning artifacts on disk.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

MIT © [Serhii Kupriienko](https://github.com/skupriienko)
