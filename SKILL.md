---
name: pseudoassist
description: Generate compact architectural diagrams (Mermaid sequenceDiagram by default for code/systems, flowchart concept explainer for non-code documents) and fenced pseudocode from greenfield requirements (Plan mode), existing context/attachments (Explain mode), or targeted patches (Modify mode), rendered to a greyscale, zoomable HTML file via Python scripts.
---

# PseudoAssist

## Core Rules
1. **No raw markup or payload in final response:** Never write HTML, CSS, or JS, and **never** output the JSON token payload in the final response. The final response may contain **only** a concise summary of the plan/explanation/modification, any **CRITICAL** contradictions or notices, and the generated `.html` path.
2. **Default diagram type:** `sequenceDiagram` (`"d": "seq"`) for code/system flows; **concept explainer** (`"d": "flow"`) for non-code documents (see `modes/explain.md`). Keep pseudocode strictly in the **PseudoExplanation** tab (`"pc"`).
3. **Header title validation:** The payload's `"t"` field populates the HTML `<title>` and `<h1>` header — it must be a clean, non-empty, human-readable title (no mode/type boilerplate or placeholder text).
4. **Python runtime & fallback:** Scripts require Python 3 (stdlib only). Before failing, check `python3`, `python`, `py -3`, or an existing runtime via `uv` (`uv run python`), `conda`, `poetry`, `pipenv`, or `pdm`—not just the Microsoft Store `python` alias. If no usable interpreter is found, **never install Python**; tell the user Python 3 is required to render and open the HTML diagram, and still return the summary and any critical notices (per Rule 1).

## Conditional Context-Injection Map
Load **only** the files needed for the current request:

| Condition | Load |
|---|---|
| Always | `schema/token-envelope.md`, `schema/id-compaction.md`, `schema/pseudocode-fences.md` |
| Mode: **Plan** (new requirement from scratch) | `modes/plan.md` |
| Mode: **Explain** (codebase, file, or attachment provided) | `modes/explain.md` |
| Mode: **Modify** (feedback patch / targeted update to existing diagram) | `modes/modify.md` |
| Diagram: `seq` (default) | `diagrams/sequence.md` |
| Diagram: `gantt` (timeline/schedule) | `diagrams/gantt.md` |
| Diagram: `flow` (architecture/branching) | `diagrams/flowchart.md` |
| Ambiguous crucial logic | `ambiguity/followup-rules.md` |
| Reference payload needed | `examples/plan-auth-compact.json` or `examples/review-context-compact.json` |

## Execution Pipeline
1. Choose mode (`plan`, `explain`, or `modify`) and diagram type (per Rule 2).
2. Load the matching files from the map above.
3. Resolve crucial ambiguities using `ambiguity/followup-rules.md` before finalizing (or state minimal assumptions if non-blocking).
4. Write the compact JSON token payload (following the loaded `schema/` files, including a validated `"t"` per Rule 3) to a temporary `.json` file. Do **not** print it in the chat.
5. Run (using the first available Python 3 runner per Rule 4, e.g. `python3`, `python`, `py -3`, or `uv run python`):
   ```text
   python3 scripts/render_diagram.py <payload.json> [--out <path.html>] [--browser <name>] [--no-open]
   ```
   This validates tokens via `validate_tokens.py`, renders `templates/`, and opens the browser unless `--no-open` is passed. If no Python 3 runtime is available, apply Rule 4.
6. Verify the render succeeded and the HTML header matches `"t"` (Rule 3), then respond per Rule 1.
