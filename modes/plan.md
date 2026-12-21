# Mode: Plan

Use **Plan** mode when the user describes a requirement from scratch without an existing codebase or attachment to reverse-engineer.

## Rules
1. Set `"m": "plan"` in the token envelope.
2. Identify the minimal set of actors/components needed to satisfy the requirement.
3. Derive the primary happy-path flow first, then add crucial branches/error paths using concise ID-compacted groups (`g`) or edges (`e`).
4. Keep pseudocode strictly aligned with the exact IDs and steps in the diagram.
5. Do not invent unrequested infrastructure or boilerplate steps.
6. If a crucial business rule, auth boundary, or failure policy is unspecified, load `ambiguity/followup-rules.md`.
