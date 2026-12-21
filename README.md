# PseudoAssist

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-171717?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Mermaid-v11-262626?style=flat-square" alt="Mermaid" />
  <img src="https://img.shields.io/badge/Output-Single%20HTML-404040?style=flat-square" alt="Output" />
  <img src="https://img.shields.io/badge/Theme-Greyscale%20Auto-525252?style=flat-square" alt="Theme" />
</p>

Turn a rough idea, a codebase, or a dense report into a single, readable HTML diagram you can actually study, annotate, and send back for targeted edits.

## Install

`SKILL.md` sits at the repository root in the standard Agent Skills format—no extra `.agent` folders needed. `npx skills` automatically wires it into your installed agents (Claude Code, Cursor, Codex, OpenCode, Copilot, Gemini CLI, Windsurf, and more).

Install for your detected agents:

```bash
npx skills add ashwinsathish24/PseudoAssist
```

Or install for all compatible agents:

```bash
npx skills add ashwinsathish24/PseudoAssist -a '*'
```

## What it does

Most AI diagram outputs dump a wall of raw Mermaid text or an oversized block of JSON into your chat window. You copy it, paste it into another site, squint at a tiny chart, and repeat the whole cycle the moment you spot a mistake.

PseudoAssist keeps the chat clean. The assistant builds a compact internal JSON file, validates it, and hands it to a Python script that outputs one self-contained greyscale HTML page. Your chat reply only shows a short summary, any critical gaps or contradictions, and the path to the finished file.

Open the HTML page and you get:
- A full-viewport diagram fitted dead-center on screen.
- Zoom in when you need detail (`Ctrl`/`Cmd` + scroll or double-click), and drag to pan.
- Three collapsible bottom tabs: **PseudoExplanation** (step-by-step logic), **Notes** (assumptions and gaps), and **Glossary** (short, plain-English definitions of domain terms and acronyms for a first-time reader).
- One-click **SVG**, **PNG**, and **Copy Mermaid** buttons in the top bar.

## How it works

1. **Pick a mode.** Start from scratch (**Plan**), break down an existing codebase or document (**Explain**), or patch a diagram you already have (**Modify**).
2. **Build a compact token file.** The model writes a small JSON payload instead of raw HTML, CSS, or JavaScript.
3. **Validate and render.** `scripts/validate_tokens.py` catches missing keys, bad arrows, duplicate edges, and boilerplate titles before `scripts/render_diagram.py` builds the HTML file.
4. **Review and loop.** Click any node or label on the diagram to pin a short note. When you are done, click **Copy Feedback** to copy a ready-to-paste `MODIFY - ...` prompt back into your assistant.

![Prompt](https://img.shields.io/badge/Prompt-Explain%20how%20youtube%20actually%20works-171717?style=flat-square)
![Time](https://img.shields.io/badge/Time-~5s-262626?style=flat-square)
![Compatibility](https://img.shields.io/badge/Compatibility-Frontier%20%26%20Local%20models-404040?style=flat-square)

![PseudoAssist example output](assets/example.png)

## What sets it apart

- **Concept explainers for non-code documents.** Feed it a research paper, policy PDF, or `.docx` report and it maps the actual ideas, causes, metrics, and outcomes instead of a useless "Researcher → Literature Review → Findings" process chart.
- **Modify mode stops chat-only replies.** Pasting `Copy Feedback` back into the assistant triggers surgical edits and a fresh render. Untouched parts stay intact, and the HTML exposes a **Before / After / Diff** toggle.
- **Token-efficient by design.** Compact IDs, reusable edge groups, and strict conditional file loading keep prompt overhead low.
- **Readable out of the box.** Pure greyscale surfaces, borderless elevated panels, automatic light/dark mode, and minimal scrollbars keep the focus on the diagram.
- **Works offline when you need it.** Pass `--offline` with a local `templates/mermaid.esm.min.mjs` to bundle everything into one file with no CDN dependency.

## Modes

| Mode | When to use it | Default diagram |
|---|---|---|
| **Plan** (`"m": "plan"`) | New requirement or system designed from scratch | Sequence diagram (`seq`) |
| **Explain** (`"m": "explain"`) | Existing codebase, logs, PDFs, `.docx` reports, or attachments | Flow concept map (`flow`) for docs; sequence diagram (`seq`) for code |
| **Modify** (`"m": "modify"`) | Targeted updates from pinned review notes or `Copy Feedback` | Preserves current diagram with optional **Before / After / Diff** |

## Run manually

Validate a payload (add `--fix` to clean boilerplate titles and duplicate edges):

```bash
python3 scripts/validate_tokens.py examples/review-context-compact.json
```

Render to HTML (uses `config/defaults.json` for `output_dir` and `auto_open`):

```bash
python3 scripts/render_diagram.py examples/review-context-compact.json
```

Render to a specific path without opening a browser:

```bash
python3 scripts/render_diagram.py examples/plan-auth-compact.json --out auth.html --no-open
```

Render offline (when `templates/mermaid.esm.min.mjs` is present):

```bash
python3 scripts/render_diagram.py examples/plan-auth-compact.json --offline
```

> On Windows or managed environments, `python`, `py -3`, or `uv run python` work identically.

## Project layout

```text
PseudoAssist/
├── SKILL.md                  # Entry point and core rules
├── config/
│   └── defaults.json         # Default output_dir, browser, and auto_open settings
├── modes/
│   ├── plan.md               # Greenfield design rules
│   ├── explain.md            # Code flow and non-code concept explainer rules
│   └── modify.md             # Surgical edit and diff rules
├── schema/
│   ├── token-envelope.md     # Compact JSON schema (including glossary)
│   ├── id-compaction.md      # ID and macro-group compression rules
│   └── pseudocode-fences.md  # PseudoExplanation formatting rules
├── diagrams/
│   ├── sequence.md           # Sequence diagram tuples
│   ├── flowchart.md          # Flowchart tuples
│   └── gantt.md              # Gantt schedule tuples
├── scripts/
│   ├── validate_tokens.py    # Schema checker and --fix cleaner
│   └── render_diagram.py     # Mermaid builder and HTML bundler
├── templates/
│   ├── base.html             # Full-viewport layout and bottom tab dock
│   ├── theme.css             # Greyscale light/dark theme and scrollbars
│   └── viewer.js             # Fit/zoom, export, diff toggle, and annotations
├── examples/                 # Sample compact JSON payloads
└── ambiguity/
    └── followup-rules.md     # Concise follow-up rules for unclear inputs
```

## Requirements

- Python 3 (standard library only; no `pip install` needed).
- A modern browser. Internet access is only needed for the Mermaid v11 CDN unless you use `--offline` with a local `templates/mermaid.esm.min.mjs`.
