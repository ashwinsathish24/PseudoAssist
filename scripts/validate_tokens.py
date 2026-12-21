"""Validate (and optionally auto-fix) PseudoAssist compact JSON token payloads."""
import json
import re
import sys
from pathlib import Path

VALID_MODES = {"plan", "explain", "modify"}
VALID_DIAGRAMS = {"seq", "gantt", "flow"}
VALID_ARROWS = {"->", "-->", "-x"}
BOILERPLATE_TITLE_RE = re.compile(r"^\s*(?:plan|explain|review|modify|seq|flow|gantt)\s*[:\-–—|]\s*", re.IGNORECASE)


def sanitize_title(raw: object) -> str:
    s = str(raw or "").strip()
    s = BOILERPLATE_TITLE_RE.sub("", s).strip()
    return s


def validate_payload(data: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Payload root must be a JSON object."]

    for key in ("m", "d", "t", "p", "e"):
        if key not in data:
            errors.append(f"Missing required key: '{key}'.")

    if data.get("m") not in VALID_MODES:
        errors.append(f"Invalid mode 'm': {data.get('m')!r} (expected 'plan', 'explain', or 'modify').")

    diagram = data.get("d")
    if diagram not in VALID_DIAGRAMS:
        errors.append(f"Invalid diagram type 'd': {diagram!r} (expected 'seq', 'gantt', or 'flow').")

    title = data.get("t")
    if not isinstance(title, str) or not sanitize_title(title):
        errors.append("Key 't' must be a non-empty string title (without mode/type boilerplate).")

    participants = data.get("p")
    if not isinstance(participants, dict) or not participants:
        errors.append("Key 'p' must be a non-empty object mapping string IDs to names.")
        participants = {}

    groups = data.get("g", {})
    if not isinstance(groups, dict):
        errors.append("Optional key 'g' must be an object mapping group IDs to step lists.")
        groups = {}

    glossary = data.get("gl")
    if glossary is not None:
        if isinstance(glossary, dict):
            for k, v in glossary.items():
                if not str(k).strip() or not isinstance(v, str) or not v.strip():
                    errors.append(f"gl[{k!r}]: glossary entries must map non-empty terms to non-empty strings.")
        elif isinstance(glossary, list):
            for idx, entry in enumerate(glossary):
                if isinstance(entry, dict):
                    if not str(entry.get("term") or entry.get("t") or "").strip():
                        errors.append(f"gl[{idx}]: missing non-empty 'term'.")
                elif not (isinstance(entry, list) and len(entry) >= 2 and str(entry[0]).strip()):
                    errors.append(f"gl[{idx}]: expected [term, meaning] or {{'term', 'meaning'}}.")
        else:
            errors.append("Optional key 'gl' must be an object or array.")

    edges = data.get("e")
    if not isinstance(edges, list) or not edges:
        errors.append("Key 'e' must be a non-empty array.")
        return errors

    used_pids: set[str] = set()
    seen_edges: set[tuple] = set()

    def check_step(step, idx_label: str) -> None:
        if not isinstance(step, list) or len(step) < 2:
            errors.append(f"{idx_label}: step must be an array.")
            return
        if step[0] == "@":
            if step[1] not in groups:
                errors.append(f"{idx_label}: unknown group macro '{step[1]}'.")
            return
        if diagram in ("seq", "flow"):
            if len(step) < 4:
                errors.append(f"{idx_label}: expected [fromId, toId, arrow, label].")
                return
            for pid in (step[0], step[1]):
                spid = str(pid)
                if spid not in participants:
                    errors.append(f"{idx_label}: unknown participant ID {pid!r}.")
                else:
                    used_pids.add(spid)
            if step[2] not in VALID_ARROWS:
                errors.append(f"{idx_label}: invalid arrow {step[2]!r} (expected one of {sorted(VALID_ARROWS)}).")
            sig = (str(step[0]), str(step[1]), str(step[2]), str(step[3]).strip().lower())
            if sig in seen_edges:
                errors.append(f"{idx_label}: duplicate edge {list(sig[:3])!r}.")
            else:
                seen_edges.add(sig)
        elif diagram == "gantt":
            if len(step) < 5:
                errors.append(f"{idx_label}: expected [sectionId, taskId, label, start, duration].")
                return
            spid = str(step[0])
            if spid not in participants:
                errors.append(f"{idx_label}: unknown section ID {step[0]!r}.")
            else:
                used_pids.add(spid)

    for i, step in enumerate(edges):
        check_step(step, f"e[{i}]")
    for gid, gsteps in groups.items():
        if not isinstance(gsteps, list):
            errors.append(f"g[{gid}]: must be an array of steps.")
            continue
        for j, step in enumerate(gsteps):
            check_step(step, f"g[{gid}][{j}]")

    return errors


def autofix_payload(data: dict) -> dict:
    """Apply safe, deterministic cleanups before validation."""
    if not isinstance(data, dict):
        return data
    if isinstance(data.get("t"), str):
        data["t"] = sanitize_title(data["t"])
    if isinstance(data.get("e"), list):
        seen: set[tuple] = set()
        deduped = []
        for step in data["e"]:
            if isinstance(step, list) and len(step) >= 4 and step[0] != "@":
                sig = (str(step[0]), str(step[1]), str(step[2]), str(step[3]).strip().lower())
                if sig in seen:
                    continue
                seen.add(sig)
            deduped.append(step)
        data["e"] = deduped
    return data


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--fix"]
    do_fix = "--fix" in sys.argv[1:]
    if len(args) != 1:
        print("Usage: python scripts/validate_tokens.py [--fix] <payload.json>", file=sys.stderr)
        return 2
    path = Path(args[0])
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        return 1
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON: {exc}", file=sys.stderr)
        return 1

    if do_fix:
        data = autofix_payload(data)
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    errors = validate_payload(data)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
