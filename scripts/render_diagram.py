"""Render a PseudoAssist compact JSON payload into a theme-aware HTML file."""
import argparse
import html
import json
import re
import sys
from pathlib import Path

from open_browser import open_html
from validate_tokens import validate_payload

ROOT = Path(__file__).resolve().parent.parent

SEQ_ARROWS = {"->": "->>", "-->": "-->>", "-x": "-x"}
FLOW_ARROWS = {"->": "-->", "-->": "-.->"}


def expand_edges(edges: list, groups: dict) -> list:
    out: list = []
    for step in edges:
        if isinstance(step, list) and len(step) == 2 and step[0] == "@":
            out.extend(expand_edges(groups.get(step[1], []), groups))
        else:
            out.append(step)
    return out


def safe_id(raw_id: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]", "_", f"N_{raw_id}")


def build_mermaid(data: dict) -> str:
    diagram = data["d"]
    participants = data["p"]
    steps = expand_edges(data["e"], data.get("g", {}))

    if diagram == "seq":
        lines = ["sequenceDiagram"]
        for pid, name in participants.items():
            lines.append(f"    participant {safe_id(pid)} as {name}")
        lines.append("")
        for from_id, to_id, arrow, label in steps:
            op = SEQ_ARROWS.get(arrow, "->>")
            lines.append(f"    {safe_id(str(from_id))}{op}{safe_id(str(to_id))}: {label}")
        return "\n".join(lines)

    if diagram == "flow":
        lines = ["flowchart TD"]
        for pid, name in participants.items():
            lines.append(f'    {safe_id(pid)}["{name}"]')
        lines.append("")
        for from_id, to_id, arrow, label in steps:
            op = FLOW_ARROWS.get(arrow, "-->")
            if label:
                lines.append(f"    {safe_id(str(from_id))} {op}|{label}| {safe_id(str(to_id))}")
            else:
                lines.append(f"    {safe_id(str(from_id))} {op} {safe_id(str(to_id))}")
        return "\n".join(lines)

    if diagram == "gantt":
        lines = ["gantt", f"    title {data['t']}", "    dateFormat YYYY-MM-DD"]
        current_section = None
        for section_id, task_id, label, start, duration in steps:
            section_name = participants[str(section_id)]
            if section_name != current_section:
                lines.append(f"    section {section_name}")
                current_section = section_name
            lines.append(f"    {label} :{task_id}, {start}, {duration}")
        return "\n".join(lines)

    raise ValueError(f"Unsupported diagram type: {diagram}")


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return slug or "diagram"


def render_html(data: dict, mermaid_code: str) -> str:
    templates = ROOT / "templates"
    base = (templates / "base.html").read_text(encoding="utf-8")
    css = (templates / "theme.css").read_text(encoding="utf-8")
    js = (templates / "viewer.js").read_text(encoding="utf-8")

    pc_lines = data.get("pc") or []
    notes = data.get("n") or []

    notes_items = "\n        ".join(f"<li>{html.escape(str(item))}</li>" for item in notes)

    return (
        base.replace("{{TITLE}}", html.escape(data["t"]))
        .replace("{{MODE}}", html.escape(data["m"]))
        .replace("{{DIAGRAM_TYPE}}", html.escape(data["d"]))
        .replace("{{THEME_CSS}}", css)
        .replace("{{VIEWER_JS}}", js)
        .replace("{{MERMAID_CODE}}", html.escape(mermaid_code))
        .replace("{{PSEUDO_HIDDEN}}", "" if pc_lines else "hidden")
        .replace("{{PSEUDOCODE}}", html.escape("\n".join(pc_lines)))
        .replace("{{NOTES_HIDDEN}}", "" if notes else "hidden")
        .replace("{{NOTES_ITEMS}}", notes_items)
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Render PseudoAssist compact JSON to HTML.")
    parser.add_argument("payload", help="Path to compact JSON payload file.")
    parser.add_argument("--out", help="Output HTML file path.")
    parser.add_argument("--browser", default="", help="Preferred browser name.")
    parser.add_argument("--no-open", action="store_true", help="Do not open browser automatically.")
    args = parser.parse_args()

    payload_path = Path(args.payload)
    if not payload_path.is_file():
        print(f"Payload file not found: {payload_path}", file=sys.stderr)
        return 1

    try:
        data = json.loads(payload_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON: {exc}", file=sys.stderr)
        return 1

    errors = validate_payload(data)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    mermaid_code = build_mermaid(data)
    html_out = render_html(data, mermaid_code)

    cfg = {}
    cfg_path = ROOT / "config" / "defaults.json"
    if cfg_path.is_file():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        except Exception:
            cfg = {}

    if args.out:
        out_path = Path(args.out)
    else:
        out_dir = Path(cfg["output_dir"]) if cfg.get("output_dir") else payload_path.parent
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{slugify(data['t'])}.html"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")

    auto_open = cfg.get("auto_open", True)
    if auto_open and not args.no_open:
        open_html(out_path, args.browser)

    print(str(out_path.resolve()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
