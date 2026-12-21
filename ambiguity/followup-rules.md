# Ambiguity & Follow-Up Rules

Load this file **only** when crucial logic is ambiguous or missing.

## Ask Follow-Ups ONLY If
1. Auth/trust boundary, data ownership, or security contract is unclear.
2. Error/failure handling could materially change the architecture or flow.
3. Conflicting requirements exist in the prompt or reviewed codebase.
4. Core inputs, outputs, or state transitions are missing.

## Do NOT Ask Follow-Ups For
- Minor naming, formatting, or UI styling choices.
- Details that can be safely noted in `"n"` as explicit assumptions.

## Output Format
- Max 3 numbered questions.
- One concise sentence per question.
- Never include filler preamble.
