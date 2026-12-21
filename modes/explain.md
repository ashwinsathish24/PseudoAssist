# Mode: Explain

Use **Explain** mode when the user provides existing context: a codebase, files, logs, screenshots, or attachments.

## Rules
1. Set `"m": "explain"` in the token envelope.
2. **Cover every single topic** in the provided source — do not skip sections, concepts, metrics, or edge cases.
3. **Code vs. general documents:**
   - **Code / system / process inputs:** Diagram the actual execution or data flow (`"d": "seq"` default).
   - **General / non-code documents** (reports, papers, `.docx`, PDFs, decks, policies): Build a **concept explainer** (`"d": "flow"`) showing how every core *concept, cause, framework, metric, and outcome* connects. **Never** diagram the author's meta-process (e.g. `Researcher → Literature Review → Findings`).
4. Keep step-by-step pseudocode strictly in `"pc"` (the **PseudoExplanation** tab), not as the diagram itself.
5. Ground every participant (`p`) and edge/step (`e`) strictly in the provided context. Do not fabricate unverified behavior.
6. Mark inferred or unclear connections with concise labels (e.g., `"? check retry"` or note under `"n"`).
7. If a missing contract or component blocks accurate mapping, load `ambiguity/followup-rules.md`.
