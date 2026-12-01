#!/usr/bin/env python3
"""
Führt eval_suite/run_eval.py sequentiell über alle in oMLX verfügbaren Modelle aus
und erstellt anschließend eval_results/PRAXIS_EVAL_VERGLEICH.md.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR.parent / "eval_results"
DEFAULT_BASE_URL = os.getenv("OMLX_BASE", "http://localhost:8000")
DEFAULT_API_KEY = os.getenv("OMLX_KEY", "5201")


def _safe_filename(model_id: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", model_id).strip("_")


def fetch_models(base_url: str, api_key: str) -> list[str]:
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/v1/models",
        headers={"Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return [m["id"] for m in data.get("data", []) if m.get("id")]


def unload_model(base_url: str, api_key: str, model_id: str) -> None:
    encoded = urllib.parse.quote(model_id, safe="")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/v1/models/{encoded}/unload",
        data=b"",
        method="POST",
        headers={"Authorization": f"Bearer {api_key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            print(f"[unload] {model_id}: HTTP {resp.status} {body}")
    except Exception as exc:
        print(f"[unload] {model_id}: Fehler ({exc})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run praxis eval suite over all oMLX models")
    parser.add_argument("--dry-run", action="store_true", help="Nur gefundene Modelle anzeigen")
    parser.add_argument("--skip-existing", action="store_true", help="Bereits in eval_results/ vorhandene Modelle überspringen")
    parser.add_argument("--exclude", default="", help="Kommagetrennte Liste auszuschließender Modell-IDs")
    parser.add_argument("--cases", default="", help="Optionale Case-Auswahl (z. B. TC-01,TC-08)")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--api-key", default=DEFAULT_API_KEY)
    args = parser.parse_args()

    exclude_set = {x.strip() for x in args.exclude.split(",") if x.strip()}
    all_models = fetch_models(args.base_url, args.api_key)
    models = []
    for m in all_models:
        if m in exclude_set:
            continue
        if args.skip_existing and (RESULTS_DIR / f"{_safe_filename(m)}.json").exists():
            continue
        models.append(m)

    print(f"Gefundene oMLX-Modelle ({len(all_models)}), zur Ausführung ausgewählt ({len(models)}):")
    for idx, m in enumerate(models, 1):
        print(f"  {idx:2d}. {m}")

    if args.dry_run:
        return

    for m in models:
        cmd = [
            sys.executable,
            str(BASE_DIR / "run_eval.py"),
            "--model",
            m,
            "--base-url",
            args.base_url,
            "--api-key",
            args.api_key,
        ]
        if args.cases:
            cmd.extend(["--cases", args.cases])
        try:
            subprocess.run(cmd, check=False)
        finally:
            unload_model(args.base_url, args.api_key, m)

    subprocess.run([sys.executable, str(BASE_DIR / "report.py")], check=False)


if __name__ == "__main__":
    main()
