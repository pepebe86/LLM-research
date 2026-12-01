#!/usr/bin/env python3
"""
Führt den exakten oMLX LiveCodeBench Benchmark (n=200, deterministic_sample seed=42)
über `kiro-cli chat` im Non-Interactive Zero-Tool-Modus (--trust-tools=, kein Internet)
aus und prüft die Lösungen (stdin/stdout & functional) in einer ressourcenlimitierten Sandbox.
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
    _LAUNCHER,
    _extract_last_code_block,
)
from run_kiro_mmlu_pro import (
    OMLX_EVAL_DIR,
    RESULTS_DIR,
    SAMPLE_SEED,
    call_kiro_offline_with_retry,
)

DATA_PATH = OMLX_EVAL_DIR / "data" / "livecodebench.jsonl"
EXEC_TIMEOUT_SECONDS = 30
_FUNCTIONAL_PREAMBLE = "from typing import *\nimport json\n"


def load_lcb_sample(sample_size: int = 200) -> tuple[list[dict], int]:
    items = []
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            tc_raw = item.get("public_test_cases", "[]")
            if isinstance(tc_raw, str):
                try:
                    tcs = json.loads(tc_raw)
                except (json.JSONDecodeError, TypeError):
                    tcs = []
            else:
                tcs = tc_raw
            if not isinstance(tcs, list) or not tcs:
                continue
            inputs = [tc.get("input", "") for tc in tcs]
            outputs = [tc.get("output", "") for tc in tcs]
            if not inputs or not outputs:
                continue
            items.append({
                "id": item.get("question_id", str(i)),
                "title": item.get("question_title", f"Problem {i}"),
                "description": item.get("question_content", ""),
                "inputs": inputs,
                "outputs": outputs,
                "difficulty": item.get("difficulty", ""),
                "starter_code": item.get("starter_code", ""),
                "testtype": tcs[0].get("testtype", "stdin"),
            })
    total = len(items)
    if 0 < sample_size < total:
        return random.Random(SAMPLE_SEED).sample(items, sample_size), total
    return items, total


def format_lcb_prompt(item: dict) -> str:
    description = item["description"]
    if item.get("testtype") == "functional":
        instruction = (
            "Implement the function in the signature below and return its result; "
            "do not read from stdin or print to stdout."
        )
        signature = f"\nSignature:\n{item['starter_code']}\n"
    else:
        instruction = "Read input from stdin and print the output to stdout."
        signature = ""
    return (
        "Solve the following programming problem in Python. "
        f"{instruction} "
        "Provide only the complete Python code, no explanations.\n\n"
        f"Problem:\n{description}\n"
        f"{signature}\n"
        "Solution:"
    )


def _entry_point(starter_code: str) -> str:
    m = re.search(r"def\s+(\w+)\s*\(", starter_code)
    return m.group(1) if m else "solve"


def _functional_script(code: str, item: dict) -> str:
    cases = json.dumps(list(zip(item["inputs"][:3], item["outputs"][:3])))
    return (
        f"{_FUNCTIONAL_PREAMBLE}\n{code}\n\n"
        "_solution = Solution()\n"
        f"for _raw, _expected in {cases}:\n"
        "    _args = [json.loads(_line) for _line in _raw.split('\\n')]\n"
        f"    _got = _solution.{_entry_point(item['starter_code'])}(*_args)\n"
        "    if isinstance(_got, tuple):\n"
        "        _got = list(_got)\n"
        "    assert _got == json.loads(_expected)\n"
    )


def _execute_code(code: str, stdin_input: str = "") -> tuple[str, bool, str]:
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(code)
        tmp_path = f.name
    try:
        res = subprocess.run(
            ["python3", "-c", _LAUNCHER, str(EXEC_MEMORY_LIMIT_BYTES), str(EXEC_TIMEOUT_SECONDS + 5), tmp_path],
            input=stdin_input,
            capture_output=True,
            text=True,
            timeout=EXEC_TIMEOUT_SECONDS,
            env={
                "PATH": os.environ.get("PATH", "/usr/bin:/usr/local/bin"),
                "HOME": os.environ.get("HOME", "/tmp"),
                "LANG": "en_US.UTF-8",
            },
        )
        return (res.stdout, True, "") if res.returncode == 0 else (res.stdout, False, res.stderr[:400])
    except subprocess.TimeoutExpired:
        return "", False, "Execution timed out"
    except Exception as e:
        return "", False, str(e)[:400]
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass


def check_lcb(code: str, item: dict) -> tuple[bool, str]:
    if not code.strip():
        return False, "Empty code"
    if item.get("testtype") == "functional":
        _, ok, err = _execute_code(_functional_script(code, item))
        return ok, err
    for inp, exp_out in zip(item["inputs"][:3], item["outputs"][:3]):
        stdin_input = inp if isinstance(inp, str) else str(inp)
        expected = exp_out.strip() if isinstance(exp_out, str) else str(exp_out).strip()
        stdout, ok, err = _execute_code(code, stdin_input)
        if not ok:
            return False, err
        if stdout.strip() != expected:
            return False, f"Mismatch: got {stdout.strip()[:100]!r} != {expected[:100]!r}"
    return True, ""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="claude-opus-5.5")
    parser.add_argument("--sample-size", type=int, default=200)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--effort", default="")
    args = parser.parse_args()

    items, dataset_total = load_lcb_sample(args.sample_size)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_model = re.sub(r"[^a-zA-Z0-9._-]+", "_", args.model).strip("_")
    suffix = f"__effort-{args.effort}" if args.effort else ""
    progress_path = RESULTS_DIR / f"{safe_model}{suffix}__livecodebench_progress.jsonl"
    out_path = RESULTS_DIR / f"{safe_model}{suffix}__livecodebench.json"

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
        f"[{args.model}] LIVECODEBENCH Sample={len(items)}/{dataset_total} | "
        f"Bereits fertig: {len(done_by_id)} | Offen: {len(todo)} | Workers={args.workers}",
        flush=True,
    )

    lock = threading.Lock()
    t_start = time.perf_counter()

    def run_one(pos_item: tuple[int, dict]) -> dict:
        pos, item = pos_item
        res = call_kiro_offline_with_retry(args.model, format_lcb_prompt(item), args.effort)
        code = _extract_last_code_block(res["content"])
        ok, err = check_lcb(code, item)
        rec = {
            "pos": pos,
            "id": item["id"],
            "difficulty": item["difficulty"],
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
            if n_done % 10 == 0 or n_done == len(items):
                print(
                    f"  [LCB {n_done}/{len(items)}] acc={n_ok/n_done*100:.1f}% ({n_ok}/{n_done}) | "
                    f"last={item['id']} ({'OK' if ok else 'FAIL'}) | credits_sum={tot_cred:.3f}",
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
        "benchmark": "LIVECODEBENCH",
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
        f"\nFERTIG: {summary['model']} LIVECODEBENCH = {summary['accuracy']}% ({correct}/{total}) | "
        f"wall={wall_s}s | sum_e2e={sum_e2e_s}s | credits={total_credits}",
        flush=True,
    )
    print(f"Gespeichert: {out_path}", flush=True)


if __name__ == "__main__":
    main()
