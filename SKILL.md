---
name: PseudoAssist
description: Generate compact architectural diagrams (Mermaid sequenceDiagram by default, plus optional gantt/flowchart) and simple fenced pseudocode from either a greenfield requirement (Plan mode) or existing context/codebase/attachments (Review mode). Emits only ID-compacted JSON helper tokens for Python scripts to render into a theme-aware HTML file and open in the user's preferred browser.
---

# PseudoAssist

## Core Rules
1. **Never write HTML, CSS, or JS.** Emit only the compact JSON token payload + simple fenced pseudocode.
2. **Default diagram type:** `sequenceDiagram` (`"d": "seq"`).
3. **Concise output:** No prose filler. Emit only the required payload, fenced pseudocode, one-line status with output path, and short follow-ups **only** when crucial logic is ambiguous.
4. **Python fallback:** Scripts require Python 3. If script execution fails because Python is missing or unavailable, **never install Python**. Stop and tell the user that Python 3 must be installed to render and open the HTML diagram, while still providing the compact token payload and fenced pseudocode.

## Conditional Context-Injection Map
Load **only** the files needed for the current request:

| Condition | Load |
|---|---|
| Always | `schema/token-envelope.md`, `schema/id-compaction.md`, `schema/pseudocode-fences.md` |
| Mode: **Plan** (new requirement from scratch) | `modes/plan.md` |
| Mode: **Review** (codebase, file, or attachment provided) | `modes/review.md` |
| Diagram: `seq` (default) | `diagrams/sequence.md` |
| Diagram: `gantt` (timeline/schedule) | `diagrams/gantt.md` |
| Diagram: `flow` (architecture/branching) | `diagrams/flowchart.md` |
| Ambiguous crucial logic | `ambiguity/followup-rules.md` |
| Reference payload needed | `examples/plan-auth-compact.json` or `examples/review-context-compact.json` |

## Execution Pipeline
1. Choose mode (`plan` or `review`) and diagram type (`seq` default, `gantt`, or `flow`).
2. Read the matching injected files from the table above.
3. If crucial logic is ambiguous, ask concise follow-up questions per `ambiguity/followup-rules.md` before finalizing (or state minimal explicit assumptions if non-blocking).
4. Produce:
   - Compact JSON token payload (following `schema/token-envelope.md` and `schema/id-compaction.md`).
   - Simple fenced pseudocode (following `schema/pseudocode-fences.md`).
5. Write the JSON payload to a temporary/output JSON file and run:
   ```text
   python scripts/render_diagram.py <payload.json> [--out <path.html>] [--browser <name>] [--no-open]
   ```
   - `render_diagram.py` automatically validates tokens (via `validate_tokens.py`), builds Mermaid syntax, renders `templates/base.html` + `templates/theme.css` + `templates/viewer.js`, and calls `open_browser.py` unless `--no-open` is passed.
6. If `python` is not found or fails with a missing-runtime error, **do not install Python** — inform the user that Python 3 must be installed, and return the fenced JSON token payload + pseudocode.
7. Report completion in one line with the generated `.html` path.
