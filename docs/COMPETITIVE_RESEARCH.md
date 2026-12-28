# agent-sdlc — Competitive Research (2024–2026)

## Executive Summary

The AI coding ecosystem has moved away from unconstrained "vibe coding" toward **Spec-Driven Development (SDD)**, where specifications, plans, test locks, and verification receipts act as durable gates before source code is modified. Existing solutions split into heavy SaaS issue trackers (`Linear`, `Jira`), full-stack agent orchestrators (`LangGraph`, `CrewAI`), and opinionated multi-file workflow kits (`sdlc-kit`, `harness-loop`). `agent-sdlc` fills the **minimalist, zero-dependency artifact-gate niche**: six plain, git-diffable Markdown files per epic with `CWE-22` path confinement and idempotent initialization on stock Python `>=3.10`.

## Key Research & Ecosystem Findings (Cited)

1. **Shift to Spec-Driven Agentic Development (SDAD):** Industry toolkits increasingly treat Markdown specifications—rather than ephemeral chat prompts—as the single source of truth, forcing intent capture and planning before code generation.
2. **Evidence-Driven Verification Gates:** Modern agentic harnesses require explicit test locks and verification receipts before declaring a task complete, preventing premature closure and unreviewed diffs.
3. **Anti-Reward-Hacking Test Locks:** Recording failing witness tests in a dedicated artifact (`test_lock.md`) before implementation discourages autonomous agents from weakening or deleting tests to make CI turn green.
4. **Git-Native vs Database-Backed Artifacts:** Storing planning artifacts directly in the repository alongside code ensures specs, tasks, and receipts branch, diff, and revert atomically with pull requests.
5. **Path-Traversal Hardening (`CWE-22`):** Tools that accept agent-generated epic or branch names must sanitize path separators and enforce `is_relative_to()` root confinement to prevent accidental or injected writes outside the workspace (<https://cwe.mitre.org/data/definitions/22.html>).
6. **Zero-Dependency Portability in Ephemeral Sandboxes:** Air-gapped CI runners and minimal agent containers favor pure-stdlib CLIs (`sdlc`) that install in under a second with zero transitive dependency risk.

## Competitor & Adjacent Ecosystem Profiles

### 1. SaaS Issue Trackers (`Jira` / `Linear` / `GitHub Issues`)
- **Stack:** Cloud-hosted web platforms with REST/GraphQL APIs and database-backed tickets.
- **Strengths:** Rich cross-team dashboards, sprint velocity charts, Slack/PR integrations, and enterprise RBAC.
- **Weaknesses:** Live outside the git working tree; require network tokens and API calls; specs do not diff or revert atomically with code branches.

### 2. `langchain-ai/langgraph` (~46k+ stars)
- **Stack:** Python / TypeScript stateful graph runtime.
- **Strengths:** Durable checkpointing (PostgreSQL/MongoDB), human-in-the-loop interrupts, sub-graphs, and streaming execution.
- **Weaknesses:** Heavy runtime orchestration framework designed to execute LLM loops rather than enforce lightweight static Markdown planning artifacts on disk.

### 3. `crewAIInc/crewAI` (~62k+ stars)
- **Stack:** Python high-level role-playing Crews and event-driven Flows.
- **Strengths:** Intuitive persona/goal/task definitions for multi-agent execution.
- **Weaknesses:** Runtime execution engine with heavy transitive dependencies; does not ship a `CWE-22`-confined 6-phase Markdown artifact gate.

### 4. Heavyweight Spec-Driven Kits & Custom ADR Repos (`adr-tools`)
- **Stack:** Shell/Node/Python scaffolding bundles combining EARS templates, JSON task lists, and architectural decision records.
- **Strengths:** Thorough governance templates for large organizations and formal compliance audits.
- **Weaknesses:** Often impose rigid directory trees, extra runtime dependencies, or large prompt-context overhead compared to 6 concise, idempotent Markdown files.

## Competitive Comparison Matrix (8 Dimensions)

| Dimension | `agent-sdlc` | SaaS Trackers (Jira/Linear) | `LangGraph` | `CrewAI` | `adr-tools` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Runtime Dependencies** | `0` (pure stdlib) | Cloud SaaS / API | Heavy SDK | Heavy SDK | Shell/Bash |
| **2. Git-Diffable Plain Markdown** | Yes (6 `PHASES` files) | No (DB-backed) | Partial | Partial | Yes (ADRs only) |
| **3. `CWE-22` Path Confinement** | Native (`sanitize_epic_name`) | N/A (cloud) | Custom | Custom | None |
| **4. Idempotent Re-Init** | Native (`exists()` guard) | N/A | N/A | N/A | Sequential only |
| **5. Explicit Test-Lock Phase** | Built-in (`test_lock.md`) | Manual | Custom | Custom | None |
| **6. CI Exit-Code Gate** | Native (`sdlc check` -> 0/1) | Webhook/API | Custom | Custom | None |
| **7. Runtime LLM Execution** | No (artifact gate only) | No | Yes | Yes | No |
| **8. Sprint / Org Dashboards** | No | Native | LangSmith | Enterprise UI | No |

## When Competitors Are Strictly Superior

- **Choose `Jira` / `Linear` / `GitHub Issues`** when coordinating dozens of engineers, stakeholders, and product managers who need web dashboards, roadmaps, and notifications outside git.
- **Choose `LangGraph` or `CrewAI`** when you need a runtime engine that actually executes multi-step LLM calls, checkpoints state, and manages tool retries.
- **Choose `adr-tools`** when you only want lightweight append-only Architectural Decision Records without a 6-phase epic lifecycle (`intent` through `receipt`).
- **Skip `agent-sdlc` entirely** for trivial one-line typo fixes where six artifact files add unnecessary ceremony.

## Architectural Deep-Dive: Why Six Plain Markdown Files Win

Each phase in `PHASES` isolates a distinct failure mode of autonomous coding agents:
1. **`intent.md`** stops agents from solving the wrong problem by stating value and non-goals upfront.
2. **`spec.md`** locks exact contracts and edge cases before any code structure is chosen.
3. **`plan.md`** forces explicit file targets and rollback notes before mutating the repository.
4. **`tasks.md`** turns broad plans into atomic, checkable steps that survive session compaction.
5. **`test_lock.md`** anchors witness tests before implementation to deter anti-reward-hacking edits.
6. **`receipt.md`** captures concrete verification commands and exit codes before merge.

Because every artifact is plain UTF-8 Markdown stored inside `<base_dir>/<epic>/`, human reviewers can inspect the entire reasoning trail inside a single `git diff` without external SaaS accounts.

## Threat Model & Non-Goals

- **In Scope:** `CWE-22` path traversal via crafted epic names, symlink escapes outside `base_dir`, accidental overwrites during re-initialization, and missing lifecycle phases before PR review.
- **Out of Scope:** Cryptographic signing of receipts, runtime LLM inference loops, OS container sandboxing, and multi-user web collaboration.

## Adoption & Integration Checklist

1. Install `agent-sdlc` (`pip install -e .`, zero runtime dependencies, Python `>=3.10`).
2. Initialize an epic with `sdlc init <epic>` before allowing an agent to edit source files.
3. Commit `intent.md`, `spec.md`, and `plan.md` as the baseline PR contract.
4. Populate `test_lock.md` with failing witness tests prior to implementation.
5. Record exact verification output and exit codes in `receipt.md`.
6. Enforce `sdlc check <epic>` in CI/CD so incomplete epics fail closed with exit code `1`.

## Frequently Asked Architectural Questions

- **Does `agent-sdlc` overwrite my edits if I run `sdlc init` twice?** No. `init_epic()` checks `file_path.exists()` before creating each phase file, making initialization completely idempotent.
- **How does `agent-sdlc` defend against `../../` epic names?** `sanitize_epic_name()` strips/rejects characters outside `[a-zA-Z0-9_-]`, and `SDLCManager` verifies `Path.resolve().is_relative_to(base_dir.resolve())` before any write.
- **Can I store epics somewhere other than `./artifacts`?** Yes. Pass `--dir PATH` on the CLI or `SDLCManager(base_dir=PATH)` in Python.
- **What happens if an epic is missing `receipt.md`?** `sdlc check <epic>` prints a structured JSON completion report and exits with code `1`.
- **Does it require any LLM API keys or databases?** No. It uses strictly the Python standard library and local Markdown files.

## Evidence Notes & Methodology

- Primary references cover the MITRE `CWE-22` path-traversal specification, official `LangGraph` and `CrewAI` repositories, and `adr-tools` for git-native decision records.
- No speculative benchmarks or unverified vendor pricing metrics are claimed.
- Every comparison focuses on verifiable local ergonomics, dependency footprint, and artifact durability.

## Minimal CI Integration Pattern

A lightweight pull-request gate checks that any epic directory modified under `artifacts/` contains all 6 required Markdown files before merge:
- Step 1: Install `agent-sdlc` (`pip install -e .`).
- Step 2: Run `sdlc list --json` to discover active epics.
- Step 3: Run `sdlc check <epic>` for each active epic; fail CI on exit code `1`.
- Step 4: Require reviewers to verify `test_lock.md` and `receipt.md` directly in the GitHub PR diff.

## Role in Multi-Agent Teams

`agent-sdlc` works orthogonally to execution frameworks and review bots:
- **Planning Agent:** Drafts `intent.md`, `spec.md`, and `plan.md` without touching `src/`.
- **Test Author Agent:** Populates `test_lock.md` and writes failing witness tests.
- **Builder Agent:** Checks off items in `tasks.md` while keeping witness tests intact.
- **Verifier Agent:** Records independent test/lint output inside `receipt.md` and runs `sdlc check <epic>`.

## Research Limitations & Future Work

- **Content Depth vs Presence Check:** `sdlc check` currently verifies phase-file presence inside the confined epic directory; semantic completeness (e.g., non-empty acceptance criteria) remains reviewed by humans or external linters.
- **Cryptographic Attestation:** Teams needing tamper-evident signatures on `receipt.md` can layer SHA-256 checksums or detached signatures outside `agent-sdlc`.
- **Cross-Epic Dependencies:** Large programs coordinating dozens of interrelated epics may pair `agent-sdlc` with an issue tracker for milestone visualization.
- **Non-Python Repositories:** `sdlc` installs easily anywhere Python `>=3.10` is present, though teams without Python in CI may prefer a standalone shell check.

## Verified Primary Sources (2024–2026)

1. **MITRE CWE-22** (*Improper Limitation of a Pathname to a Restricted Directory / Path Traversal*) — <https://cwe.mitre.org/data/definitions/22.html>
2. **`langchain-ai/langgraph`** (Stateful agent graph orchestrator) — <https://github.com/langchain-ai/langgraph>
3. **`crewAIInc/crewAI`** (Role-playing multi-agent Flows) — <https://github.com/crewAIInc/crewAI>
4. **`npryce/adr-tools`** (Git-native Architecture Decision Records CLI) — <https://github.com/npryce/adr-tools>
5. **Python `pathlib.Path.is_relative_to`** (Standard library path confinement) — <https://docs.python.org/3/library/pathlib.html>
6. **GitHub Actions / CI Documentation** (Exit-code PR gating) — <https://docs.github.com/en/actions>

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, and Python API
- [ARCHITECTURE.md](ARCHITECTURE.md) — System topology, 6-phase lifecycle, and AIAG-VDA FMEA
- [spec.md](spec.md) — Normative technical specification
