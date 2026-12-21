# ID-Based JSON Token Compaction

Use short IDs so complex flows stay well within output token budgets.

## Rules
1. Define every repeated participant, node, or section **once** in `"p"` using compact numeric string keys: `"1"`, `"2"`, `"3"`, ….
2. Reference participants inside `"e"` by integer ID (`1`, `2`, `3`), never by repeating full names.
3. For repetitive multi-step sequences, define a macro in `"g"` (dictionary keyed by `"g1"`, `"g2"`, …) and invoke it inside `"e"` as `["@", "g1"]`.
4. Avoid verbose object keys inside `"e"` — always use positional arrays as specified by the active `diagrams/*.md` file.
5. Keep labels terse. Omit decorative wording.
