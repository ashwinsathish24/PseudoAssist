# Mode: Review

Use **Review** mode when the user provides existing context: a codebase, files, logs, screenshots, or attachments.

## Rules
1. Set `"m": "review"` in the token envelope.
2. Ground every participant (`p`) and edge/step (`e`) strictly in the provided context. Do not fabricate unverified behavior.
3. Mark inferred or unclear connections with concise labels (e.g., `"? check retry"` or note under `"n"`).
4. Mirror the actual execution order found in the source material in both the diagram and the fenced pseudocode.
5. If a referenced component or contract is missing from the provided context and blocks accurate flow mapping, load `ambiguity/followup-rules.md`.
