# Diagram Module: Flowchart (`"d": "flow"`, Optional)

Maps compact JSON tokens to Mermaid `flowchart TD`.

## Tuple Format in `"e"`
- Edge: `[fromId, toId, arrow, label]`
  - `fromId`, `toId`: integer IDs defined in `"p"` (node names).
  - `arrow`:
    - `"->"` → solid arrow (`-->`)
    - `"-->"` → dashed arrow (`-.->`)
  - `label`: optional edge label (use `""` to omit).
- Macro call: `["@", "g1"]`.
