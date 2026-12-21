"""Render a PseudoAssist compact JSON payload into a theme-aware HTML file."""
import argparse
import html
import json
import re
import sys
import webbrowser
from pathlib import Path

from validate_tokens import autofix_payload, sanitize_title, validate_payload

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


def clean_label(text: object, *, is_node: bool = False) -> str:
    s = str(text or "").replace("\r", " ").replace("\n", " ").strip()
    s = s.replace('"', "'").replace("`", "'")
    if is_node:
        return s
    return s.replace("|", "/").replace(";", ",")


def build_mermaid(data: dict) -> str:
    diagram = data["d"]
    participants = data["p"]
    steps = expand_edges(data["e"], data.get("g", {}))

    if diagram == "seq":
        lines = ["sequenceDiagram"]
        for pid, name in participants.items():
            lines.append(f"    participant {safe_id(pid)} as {clean_label(name)}")
        lines.append("")
        for from_id, to_id, arrow, label in steps:
            op = SEQ_ARROWS.get(arrow, "->>")
            lines.append(f"    {safe_id(str(from_id))}{op}{safe_id(str(to_id))}: {clean_label(label)}")
        return "\n".join(lines)

    if diagram == "flow":
        lines = ["flowchart TD"]
        for pid, name in participants.items():
            lines.append(f'    {safe_id(pid)}["{clean_label(name, is_node=True)}"]')
        lines.append("")
        for from_id, to_id, arrow, label in steps:
            op = FLOW_ARROWS.get(arrow, "-->")
            lbl = clean_label(label)
            if lbl:
                lines.append(f'    {safe_id(str(from_id))} {op}|"{lbl}"| {safe_id(str(to_id))}')
            else:
                lines.append(f"    {safe_id(str(from_id))} {op} {safe_id(str(to_id))}")
        return "\n".join(lines)

    if diagram == "gantt":
        lines = ["gantt", f"    title {clean_label(data['t'])}", "    dateFormat YYYY-MM-DD"]
        current_section = None
        for section_id, task_id, label, start, duration in steps:
            section_name = clean_label(participants[str(section_id)])
            if section_name != current_section:
                lines.append(f"    section {section_name}")
                current_section = section_name
            lines.append(f"    {clean_label(label)} :{task_id}, {start}, {duration}")
        return "\n".join(lines)

    raise ValueError(f"Unsupported diagram type: {diagram}")


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return slug or "diagram"


def _edge_key(step: list) -> tuple:
    if len(step) >= 4:
        return (str(step[0]), str(step[1]), str(step[2]), str(step[3]).strip().lower())
    return tuple(str(x) for x in step)


def build_mermaid_diff(data: dict, before_edges: list, after_edges: list) -> str:
    diagram = data["d"]
    participants = data["p"]
    groups = data.get("g", {})
    b_steps = expand_edges(before_edges, groups)
    a_steps = expand_edges(after_edges, groups)

    b_keys = {_edge_key(s): s for s in b_steps if isinstance(s, list)}
    a_keys = {_edge_key(s): s for s in a_steps if isinstance(s, list)}

    if diagram == "seq":
        lines = ["sequenceDiagram"]
        for pid, name in participants.items():
            lines.append(f"    participant {safe_id(pid)} as {clean_label(name)}")
        lines.append("")
        for k, s in b_keys.items():
            if len(s) < 4:
                continue
            lbl = clean_label(s[3])
            if k not in a_keys:
                lines.append(f"    {safe_id(str(s[0]))}--x{safe_id(str(s[1]))}: [-] {lbl}")
            else:
                op = SEQ_ARROWS.get(s[2], "->>")
                lines.append(f"    {safe_id(str(s[0]))}{op}{safe_id(str(s[1]))}: {lbl}")
        for k, s in a_keys.items():
            if k in b_keys or len(s) < 4:
                continue
            lbl = clean_label(s[3])
            lines.append(f"    {safe_id(str(s[0]))}->>{safe_id(str(s[1]))}: [+] {lbl}")
        return "\n".join(lines)

    if diagram == "flow":
        lines = ["flowchart TD"]
        for pid, name in participants.items():
            lines.append(f'    {safe_id(pid)}["{clean_label(name, is_node=True)}"]')
        lines.append("")
        link_styles = []
        idx = 0
        for k, s in b_keys.items():
            if len(s) < 4:
                continue
            lbl = clean_label(s[3])
            if k not in a_keys:
                lines.append(f'    {safe_id(str(s[0]))} -.->|"[-] {lbl}"| {safe_id(str(s[1]))}')
                link_styles.append(f"    linkStyle {idx} stroke:#737373,stroke-width:2px,stroke-dasharray:5 5")
            else:
                op = FLOW_ARROWS.get(s[2], "-->")
                if lbl:
                    lines.append(f'    {safe_id(str(s[0]))} {op}|"{lbl}"| {safe_id(str(s[1]))}')
                else:
                    lines.append(f"    {safe_id(str(s[0]))} {op} {safe_id(str(s[1]))}")
            idx += 1
        for k, s in a_keys.items():
            if k in b_keys or len(s) < 4:
                continue
            lbl = clean_label(s[3])
            lines.append(f'    {safe_id(str(s[0]))} ==>|"[+] {lbl}"| {safe_id(str(s[1]))}')
            link_styles.append(f"    linkStyle {idx} stroke:#f0f0f0,stroke-width:3px")
            idx += 1
        lines.extend(link_styles)
        return "\n".join(lines)

    return build_mermaid(data)


def render_html(data: dict, mermaid_code: str, offline: bool = False) -> str:
    templates = ROOT / "templates"
    base = (templates / "base.html").read_text(encoding="utf-8")
    css = (templates / "theme.css").read_text(encoding="utf-8")
    js = (templates / "viewer.js").read_text(encoding="utf-8")

    if offline:
        local_mermaid = templates / "mermaid.esm.min.mjs"
        if local_mermaid.is_file():
            inline_src = local_mermaid.read_text(encoding="utf-8")
            js = js.replace(
                'import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";',
                inline_src,
            )
        else:
            print(
                f"WARN: --offline requested but {local_mermaid} not found; falling back to CDN.",
                file=sys.stderr,
            )

    before_edges = data.get("before")
    has_diff = isinstance(before_edges, list) and len(before_edges) > 0
    meta_views = {"after": mermaid_code}
    initial_mermaid = mermaid_code
    if has_diff:
        before_data = dict(data)
        before_data["e"] = before_edges
        meta_views["before"] = build_mermaid(before_data)
        diff_mermaid = build_mermaid_diff(data, before_edges, data["e"])
        meta_views["diff"] = diff_mermaid
        initial_mermaid = diff_mermaid

    meta_json = json.dumps(
        {"title": sanitize_title(data["t"]), "hasDiff": has_diff, "views": meta_views},
        ensure_ascii=False,
    ).replace("</", "<\\/")

    pc_lines = data.get("pc") or []
    notes = data.get("n") or []
    glossary = data.get("gl") or []

    notes_items = (
        "\n            ".join(f"<li>{html.escape(str(item))}</li>" for item in notes)
        if notes
        else "<li>No additional notes.</li>"
    )

    glossary_pairs: list[tuple[str, str]] = []
    if isinstance(glossary, dict):
        glossary_pairs = [(str(k), str(v)) for k, v in glossary.items()]
    elif isinstance(glossary, list):
        for entry in glossary:
            if isinstance(entry, dict):
                term = entry.get("term") or entry.get("t") or ""
                meaning = entry.get("meaning") or entry.get("d") or entry.get("def") or ""
                if term:
                    glossary_pairs.append((str(term), str(meaning)))
            elif isinstance(entry, (list, tuple)) and len(entry) >= 2:
                glossary_pairs.append((str(entry[0]), str(entry[1])))
    glossary_items = (
        "\n            ".join(
            f"<dt>{html.escape(term)}</dt><dd>{html.escape(meaning)}</dd>"
            for term, meaning in glossary_pairs
        )
        if glossary_pairs
        else "<dt>—</dt><dd>No glossary terms provided.</dd>"
    )

    return (
        base.replace("{{TITLE}}", html.escape(sanitize_title(data["t"])))
        .replace("{{THEME_CSS}}", css)
        .replace("{{VIEWER_JS}}", js)
        .replace("{{MERMAID_CODE}}", html.escape(initial_mermaid))
        .replace("{{DIFF_HIDDEN}}", "" if has_diff else "hidden")
        .replace("{{PA_META_JSON}}", meta_json)
        .replace("{{PSEUDOCODE}}", html.escape("\n".join(pc_lines) if pc_lines else "No pseudocode provided."))
        .replace("{{NOTES_ITEMS}}", notes_items)
        .replace("{{GLOSSARY_ITEMS}}", glossary_items)
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Render PseudoAssist compact JSON to HTML.")
    parser.add_argument("payload", help="Path to compact JSON payload file.")
    parser.add_argument("--out", help="Output HTML file path.")
    parser.add_argument("--browser", default="", help="Preferred browser name.")
    parser.add_argument("--no-open", action="store_true", help="Do not open browser automatically.")
    parser.add_argument("--offline", action="store_true", help="Embed local mermaid.esm.min.mjs if present.")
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

    data = autofix_payload(data)
    errors = validate_payload(data)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    mermaid_code = build_mermaid(data)
    html_out = render_html(data, mermaid_code, offline=args.offline)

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
        webbrowser.open(out_path.resolve().as_uri())

    print(str(out_path.resolve()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
