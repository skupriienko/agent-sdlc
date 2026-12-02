# Usage and Examples

## CLI Commands

```bash
sdlc init payment-gateway --dir .ai/artifacts
sdlc check payment-gateway --dir .ai/artifacts
sdlc list --dir .ai/artifacts --json
```

## Python API

```python
from ai_native_sdlc import SDLCManager, sanitize_epic_name

mgr = SDLCManager(".ai/artifacts")
epic = sanitize_epic_name("feature/auth-v2")
mgr.init_epic(epic)
report = mgr.report(epic)
assert report.complete
```
