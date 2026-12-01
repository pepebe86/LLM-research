#!/usr/bin/env python3
"""
Aggregiert alle getrennten Modell-Ergebnisse aus eval_results/*.json
in eine gemeinsame Vergleichs-Markdown-Datei (PRAXIS_EVAL_VERGLEICH.md).
"""

from __future__ import annotations

import json
from pathlib import Path

from testcases import TESTCASES

RESULTS_DIR = Path(__file__).resolve().parent.parent / "eval_results"
OUT_MD = RESULTS_DIR / "PRAXIS_EVAL_VERGLEICH.md"


def main() -> None:
    files = sorted(p for p in RESULTS_DIR.glob("*.json"))
    if not files:
        print("Keine Ergebnis-JSONs in eval_results/ gefunden.")
        return

    models = [
        m for m in (json.loads(p.read_text(encoding="utf-8")) for p in files)
        if isinstance(m.get("results"), dict)
    ]
    case_ids = list(TESTCASES.keys())

    lines = [
        "# Praxis-Eval Vergleich (`TC-01`–`TC-14`)",
        "",
        "| Testcase | " + " | ".join(m["model"] for m in models) + " |",
        "| :--- | " + " | ".join([":---:"] * len(models)) + " |",
    ]

    for cid in case_ids:
        row = [f"**{cid}** ({TESTCASES[cid].title})"]
        for m in models:
            r = (m.get("results") or {}).get(cid)
            if not r:
                row.append("—")
            else:
                icon = "✅" if r["passed"] is True else ("❌" if r["passed"] is False else "📝")
                row.append(f"{icon} `{r['score']}` ({r.get('e2e_s', '?')}s)")
        lines.append("| " + " | ".join(row) + " |")

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Report geschrieben: {OUT_MD}")


if __name__ == "__main__":
    main()
