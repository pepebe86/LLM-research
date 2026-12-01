#!/usr/bin/env python3
"""
CLI-Auswertungstool für eval_results/ (Standard-Benchmarks, Praxis-Suite, Speed-Sweeps).
Keine externen Dependencies – nutzt ausschließlich die Python-Standardbibliothek (>= 3.10).

Beispiele:
    python3 tools/analyze.py summary
    python3 tools/analyze.py summary --bench livecodebench --format md
    python3 tools/analyze.py praxis --format table
    python3 tools/analyze.py thinking-tax
    python3 tools/analyze.py speed --type single --pp 131072
    python3 tools/analyze.py compare eval_results/glm-5__gsm8k.json
    python3 tools/analyze.py export-sqlite --out exports/eval.db
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

DEFAULT_RESULTS_DIR = Path(__file__).resolve().parent.parent / "eval_results"

KNOWN_BENCHES = (
    "mmlu_pro",
    "arc_challenge",
    "winogrande",
    "gsm8k",
    "humaneval",
    "mbpp",
    "livecodebench",
    "safetybench",
)


def percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return round(s[f] + (s[c] - s[f]) * (k - f), 3)


def classify_error(rec: dict[str, Any]) -> str:
    if rec.get("correct"):
        return "ok"
    err = str(rec.get("error") or "").lower()
    raw = str(rec.get("raw_content") or "")
    if any(k in err for k in ("timeout", "cutoff", "length")):
        return "cutoff"
    if any(k in err for k in ("parse", "format", "json")):
        return "format"
    if any(k in err for k in ("connection", "refused", "api")):
        return "api"
    if not raw.strip():
        return "empty"
    return "wrong"


def parse_bench_filename(stem: str) -> tuple[str, str, str] | None:
    """Zerlegt <model>__<bench>[__<variant>] in (model, bench, variant)."""
    if "__" not in stem:
        return None
    base, rest = stem.split("__", 1)
    parts = rest.split("__", 1)
    bench = parts[0]
    if bench not in KNOWN_BENCHES:
        return None
    variant = parts[1] if len(parts) > 1 else "think"
    return base, bench, variant


def load_bench_runs(results_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in sorted(results_dir.glob("*__*.json")):
        parsed = parse_bench_filename(path.stem)
        if not parsed:
            continue
        base_model, bench, variant = parsed
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data.get("results")
        if not isinstance(items, list) or not items:
            continue

        is_kiro = "(Kiro)" in str(data.get("model", "")) or bool(data.get("offline_no_tools"))
        effective_variant = f"{variant} (kiro)" if is_kiro and variant == "think" else variant

        e2e_vals = [float(i["e2e_s"]) for i in items if i.get("e2e_s") is not None]
        err_counts: dict[str, int] = defaultdict(int)
        for i in items:
            err_counts[classify_error(i)] += 1

        correct = sum(1 for i in items if i.get("correct"))
        total = len(items)
        accuracy = data.get("accuracy")
        if accuracy is None:
            accuracy = round(100.0 * correct / total, 1)

        rows.append({
            "file": path.name,
            "model": base_model,
            "bench": bench,
            "variant": effective_variant,
            "raw_variant": variant,
            "is_kiro": is_kiro,
            "n": total,
            "correct": correct,
            "accuracy": round(float(accuracy), 1),
            "wall_s": round(float(data["wall_s"]), 1) if data.get("wall_s") is not None else None,
            "e2e_p50": percentile(e2e_vals, 50),
            "e2e_p90": percentile(e2e_vals, 90),
            "cutoffs": err_counts["cutoff"],
            "errors": sum(v for k, v in err_counts.items() if k not in ("ok", "wrong")),
            "credits": round(float(data["total_credits"]), 2) if data.get("total_credits") is not None else None,
        })
    return rows


def load_praxis_runs(results_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in sorted(results_dir.glob("*.json")):
        if "__" in path.stem and not path.stem.endswith(("__no-think", "__effort-low", "__kiro")):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        results = data.get("results")
        if not isinstance(results, dict):
            continue

        passed = sum(1 for r in results.values() if r.get("passed") is True)
        total = len(results)
        cutoffs = sum(1 for r in results.values() if r.get("finish_reason") == "length")
        e2e_vals = [float(r["e2e_s"]) for r in results.values() if r.get("e2e_s") is not None]
        tg_vals = [float(r["tg_tps_est"]) for r in results.values() if r.get("tg_tps_est") is not None]

        stem = path.stem
        if stem.endswith("__no-think"):
            model, variant = stem[: -len("__no-think")], "no-think"
        elif stem.endswith("__effort-low"):
            model, variant = stem[: -len("__effort-low")], "effort-low"
        elif stem.endswith("__kiro"):
            model, variant = stem[: -len("__kiro")], "kiro"
        else:
            model, variant = stem, "think"

        rows.append({
            "file": path.name,
            "model": model,
            "variant": variant,
            "passed": passed,
            "total": total,
            "pass_rate": round(100.0 * passed / total, 1) if total else 0.0,
            "cutoffs": cutoffs,
            "e2e_p50": percentile(e2e_vals, 50),
            "tg_median": percentile(tg_vals, 50),
        })
    return rows


def load_speed_runs(results_dir: Path) -> list[dict[str, Any]]:
    speed_dir = results_dir / "speed_tg1024"
    if not speed_dir.is_dir():
        return []
    rows: list[dict[str, Any]] = []
    for path in sorted(speed_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for r in data.get("results", []):
            ttype = r.get("test_type", "unknown")
            peak_bytes = r.get("peak_memory_bytes")
            peak_gb = round(peak_bytes / 1e9, 2) if peak_bytes else None
            gpu_util = ((r.get("system_metrics") or {}).get("gpu") or {}).get("util_avg")
            if ttype == "single":
                rows.append({
                    "model": path.stem,
                    "type": "single",
                    "batch_size": 1,
                    "pp": r.get("pp"),
                    "tg": r.get("tg"),
                    "ttft_ms": round(float(r["ttft_ms"]), 1) if r.get("ttft_ms") is not None else None,
                    "tpot_ms": round(float(r["tpot_ms"]), 2) if r.get("tpot_ms") is not None else None,
                    "pp_tps": round(float(r["processing_tps"]), 1) if r.get("processing_tps") is not None else None,
                    "tg_tps": round(float(r["gen_tps"]), 1) if r.get("gen_tps") is not None else None,
                    "e2e_s": round(float(r["e2e_latency_s"]), 2) if r.get("e2e_latency_s") is not None else None,
                    "peak_gb": peak_gb,
                    "gpu_util": gpu_util,
                })
            elif ttype == "batch":
                rows.append({
                    "model": path.stem,
                    "type": "batch",
                    "batch_size": r.get("batch_size"),
                    "pp": r.get("pp"),
                    "tg": r.get("tg"),
                    "ttft_ms": round(float(r["avg_ttft_ms"]), 1) if r.get("avg_ttft_ms") is not None else None,
                    "tpot_ms": None,
                    "pp_tps": round(float(r["pp_tps"]), 1) if r.get("pp_tps") is not None else None,
                    "tg_tps": round(float(r["tg_tps"]), 1) if r.get("tg_tps") is not None else None,
                    "e2e_s": round(float(r["e2e_latency_s"]), 2) if r.get("e2e_latency_s") is not None else None,
                    "peak_gb": peak_gb,
                    "gpu_util": gpu_util,
                })
    return rows


def format_output(rows: list[dict[str, Any]], columns: list[str], fmt: str) -> str:
    if fmt == "json":
        return json.dumps(rows, indent=2, ensure_ascii=False)

    if fmt == "csv":
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
        return buf.getvalue().rstrip()

    str_rows = [[("—" if r.get(c) is None else str(r.get(c))) for c in columns] for r in rows]

    if fmt == "md":
        lines = [
            "| " + " | ".join(columns) + " |",
            "| " + " | ".join(["---"] * len(columns)) + " |",
        ]
        for sr in str_rows:
            lines.append("| " + " | ".join(sr) + " |")
        return "\n".join(lines)

    # Pretty ASCII table
    widths = [max(len(c), *(len(sr[idx]) for sr in str_rows)) if str_rows else len(c) for idx, c in enumerate(columns)]
    header = "  ".join(c.ljust(widths[i]) for i, c in enumerate(columns))
    sep = "  ".join("-" * widths[i] for i in range(len(columns)))
    body = ["  ".join(sr[i].ljust(widths[i]) for i in range(len(columns))) for sr in str_rows]
    return "\n".join([header, sep, *body])


def cmd_summary(args: argparse.Namespace) -> int:
    rows = load_bench_runs(args.results_dir)
    if args.bench:
        rows = [r for r in rows if r["bench"] == args.bench]
    if args.model:
        q = args.model.lower()
        rows = [r for r in rows if q in r["model"].lower()]
    if args.variant:
        rows = [r for r in rows if r["raw_variant"] == args.variant]

    rows.sort(key=lambda r: (r["bench"], -r["accuracy"], r["e2e_p50"] or 9999.0))
    cols = ["model", "bench", "variant", "n", "accuracy", "e2e_p50", "e2e_p90", "wall_s", "cutoffs", "credits"]
    print(format_output(rows, cols, args.format))
    return 0


def cmd_praxis(args: argparse.Namespace) -> int:
    rows = load_praxis_runs(args.results_dir)
    if args.model:
        q = args.model.lower()
        rows = [r for r in rows if q in r["model"].lower()]
    rows.sort(key=lambda r: (-r["pass_rate"], r["e2e_p50"] or 9999.0))
    cols = ["model", "variant", "passed", "total", "pass_rate", "cutoffs", "e2e_p50", "tg_median"]
    print(format_output(rows, cols, args.format))
    return 0


def cmd_thinking_tax(args: argparse.Namespace) -> int:
    # 1. Praxis-Suite (think vs. no-think / effort-low)
    praxis_rows = load_praxis_runs(args.results_dir)
    praxis_grouped: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for r in praxis_rows:
        if r["variant"] != "kiro":
            praxis_grouped[r["model"]][r["variant"]] = r

    deltas: list[dict[str, Any]] = []
    for model, variants in sorted(praxis_grouped.items()):
        base = variants.get("think")
        if not base:
            continue
        for alt_name in ("no-think", "effort-low"):
            alt = variants.get(alt_name)
            if not alt:
                continue
            speedup = (
                round(base["e2e_p50"] / alt["e2e_p50"], 2)
                if base["e2e_p50"] and alt["e2e_p50"]
                else None
            )
            deltas.append({
                "model": model,
                "suite": "praxis",
                "compare": alt_name,
                "score_think": base["pass_rate"],
                "score_alt": alt["pass_rate"],
                "score_delta": round(alt["pass_rate"] - base["pass_rate"], 1),
                "p50_think": base["e2e_p50"],
                "p50_alt": alt["e2e_p50"],
                "speedup_x": speedup,
                "cutoffs_think": base["cutoffs"],
                "cutoffs_alt": alt["cutoffs"],
            })

    # 2. Standard-Benchmarks (falls think + no-think/effort-low vorhanden)
    bench_rows = load_bench_runs(args.results_dir)
    bench_grouped: dict[tuple[str, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    for r in bench_rows:
        if not r["is_kiro"]:
            bench_grouped[(r["model"], r["bench"])][r["raw_variant"]] = r

    for (model, bench), variants in sorted(bench_grouped.items()):
        base = variants.get("think")
        if not base:
            continue
        for alt_name in ("no-think", "effort-low"):
            alt = variants.get(alt_name)
            if not alt:
                continue
            speedup = (
                round(base["e2e_p50"] / alt["e2e_p50"], 2)
                if base["e2e_p50"] and alt["e2e_p50"]
                else None
            )
            deltas.append({
                "model": model,
                "suite": bench,
                "compare": alt_name,
                "score_think": base["accuracy"],
                "score_alt": alt["accuracy"],
                "score_delta": round(alt["accuracy"] - base["accuracy"], 1),
                "p50_think": base["e2e_p50"],
                "p50_alt": alt["e2e_p50"],
                "speedup_x": speedup,
                "cutoffs_think": base["cutoffs"],
                "cutoffs_alt": alt["cutoffs"],
            })

    cols = [
        "model", "suite", "compare",
        "score_think", "score_alt", "score_delta",
        "p50_think", "p50_alt", "speedup_x",
        "cutoffs_think", "cutoffs_alt",
    ]
    print(format_output(deltas, cols, args.format))
    return 0


def cmd_speed(args: argparse.Namespace) -> int:
    rows = load_speed_runs(args.results_dir)
    if args.type:
        rows = [r for r in rows if r["type"] == args.type]
    if args.pp is not None:
        rows = [r for r in rows if r["pp"] == args.pp]
    if args.model:
        q = args.model.lower()
        rows = [r for r in rows if q in r["model"].lower()]

    rows.sort(key=lambda r: (r["type"], r["pp"] or 0, r["batch_size"] or 1, -(r["tg_tps"] or 0)))
    cols = ["model", "type", "batch_size", "pp", "tg", "ttft_ms", "pp_tps", "tg_tps", "e2e_s", "peak_gb", "gpu_util"]
    print(format_output(rows, cols, args.format))
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    target = Path(args.file)
    if not target.is_file():
        print(f"Fehler: Datei nicht gefunden: {target}", file=sys.stderr)
        return 1

    data = json.loads(target.read_text(encoding="utf-8"))
    parsed = parse_bench_filename(target.stem)

    if parsed and isinstance(data.get("results"), list):
        _, bench, variant = parsed
        items = data["results"]
        acc = data.get("accuracy") or round(100.0 * sum(1 for i in items if i.get("correct")) / max(1, len(items)), 1)
        e2e = [float(i["e2e_s"]) for i in items if i.get("e2e_s") is not None]
        p50 = percentile(e2e, 50)

        peers = [r for r in load_bench_runs(args.results_dir) if r["bench"] == bench]
        peers.sort(key=lambda r: (-r["accuracy"], r["e2e_p50"] or 9999.0))
        rank = sum(1 for p in peers if p["accuracy"] > acc) + 1
        best = peers[0] if peers else None

        print(f"Datei: {target.name} ({bench}, {variant})")
        print(f"Score: {acc}% ({len(items)} Items) | e2e_p50: {p50}s")
        if best:
            print(f"Rang vs. Baseline ({len(peers)} Läufe): #{rank} | Bestwert: {best['accuracy']}% ({best['model']} [{best['variant']}])")
        return 0

    if isinstance(data.get("results"), dict):
        results = data["results"]
        passed = sum(1 for r in results.values() if r.get("passed") is True)
        total = len(results)
        rate = round(100.0 * passed / max(1, total), 1)
        peers = load_praxis_runs(args.results_dir)
        rank = sum(1 for p in peers if p["pass_rate"] > rate) + 1
        print(f"Praxis-Suite: {data.get('model', target.stem)}")
        print(f"Pass-Rate: {passed}/{total} ({rate}%) | Rang vs. Baseline ({len(peers)} Läufe): #{rank}")
        return 0

    print("Fehler: Unbekanntes JSON-Format (erwartet Standard-Benchmark-Liste oder Praxis-Dict).", file=sys.stderr)
    return 1


def cmd_export_sqlite(args: argparse.Namespace) -> int:
    out_path: Path = args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_suffix(".tmp")
    if tmp_path.exists():
        tmp_path.unlink()

    conn = sqlite3.connect(tmp_path)
    try:
        cur = conn.cursor()
        cur.executescript(
            """
            CREATE TABLE bench_runs (
                run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                file TEXT NOT NULL,
                model TEXT NOT NULL,
                bench TEXT NOT NULL,
                variant TEXT NOT NULL,
                is_kiro INTEGER NOT NULL,
                n INTEGER NOT NULL,
                correct INTEGER NOT NULL,
                accuracy REAL NOT NULL,
                wall_s REAL,
                sum_e2e_s REAL,
                total_credits REAL,
                updated_at TEXT
            );

            CREATE TABLE bench_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL REFERENCES bench_runs(run_id),
                pos INTEGER,
                item_id TEXT,
                gold TEXT,
                pred TEXT,
                correct INTEGER NOT NULL,
                error_class TEXT NOT NULL,
                e2e_s REAL,
                credits REAL,
                raw_content TEXT
            );

            CREATE TABLE praxis_runs (
                run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                file TEXT NOT NULL,
                model TEXT NOT NULL,
                variant TEXT NOT NULL,
                passed INTEGER NOT NULL,
                total INTEGER NOT NULL,
                pass_rate REAL NOT NULL,
                cutoffs INTEGER NOT NULL,
                updated_at TEXT
            );

            CREATE TABLE praxis_cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL REFERENCES praxis_runs(run_id),
                case_id TEXT NOT NULL,
                title TEXT,
                passed INTEGER,
                score TEXT,
                ttft_s REAL,
                e2e_s REAL,
                tg_tps_est REAL,
                finish_reason TEXT,
                prompt_tokens INTEGER,
                completion_tokens INTEGER,
                reasoning_chars INTEGER,
                mode TEXT,
                details TEXT,
                content TEXT
            );

            CREATE TABLE speed_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model TEXT NOT NULL,
                test_type TEXT NOT NULL,
                batch_size INTEGER,
                pp INTEGER,
                tg INTEGER,
                ttft_ms REAL,
                tpot_ms REAL,
                pp_tps REAL,
                tg_tps REAL,
                e2e_s REAL,
                peak_gb REAL,
                gpu_util_avg REAL
            );

            CREATE INDEX idx_bench_items_run ON bench_items(run_id);
            CREATE INDEX idx_bench_items_item ON bench_items(item_id);
            CREATE INDEX idx_praxis_cases_run ON praxis_cases(run_id, case_id);
            """
        )

        # 1. Standard-Benchmarks + Item-Level
        bench_count = 0
        item_count = 0
        for path in sorted(args.results_dir.glob("*__*.json")):
            parsed = parse_bench_filename(path.stem)
            if not parsed:
                continue
            base_model, bench, variant = parsed
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data.get("results")
            if not isinstance(items, list) or not items:
                continue
            is_kiro = 1 if ("(Kiro)" in str(data.get("model", "")) or data.get("offline_no_tools")) else 0
            correct = sum(1 for i in items if i.get("correct"))
            total = len(items)
            acc = float(data.get("accuracy") if data.get("accuracy") is not None else round(100.0 * correct / total, 1))
            cur.execute(
                """
                INSERT INTO bench_runs (file, model, bench, variant, is_kiro, n, correct, accuracy, wall_s, sum_e2e_s, total_credits, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    path.name, base_model, bench, variant, is_kiro, total, correct, acc,
                    data.get("wall_s"), data.get("sum_e2e_s"), data.get("total_credits"), data.get("updated_at"),
                ),
            )
            run_id = cur.lastrowid
            bench_count += 1

            cur.executemany(
                """
                INSERT INTO bench_items (run_id, pos, item_id, gold, pred, correct, error_class, e2e_s, credits, raw_content)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        run_id,
                        i.get("pos"),
                        str(i.get("id")) if i.get("id") is not None else None,
                        str(i.get("gold")) if i.get("gold") is not None else None,
                        str(i.get("pred")) if i.get("pred") is not None else None,
                        1 if i.get("correct") else 0,
                        classify_error(i),
                        i.get("e2e_s"),
                        i.get("credits"),
                        i.get("raw_content"),
                    )
                    for i in items
                ],
            )
            item_count += len(items)

        # 2. Praxis-Suite
        praxis_count = 0
        case_count = 0
        for path in sorted(args.results_dir.glob("*.json")):
            if "__" in path.stem and not path.stem.endswith(("__no-think", "__effort-low", "__kiro")):
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            results = data.get("results")
            if not isinstance(results, dict):
                continue
            stem = path.stem
            if stem.endswith("__no-think"):
                model, variant = stem[: -len("__no-think")], "no-think"
            elif stem.endswith("__effort-low"):
                model, variant = stem[: -len("__effort-low")], "effort-low"
            elif stem.endswith("__kiro"):
                model, variant = stem[: -len("__kiro")], "kiro"
            else:
                model, variant = stem, "think"

            passed = sum(1 for r in results.values() if r.get("passed") is True)
            total = len(results)
            rate = round(100.0 * passed / total, 1) if total else 0.0
            cutoffs = sum(1 for r in results.values() if r.get("finish_reason") == "length")
            cur.execute(
                """
                INSERT INTO praxis_runs (file, model, variant, passed, total, pass_rate, cutoffs, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (path.name, model, variant, passed, total, rate, cutoffs, data.get("updated_at")),
            )
            run_id = cur.lastrowid
            praxis_count += 1

            case_rows = []
            for cid, r in results.items():
                usage = r.get("usage") or {}
                p_val = None if r.get("passed") is None else (1 if r.get("passed") else 0)
                case_rows.append((
                    run_id, cid, r.get("title"), p_val, str(r.get("score")) if r.get("score") is not None else None,
                    r.get("ttft_s"), r.get("e2e_s"), r.get("tg_tps_est"), r.get("finish_reason"),
                    usage.get("prompt_tokens"), usage.get("completion_tokens"),
                    r.get("reasoning_chars"), r.get("mode"), r.get("details"), r.get("content"),
                ))
            cur.executemany(
                """
                INSERT INTO praxis_cases (run_id, case_id, title, passed, score, ttft_s, e2e_s, tg_tps_est, finish_reason, prompt_tokens, completion_tokens, reasoning_chars, mode, details, content)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                case_rows,
            )
            case_count += len(case_rows)

        # 3. Speed-Sweeps
        speed_rows = load_speed_runs(args.results_dir)
        cur.executemany(
            """
            INSERT INTO speed_runs (model, test_type, batch_size, pp, tg, ttft_ms, tpot_ms, pp_tps, tg_tps, e2e_s, peak_gb, gpu_util_avg)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    r["model"], r["type"], r["batch_size"], r["pp"], r["tg"],
                    r["ttft_ms"], r["tpot_ms"], r["pp_tps"], r["tg_tps"],
                    r["e2e_s"], r["peak_gb"], r["gpu_util"],
                )
                for r in speed_rows
            ],
        )

        conn.commit()
    finally:
        conn.close()

    tmp_path.replace(out_path)
    print(
        f"SQLite-Export geschrieben: {out_path} "
        f"({bench_count} bench_runs / {item_count} bench_items, "
        f"{praxis_count} praxis_runs / {case_count} praxis_cases, "
        f"{len(speed_rows)} speed_runs)"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Auswertungstool für eval_results/")
    parser.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS_DIR, help="Pfad zu eval_results/")
    parser.add_argument("--format", choices=("table", "md", "csv", "json"), default="table", help="Ausgabeformat")

    sub = parser.add_subparsers(dest="command", required=True)

    p_sum = sub.add_parser("summary", help="Standard-Benchmarks tabellarisch auswerten")
    p_sum.add_argument("--bench", choices=KNOWN_BENCHES, help="Auf einen Benchmark filtern")
    p_sum.add_argument("--model", help="Teilstring-Filter auf Modellnamen")
    p_sum.add_argument("--variant", choices=("think", "no-think", "effort-low"), help="Variante filtern")
    p_sum.set_defaults(func=cmd_summary)

    p_prax = sub.add_parser("praxis", help="Praxis-Suite (TC-01..TC-14) auswerten")
    p_prax.add_argument("--model", help="Teilstring-Filter auf Modellnamen")
    p_prax.set_defaults(func=cmd_praxis)

    p_tax = sub.add_parser("thinking-tax", help="Delta think vs. no-think / effort-low berechnen")
    p_tax.set_defaults(func=cmd_thinking_tax)

    p_spd = sub.add_parser("speed", help="Speed-Sweeps aus eval_results/speed_tg1024/ auswerten")
    p_spd.add_argument("--type", choices=("single", "batch"), help="Single-Request oder Batching")
    p_spd.add_argument("--pp", type=int, help="Prompt-Tokens filtern (z. B. 1024, 131072)")
    p_spd.add_argument("--model", help="Teilstring-Filter auf Modellnamen")
    p_spd.set_defaults(func=cmd_speed)

    p_cmp = sub.add_parser("compare", help="Eigene Ergebnis-JSON gegen Baseline-Daten vergleichen")
    p_cmp.add_argument("file", help="Pfad zur Ergebnis-JSON-Datei")
    p_cmp.set_defaults(func=cmd_compare)

    p_sql = sub.add_parser("export-sqlite", help="Alle eval_results/ in eine SQLite-Datenbank exportieren")
    p_sql.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "exports" / "eval.db",
        help="Zielpfad der SQLite-Datei (Default: exports/eval.db)",
    )
    p_sql.set_defaults(func=cmd_export_sqlite)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
