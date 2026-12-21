"""Open a generated HTML file in the user's preferred browser."""
import json
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_default_browser() -> str:
    cfg = ROOT / "config" / "defaults.json"
    if cfg.is_file():
        try:
            return str(json.loads(cfg.read_text(encoding="utf-8")).get("default_browser", "")).strip()
        except Exception:
            return ""
    return ""


def open_html(html_path: Path, browser_name: str = "") -> None:
    uri = html_path.resolve().as_uri()
    chosen = (browser_name or load_default_browser()).strip()
    if chosen:
        try:
            webbrowser.get(chosen).open(uri)
            return
        except webbrowser.Error:
            pass
    webbrowser.open(uri)


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python scripts/open_browser.py <file.html> [browser]", file=sys.stderr)
        return 2
    html_path = Path(sys.argv[1])
    if not html_path.is_file():
        print(f"HTML file not found: {html_path}", file=sys.stderr)
        return 1
    browser = sys.argv[2] if len(sys.argv) >= 3 else ""
    open_html(html_path, browser)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
