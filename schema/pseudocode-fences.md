# Pseudocode Fences

Always present the flow pseudocode in a **simple fenced block** (` ```text ` or ` ```pseudo `).

## Rules
1. Match the exact step order and actor/node names from the diagram payload.
2. Use plain indentation (2 spaces) for `IF / ELSE`, `LOOP`, `TRY / CATCH`, and `CALL`.
3. Keep each line concise (one action per line).
4. Regardless of system complexity, preserve a clear top-down summary flow before expanding nested branches.
5. Do not emit real language boilerplate, imports, types, or HTML/CSS/JS.
