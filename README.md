# ai-native-sdlc

[![CI](https://github.com/skupriienko/ai-native-sdlc/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/ai-native-sdlc/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

AI coding agents often jump straight into editing source files without a specification, rollback plan, or test lock. `ai-native-sdlc` enforces a deterministic 6-phase Markdown artifact loop (`intent.md` -> `spec.md` -> `plan.md` -> `tasks.md` -> `test_lock.md` -> `receipt.md`) with strict CWE-22 path confinement and zero runtime dependencies.

## Quickstart

```bash
pip install -e .
sdlc init user-auth-epic
sdlc check user-auth-epic
sdlc list
```

```python
from ai_native_sdlc import SDLCManager

manager = SDLCManager(base_dir="./artifacts")
epic_dir = manager.init_epic("payment-gateway")
report = manager.report("payment-gateway")
print(report.complete, manager.list_epics())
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

## Testing & Verification

```bash
pytest -q -W error --cov=ai_native_sdlc --cov-branch tests/
ruff check src tests examples
mypy --strict src/ai_native_sdlc
bandit -q -r src/ai_native_sdlc
```

## When NOT to Use

- Do not use `ai-native-sdlc` for trivial one-line fixes where six artifact files add unnecessary ceremony.
- Do not use it as a runtime workflow orchestrator; it manages static Markdown planning artifacts on disk.

## License

MIT © [Serhii Kupriienko](https://github.com/skupriienko)
