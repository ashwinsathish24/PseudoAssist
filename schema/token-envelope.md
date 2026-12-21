# Token Envelope Schema

Write this compact JSON structure to a temporary file as input to `scripts/render_diagram.py` (never print it in the final response — see Rule 1 of `SKILL.md`).

## Required Keys
- `"m"`: Mode — `"plan"`, `"explain"`, or `"modify"`.
- `"d"`: Diagram type — `"seq"` (default), `"gantt"`, or `"flow"`.
- `"t"`: Short title string (2–6 words) matching Rule 3 of `SKILL.md`.
- `"p"`: Dictionary mapping short string IDs (`"1"`, `"2"`, …) to participant/node/section names.
- `"e"`: Ordered array of compact tuples matching the selected diagram module (`diagrams/*.md`).

## Optional Keys
- `"g"`: Reusable group/macro blocks for repetitive sequences (see `schema/id-compaction.md`).
- `"pc"`: Optional inline pseudocode lines (string array) rendered into the HTML output.
- `"n"`: Optional short notes array (max 3 items) for critical assumptions or review gaps.
- `"gl"`: Optional compact glossary object (`{"TERM": "concise meaning"}`) for domain/system acronyms or concepts (e.g., `HRMS`, `SSO`, `SLA`). Skip obvious words (e.g., Employee, User). Write for a first-time corporate employee: 1 short, direct line per term.

## Strict Constraints
- Valid JSON only (no trailing commas, no comments).
- No raw HTML, CSS, JavaScript, or Mermaid boilerplate inside the JSON.
- Keep labels short (2–6 words).
