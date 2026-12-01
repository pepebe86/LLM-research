#!/usr/bin/env python3
"""
Führt den exakten oMLX ARC-Challenge Benchmark (n=200, deterministic_sample seed=42)
über `kiro-cli chat` im Non-Interactive Zero-Tool-Modus (--trust-tools=, kein Internet)
aus und speichert Zwischenergebnisse inkrementell + das Gesamtergebnis unter
eval_results/<model>__arc_challenge.json.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import random
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from run_kiro_mmlu_pro import (
    OMLX_EVAL_DIR,
    RESULTS_DIR,
    SAMPLE_SEED,
    call_kiro_offline_with_retry,
    extract_mc_answer,
)

DATA_PATH = OMLX_EVAL_DIR / "data" / "arc_challenge.jsonl"


def load_arc_sample(sample_size: int = 200) -> tuple[list[dict], int]:
    """Exakt identisches Laden & deterministic_sample wie in omlx/eval/arc.py."""
    items = []
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))

    normalized = []
    for idx, item in enumerate(items):
        choices = item.get("choices", [])
        labels = item.get("labels", [])
        if not choices or not labels:
            continue
        normalized.append({
            "idx": idx,
            "id": item.get("id", f"arc_{idx}"),
            "question": item["question"],
            "choices": choices,
            "labels": labels,
            "answer": item["answer"],
        })

    dataset_total = len(normalized)
    if sample_size == 0 or sample_size >= dataset_total:
        return normalized, dataset_total

    rng = random.Random(SAMPLE_SEED)
    return rng.sample(normalized, sample_size), dataset_total


def format_arc_prompt(item: dict) -> str:
    """Exakt wie omlx/eval/arc.py."""
    parts = [
        "Answer the following science question. Answer with just the letter.\n",
        f"Question: {item['question']}\n",
    ]
    for label, choice in zip(item["labels"], item["choices"]):
        parts.append(f"{label}. {choice}")
    parts.append("\nAnswer:")
    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="claude-opus-5.5")
    parser.add_argument("--sample-size", type=int, default=200)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--effort", default="")
    args = parser.parse_args()

    items, dataset_total = load_arc_sample(args.sample_size)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_model = re.sub(r"[^a-zA-Z0-9._-]+", "_", args.model).strip("_")
    suffix = f"__effort-{args.effort}" if args.effort else ""
    progress_path = RESULTS_DIR / f"{safe_model}{suffix}__arc_challenge_progress.jsonl"
    out_path = RESULTS_DIR / f"{safe_model}{suffix}__arc_challenge.json"

    done_by_id: dict[str, dict] = {}
    if progress_path.exists():
        with open(progress_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                    done_by_id[str(rec["id"])] = rec
                except Exception:
                    pass

    todo = [(i, item) for i, item in enumerate(items) if str(item["id"]) not in done_by_id]
    print(
        f"[{args.model}] ARC_CHALLENGE Sample={len(items)}/{dataset_total} | "
        f"Bereits fertig: {len(done_by_id)} | Offen: {len(todo)} | Workers={args.workers}",
        flush=True,
    )

    lock = threading.Lock()
    t_start = time.perf_counter()

    def run_one(pos_item: tuple[int, dict]) -> dict:
        pos, item = pos_item
        prompt = format_arc_prompt(item)
        res = call_kiro_offline_with_retry(args.model, prompt, args.effort)
        pred = extract_mc_answer(res["content"], item["labels"])
        ok = pred == item["answer"]
        rec = {
            "pos": pos,
            "id": item["id"],
            "gold": item["answer"],
            "pred": pred,
            "correct": ok,
            "e2e_s": res["e2e_s"],
            "credits": res["credits"],
            "raw_content": res["content"],
        }
        with lock:
            with open(progress_path, "a", encoding="utf-8") as pf:
                pf.write(json.dumps(rec, ensure_ascii=False) + "\n")
            done_by_id[str(item["id"])] = rec
            n_done = len(done_by_id)
            n_ok = sum(1 for r in done_by_id.values() if r["correct"])
            tot_cred = sum(r["credits"] for r in done_by_id.values())
            if n_done % 20 == 0 or n_done == len(items):
                print(
                    f"  [{n_done}/{len(items)}] acc={n_ok/n_done*100:.1f}% ({n_ok}/{n_done}) | "
                    f"last={pred}=={item['answer']} ({'OK' if ok else 'FAIL'}) | "
                    f"credits_sum={tot_cred:.3f}",
                    flush=True,
                )
        return rec

    if todo:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            list(ex.map(run_one, todo))

    wall_s = round(time.perf_counter() - t_start, 2)
    ordered = [done_by_id[str(it["id"])] for it in items if str(it["id"]) in done_by_id]
    correct = sum(1 for r in ordered if r["correct"])
    total = len(ordered)
    total_credits = round(sum(r["credits"] for r in ordered), 4)
    sum_e2e_s = round(sum(r["e2e_s"] for r in ordered), 2)

    summary = {
        "model": f"{args.model} (Kiro)",
        "benchmark": "ARC_CHALLENGE",
        "sample_size": len(items),
        "dataset_total": dataset_total,
        "accuracy": round(correct / total * 100, 2) if total else 0.0,
        "correct": correct,
        "total": total,
        "sum_e2e_s": sum_e2e_s,
        "wall_s": wall_s,
        "total_credits": total_credits,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "offline_no_tools": True,
        "results": ordered,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(
        f"\nFERTIG: {summary['model']} ARC_CHALLENGE = {summary['accuracy']}% ({correct}/{total}) | "
        f"wall={wall_s}s | sum_e2e={sum_e2e_s}s | credits={total_credits}",
        flush=True,
    )
    print(f"Gespeichert: {out_path}", flush=True)


if __name__ == "__main__":
    main()
