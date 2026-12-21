# Diagram Module: Gantt (`"d": "gantt"`, Optional)

Maps compact JSON tokens to Mermaid `gantt`.

## Tuple Format in `"e"`
- Task: `[sectionId, taskId, label, start, duration]`
  - `sectionId`: integer ID defined in `"p"` (section name).
  - `taskId`: short unique ID string (e.g., `"t1"`).
  - `label`: short task name.
  - `start`: date (`"YYYY-MM-DD"`) or dependency (`"after t1"`).
  - `duration`: Mermaid duration (e.g., `"2d"`, `"4h"`).
- Macro call: `["@", "g1"]`.
