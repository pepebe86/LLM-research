#!/usr/bin/env python3
"""Create a clean, public-only staging directory for GitHub export."""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "github_repo"

INCLUDE_FILES = [
    ".gitignore",
    "README.md",
    "index.html",
    "exports/eval.db",
    "webapp/data.js",
]

INCLUDE_DIRS = [
    "benchmarks",
    "eval_suite",
    "eval_results",
    "tools",
    "webapp/site",
]


def export_repo() -> Path:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)

    for rel in INCLUDE_FILES:
        src = ROOT / rel
        if src.is_file():
            dst = OUT / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    # docs/ without docs/archive/ and LINKEDIN_SERIE.md
    docs_src = ROOT / "docs"
    if docs_src.is_dir():
        shutil.copytree(
            docs_src,
            OUT / "docs",
            ignore=shutil.ignore_patterns("archive", "LINKEDIN_SERIE.md", ".DS_Store"),
        )

    for rel in INCLUDE_DIRS:
        src = ROOT / rel
        if src.is_dir():
            shutil.copytree(
                src,
                OUT / rel,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "generate_linkedin_*.py"),
            )

    return OUT


if __name__ == "__main__":
    out_dir = export_repo()
    print(f"Exported clean GitHub staging directory to {out_dir}")
