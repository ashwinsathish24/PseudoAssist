# Token Envelope Schema

Emit **only** this compact JSON structure as input to `scripts/render_diagram.py`.

## Required Keys
- `"m"`: Mode — `"plan"` or `"review"`.
- `"d"`: Diagram type — `"seq"` (default), `"gantt"`, or `"flow"`.
- `"t"`: Short title string (2–6 words).
- `"p"`: Dictionary mapping short string IDs (`"1"`, `"2"`, …) to participant/node/section names.
- `"e"`: Ordered array of compact tuples matching the selected diagram module (`diagrams/*.md`).

## Optional Keys
- `"g"`: Reusable group/macro blocks for repetitive sequences (see `schema/id-compaction.md`).
- `"pc"`: Optional inline pseudocode lines (string array). Prefer keeping pseudocode in a simple fenced block in the response as well.
- `"n"`: Optional short notes array (max 3 items) for critical assumptions or review gaps.

## Strict Constraints
- Valid JSON only (no trailing commas, no comments).
- No raw HTML, CSS, JavaScript, or Mermaid boilerplate inside the JSON.
- Keep labels short (2–6 words).
