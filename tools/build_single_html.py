#!/usr/bin/env python3
"""Bundle webapp/site/index.html and its JS data modules into one standalone HTML file."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "webapp" / "site"
DEFAULT_OUT = ROOT / "dist" / "llm-benchmark-report.html"

SCRIPT_RE = re.compile(r'<script\s+src="([^"]+)"></script>')


def build_single_html(out_path: Path) -> Path:
    index_path = SITE_DIR / "index.html"
    html = index_path.read_text(encoding="utf-8")

    def replace_script(match: re.Match[str]) -> str:
        raw_src = match.group(1)
        clean_src = raw_src.split("?", 1)[0]
        target = (SITE_DIR / clean_src).resolve()
        if not target.is_file():
            raise FileNotFoundError(f"Referenced script not found: {target}")
        js_code = target.read_text(encoding="utf-8")
        # Prevent premature closing </script> inside embedded JSON/strings.
        js_code = js_code.replace("</script>", "<\\/script>")
        return f"<script>\n/* Inlined from {clean_src} */\n{js_code}\n</script>"

    bundled = SCRIPT_RE.sub(replace_script, html)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(bundled, encoding="utf-8")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build standalone single-file HTML report.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output HTML path")
    args = parser.parse_args()
    out = build_single_html(args.out)
    size_kb = out.stat().st_size / 1024
    print(f"Built {out} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
