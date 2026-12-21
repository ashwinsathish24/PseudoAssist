# Diagram Module: Sequence (`"d": "seq"`, Default)

Maps compact JSON tokens to Mermaid `sequenceDiagram`.

## Tuple Format in `"e"`
- Message: `[fromId, toId, arrow, label]`
  - `fromId`, `toId`: integer IDs defined in `"p"`.
  - `arrow`:
    - `"->"` → solid request (`->>`)
    - `"-->"` → dashed response (`-->>`)
    - `"-x"` → failed/rejected call (`-x`)
  - `label`: short action text.
- Macro call: `["@", "g1"]` (expands `"g"["g1"]` in order).

## Example
```json
{
  "m": "plan",
  "d": "seq",
  "t": "Auth Sequence",
  "p": { "1": "User", "2": "ClientApp", "3": "AuthServer" },
  "e": [
    [1, 2, "->", "Submit Credentials"],
    [2, 3, "->", "Validate Credentials"],
    [3, 2, "-->", "Token Issued"]
  ]
}
```
