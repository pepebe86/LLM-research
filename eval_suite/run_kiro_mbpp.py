#!/usr/bin/env python3
"""
Führt den exakten oMLX MBPP Benchmark (n=200, deterministic_sample seed=42)
über `kiro-cli chat` im Non-Interactive Zero-Tool-Modus (--trust-tools=, kein Internet)
aus und prüft die generierten Python-Funktionen in einer ressourcenlimitierten Sandbox.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import random
import re
import subprocess
import tempfile
import threading
import time
from datetime import datetime, timezone

from run_kiro_humaneval import (
    EXEC_MEMORY_LIMIT_BYTES,
    EXEC_TIMEOUT_SECONDS,
    _LAUNCHER,
    _extract_last_code_block,
)
from run_kiro_mmlu_pro import (
    OMLX_EVAL_DIR,
    RESULTS_DIR,
    SAMPLE_SEED,
    call_kiro_offline_with_retry,
)

DATA_PATH = OMLX_EVAL_DIR / "data" / "mbpp.jsonl"


def load_mbpp_sample(sample_size: int = 200) -> tuple[list[dict], int]:
    items = []
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            it = json.loads(line)
            test_list = it.get("test_list", [])
            if not test_list:
                continue
            items.append({
                "id": str(it["task_id"]),
                "prompt": it["prompt"],
                "test_list": test_list,
                "test_setup_code": it.get("test_setup_code", ""),
            })
    total = len(items)
    if 0 < sample_size < total:
        return random.Random(SAMPLE_SEED).sample(items, sample_size), total
    return items, total


def format_mbpp_prompt(item: dict) -> str:
    test_str = "\n".join(item.get("test_list", [])[:3])
    return (
        "Write a Python function to solve the following problem. "
        "Provide only the complete function implementation, no explanations.\n\n"
        f"Problem: {item['prompt']}\n\n"
        f"Test cases:\n{test_str}\n\n"
        "Solution:"
    )


def execute_mbpp_tests(code: str, test_list: list[str], setup_code: str = "") -> tuple[bool, str]:
    test_code = "\n".join(test_list)
    script = f"{setup_code}\n{code}\n{test_code}\n"
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(script)
        tmp_path = f.name
    try:
        res = subprocess.run(
            ["python3", "-c", _LAUNCHER, str(EXEC_MEMORY_LIMIT_BYTES), str(EXEC_TIMEOUT_SECONDS + 5), tmp_path],
            capture_output=True,
            text=True,
            timeout=EXEC_TIMEOUT_SECONDS,
            env={
                "PATH": os.environ.get("PATH", "/usr/bin:/usr/local/bin"),
                "HOME": os.environ.get("HOME", "/tmp"),
                "LANG": "en_US.UTF-8",
            },
        )
        return (True, "") if res.returncode == 0 else (False, res.stderr[:400])
    except subprocess.TimeoutExpired:
        return False, "Execution timed out"
    except Exception as e:
        return False, str(e)[:400]
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="claude-opus-5.5")
    parser.add_argument("--sample-size", type=int, default=200)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--effort", default="")
    args = parser.parse_args()

    items, dataset_total = load_mbpp_sample(args.sample_size)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_model = re.sub(r"[^a-zA-Z0-9._-]+", "_", args.model).strip("_")
    suffix = f"__effort-{args.effort}" if args.effort else ""
    progress_path = RESULTS_DIR / f"{safe_model}{suffix}__mbpp_progress.jsonl"
    out_path = RESULTS_DIR / f"{safe_model}{suffix}__mbpp.json"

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
        f"[{args.model}] MBPP Sample={len(items)}/{dataset_total} | "
        f"Bereits fertig: {len(done_by_id)} | Offen: {len(todo)} | Workers={args.workers}",
        flush=True,
    )

    lock = threading.Lock()
    t_start = time.perf_counter()

    def run_one(pos_item: tuple[int, dict]) -> dict:
        pos, item = pos_item
        res = call_kiro_offline_with_retry(args.model, format_mbpp_prompt(item), args.effort)
        code = _extract_last_code_block(res["content"])
        ok, err = (
            execute_mbpp_tests(code, item["test_list"], item["test_setup_code"])
            if code.strip()
            else (False, "Empty code")
        )
        rec = {
            "pos": pos,
            "id": item["id"],
            "correct": ok,
            "error": err,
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
                    f"  [MBPP {n_done}/{len(items)}] acc={n_ok/n_done*100:.1f}% ({n_ok}/{n_done}) | "
                    f"last=task_{item['id']} ({'OK' if ok else 'FAIL'}) | credits_sum={tot_cred:.3f}",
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
        "benchmark": "MBPP",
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
        f"\nFERTIG: {summary['model']} MBPP = {summary['accuracy']}% ({correct}/{total}) | "
        f"wall={wall_s}s | sum_e2e={sum_e2e_s}s | credits={total_credits}",
        flush=True,
    )
    print(f"Gespeichert: {out_path}", flush=True)


if __name__ == "__main__":
    main()
