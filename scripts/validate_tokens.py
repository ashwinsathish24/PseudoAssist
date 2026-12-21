"""Validate PseudoAssist compact JSON token payloads."""
import json
import sys
from pathlib import Path

VALID_MODES = {"plan", "review"}
VALID_DIAGRAMS = {"seq", "gantt", "flow"}


def validate_payload(data: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Payload root must be a JSON object."]

    for key in ("m", "d", "t", "p", "e"):
        if key not in data:
            errors.append(f"Missing required key: '{key}'.")

    if data.get("m") not in VALID_MODES:
        errors.append(f"Invalid mode 'm': {data.get('m')!r} (expected 'plan' or 'review').")

    diagram = data.get("d")
    if diagram not in VALID_DIAGRAMS:
        errors.append(f"Invalid diagram type 'd': {diagram!r} (expected 'seq', 'gantt', or 'flow').")

    if not isinstance(data.get("t"), str) or not data.get("t", "").strip():
        errors.append("Key 't' must be a non-empty string title.")

    participants = data.get("p")
    if not isinstance(participants, dict) or not participants:
        errors.append("Key 'p' must be a non-empty object mapping string IDs to names.")
        participants = {}

    groups = data.get("g", {})
    if not isinstance(groups, dict):
        errors.append("Optional key 'g' must be an object mapping group IDs to step lists.")
        groups = {}

    edges = data.get("e")
    if not isinstance(edges, list) or not edges:
        errors.append("Key 'e' must be a non-empty array.")
        return errors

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
                if str(pid) not in participants:
                    errors.append(f"{idx_label}: unknown participant ID {pid!r}.")
        elif diagram == "gantt":
            if len(step) < 5:
                errors.append(f"{idx_label}: expected [sectionId, taskId, label, start, duration].")
                return
            if str(step[0]) not in participants:
                errors.append(f"{idx_label}: unknown section ID {step[0]!r}.")

    for i, step in enumerate(edges):
        check_step(step, f"e[{i}]")
    for gid, gsteps in groups.items():
        if not isinstance(gsteps, list):
            errors.append(f"g[{gid}]: must be an array of steps.")
            continue
        for j, step in enumerate(gsteps):
            check_step(step, f"g[{gid}][{j}]")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/validate_tokens.py <payload.json>", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        return 1
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON: {exc}", file=sys.stderr)
        return 1

    errors = validate_payload(data)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
