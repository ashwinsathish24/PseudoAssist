# Mode: Modify

Use **Modify** mode when applying user review notes, **Copy Feedback** patches, or targeted updates to an existing diagram/payload.

## Rules
1. Set `"m": "modify"` in the token envelope.
2. **Always apply the change and re-render.** Never reply with prose explaining what *would* change — update the payload, run `scripts/render_diagram.py`, and return per Rule 1 of `SKILL.md`.
3. **Surgical edits only:** Preserve all untouched participants (`p`), edges (`e`), groups (`g`), pseudocode (`pc`), notes (`n`), and glossary terms (`gl`) verbatim. Modify only the items referenced by the feedback.
4. Keep the prior `"e"` array in `"before"` so the rendered HTML automatically exposes the **Before / After / Diff** toggle.
5. Verify the feedback item is reflected in the updated diagram before reporting completion.
