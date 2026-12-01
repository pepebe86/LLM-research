#!/usr/bin/env python3
"""
Führt die exakten oMLX-Benchmarks WINOGRANDE (n=200) und GSM8K (n=100)
(deterministic_sample seed=42) über `kiro-cli chat` im Non-Interactive
Zero-Tool-Modus (--trust-tools=, kein Internet) aus.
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

from run_kiro_mmlu_pro import (
    OMLX_EVAL_DIR,
    RESULTS_DIR,
    SAMPLE_SEED,
    call_kiro_offline_with_retry,
    extract_mc_answer,
)

GSM8K_FEW_SHOT = [
    {
        "question": "There are 15 trees in the grove. Grove workers will plant trees in the grove today. After they are done, there will be 21 trees. How many trees did the grove workers plant today?",
        "answer": "There are 15 trees originally. Then there were 21 trees after some more were planted. So there must have been 21 - 15 = 6 trees planted. #### 6",
    },
    {
        "question": "If there are 3 cars in the parking lot and 2 more cars arrive, how many cars are in the parking lot?",
        "answer": "There are originally 3 cars. Then 2 more arrive. So there are 3 + 2 = 5 cars. #### 5",
    },
    {
        "question": "Leah had 32 chocolates and her sister had 42. If they ate 35, how many pieces do they have left in total?",
        "answer": "Originally, Leah had 32 chocolates and her sister had 42. So in total they had 32 + 42 = 74. After eating 35, they had 74 - 35 = 39. #### 39",
    },
    {
        "question": "Jason had 20 lollipops. He gave Denny some lollipops. Now Jason has 12 lollipops. How many lollipops did Jason give to Denny?",
        "answer": "Jason had 20 lollipops originally. Then he had 12 after giving some to Denny. So he gave Denny 20 - 12 = 8 lollipops. #### 8",
    },
    {
        "question": "Shawn has five toys. For Christmas, he got two toys each from his mom and dad. How many toys does he have now?",
        "answer": "Shawn started with 5 toys. He got 2 from mom and 2 from dad, so 2 + 2 = 4 more toys. Now he has 5 + 4 = 9 toys. #### 9",
    },
]

_NUMBER_PATTERN = r"-?\d(?:[\d,]*\d)?(?:\.\d+)?"


def _extract_numeric_answer(text: str) -> str:
    match = re.search(rf"####\s*({_NUMBER_PATTERN})", text)
    if match:
        return match.group(1).replace(",", "")
    numbers = re.findall(_NUMBER_PATTERN, text)
    if numbers:
        return numbers[-1].replace(",", "")
    return ""


def _normalize_number(s: str) -> str:
    s = s.strip().replace(",", "")
    try:
        val = float(s)
        return str(int(val)) if val == int(val) else str(val)
    except (ValueError, OverflowError):
        return s


def load_winogrande(n: int = 200) -> tuple[list[dict], int]:
    items = []
    with open(OMLX_EVAL_DIR / "data" / "winogrande_val.jsonl", "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            it = json.loads(line)
            items.append({
                "id": it.get("id", f"wg_{idx}"),
                "sentence": it["sentence"],
                "option1": it["option1"],
                "option2": it["option2"],
                "answer": it["answer"],
            })
    total = len(items)
    if 0 < n < total:
        return random.Random(SAMPLE_SEED).sample(items, n), total
    return items, total


def load_gsm8k(n: int = 100) -> tuple[list[dict], int]:
    items = []
    with open(OMLX_EVAL_DIR / "data" / "gsm8k_test.jsonl", "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            it = json.loads(line)
            items.append({
                "id": str(idx),
                "question": it.get("question", ""),
                "answer": _extract_numeric_answer(it.get("answer", "")),
            })
    total = len(items)
    if 0 < n < total:
        return random.Random(SAMPLE_SEED).sample(items, n), total
    return items, total


def format_winogrande(item: dict) -> str:
    return "\n".join([
        "Choose the correct option to fill in the blank (_). Answer with just the number (1 or 2).\n",
        f"Sentence: {item['sentence']}\n",
        f"1. {item['option1']}",
        f"2. {item['option2']}",
        "\nAnswer:",
    ])


def format_gsm8k(item: dict) -> str:
    parts = [
        "Solve the following math problem step by step. "
        "End your answer with #### followed by the final numeric answer.\n"
    ]
    for ex in GSM8K_FEW_SHOT:
        parts.append(f"Question: {ex['question']}")
        parts.append(f"Answer: {ex['answer']}\n")
    parts.append(f"Question: {item['question']}")
    parts.append("Answer:")
    return "\n".join(parts)


def run_bench(
    bench_name: str,
    slug: str,
    items: list[dict],
    dataset_total: int,
    format_fn,
    extract_fn,
    check_fn,
    model: str,
    workers: int,
    effort: str,
) -> dict:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_model = re.sub(r"[^a-zA-Z0-9._-]+", "_", model).strip("_")
    suffix = f"__effort-{effort}" if effort else ""
    progress_path = RESULTS_DIR / f"{safe_model}{suffix}__{slug}_progress.jsonl"
    out_path = RESULTS_DIR / f"{safe_model}{suffix}__{slug}.json"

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
        f"[{model}] {bench_name} Sample={len(items)}/{dataset_total} | "
        f"Bereits fertig: {len(done_by_id)} | Offen: {len(todo)} | Workers={workers}",
        flush=True,
    )

    lock = threading.Lock()
    t_start = time.perf_counter()

    def run_one(pos_item: tuple[int, dict]) -> dict:
        pos, item = pos_item
        prompt = format_fn(item)
        res = call_kiro_offline_with_retry(model, prompt, effort)
        pred = extract_fn(res["content"], item)
        ok = check_fn(pred, item)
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
                    f"  [{bench_name} {n_done}/{len(items)}] acc={n_ok/n_done*100:.1f}% ({n_ok}/{n_done}) | "
                    f"last={pred}=={item['answer']} ({'OK' if ok else 'FAIL'}) | credits_sum={tot_cred:.3f}",
                    flush=True,
                )
        return rec

    if todo:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            list(ex.map(run_one, todo))

    wall_s = round(time.perf_counter() - t_start, 2)
    ordered = [done_by_id[str(it["id"])] for it in items if str(it["id"]) in done_by_id]
    correct = sum(1 for r in ordered if r["correct"])
    total = len(ordered)
    total_credits = round(sum(r["credits"] for r in ordered), 4)
    sum_e2e_s = round(sum(r["e2e_s"] for r in ordered), 2)

    summary = {
        "model": f"{model} (Kiro)",
        "benchmark": bench_name,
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
        f"\nFERTIG: {summary['model']} {bench_name} = {summary['accuracy']}% ({correct}/{total}) | "
        f"wall={wall_s}s | sum_e2e={sum_e2e_s}s | credits={total_credits}\n",
        flush=True,
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="claude-opus-5.5")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--effort", default="")
    args = parser.parse_args()

    wg_items, wg_tot = load_winogrande(200)
    run_bench(
        "WINOGRANDE",
        "winogrande",
        wg_items,
        wg_tot,
        format_winogrande,
        lambda resp, _it: extract_mc_answer(resp, ["1", "2"]),
        lambda pred, it: pred == it["answer"],
        args.model,
        args.workers,
        args.effort,
    )

    gsm_items, gsm_tot = load_gsm8k(100)
    run_bench(
        "GSM8K",
        "gsm8k",
        gsm_items,
        gsm_tot,
        format_gsm8k,
        lambda resp, _it: _extract_numeric_answer(resp),
        lambda pred, it: bool(pred) and _normalize_number(pred) == _normalize_number(it["answer"]),
        args.model,
        args.workers,
        args.effort,
    )


if __name__ == "__main__":
    main()
