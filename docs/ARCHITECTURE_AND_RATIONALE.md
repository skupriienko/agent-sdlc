# Architecture and Rationale

## 1. CS / OS / Filesystem Fundamentals
`ai-native-sdlc` models a software change as six deterministic Markdown files (`intent.md`, `spec.md`, `plan.md`, `tasks.md`, `test_lock.md`, `receipt.md`) inside a confined directory tree. Directory resolution uses `Path.resolve()` and `Path.is_relative_to()` to enforce POSIX/NTFS path containment.

## 2. Threat Model & Failure Modes
1. **Unstructured Agent Drift:** Coding agents edit files before agreeing on contracts or rollback plans.
2. **CWE-22 Path Traversal:** Untrusted epic names (`../../etc/passwd`, `___`, control characters) could escape `base_dir` or create hidden/ambiguous directories.
3. **Destructive Re-initialization:** Re-running scaffolding could overwrite human-edited specs.

## 3. Engineering Trade-off & Design Choice
We chose plain Markdown files and zero external runtime dependencies over a SQLite or JSON state store so artifacts remain human-readable, diffable in Git, and editable by any IDE or CLI agent.

## 4. Language Runtime & Stdlib Implementation
- `sanitize_epic_name()` replaces non-`[a-zA-Z0-9_-]` characters with `-`, strips leading/trailing `-`, and requires at least one ASCII alphanumeric character (`re.search(r"[a-zA-Z0-9]", clean)`).
- `SDLCManager.init_epic()` checks `f.exists()` before `f.write_text(...)` to preserve existing edits.

## 5. Use Cases & Edge Cases
- Rejects `"___"`, `"---"`, and empty strings with `ValueError`.
- `SDLCManager.list_epics()` ignores hidden directories (`.` prefix) and non-directory files.
