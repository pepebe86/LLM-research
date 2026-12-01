#!/usr/bin/env python3
"""
Führt den exakten oMLX MMLU-PRO Benchmark (n=300, stratified_sample seed=42)
über `kiro-cli chat` im Non-Interactive Zero-Tool-Modus (--trust-tools=, kein Internet)
aus und speichert Zwischenergebnisse inkrementell + das Gesamtergebnis unter
eval_results/<model>__mmlu_pro.json.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import random
import re
import subprocess
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

OMLX_EVAL_DIR = Path("/Applications/oMLX.app/Contents/Resources/omlx/eval")
DATA_PATH = OMLX_EVAL_DIR / "data" / "mmlu_pro_test.jsonl"
RESULTS_DIR = Path(__file__).resolve().parent.parent / "eval_results"
SAMPLE_SEED = 42


def load_mmlu_pro_sample(sample_size: int = 300) -> tuple[list[dict], int]:
    """Exakt identisches Laden & stratified_sample wie in omlx/eval/mmlu_pro.py."""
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
            "id": item.get("id", f"q_{idx}"),
            "question": item["question"],
            "choices": choices,
            "labels": labels,
            "answer": item["answer"],
            "subject": item.get("subject", "general"),
        })

    dataset_total = len(normalized)
    if sample_size == 0 or sample_size >= dataset_total:
        return normalized, dataset_total

    rng = random.Random(SAMPLE_SEED)
    groups: dict[str, list[dict]] = {}
    for item in normalized:
        groups.setdefault(item.get("subject", "unknown"), []).append(item)

    sampled: list[dict] = []
    remaining = sample_size
    sorted_cats = sorted(groups.keys())
    for i, cat in enumerate(sorted_cats):
        group = groups[cat]
        if i == len(sorted_cats) - 1:
            count = remaining
        else:
            count = max(1, round(len(group) / dataset_total * sample_size))
            count = min(count, remaining, len(group))
        selected = rng.sample(group, min(count, len(group)))
        sampled.extend(selected)
        remaining -= len(selected)
        if remaining <= 0:
            break

    return sampled, dataset_total


def format_prompt(item: dict) -> str:
    """Exakt wie omlx/eval/mmlu_pro.py + explizites Tool-/Internet-Verbot."""
    parts = [
        "Answer the following question. Answer with just the letter.\n",
        f"Question: {item['question']}\n",
    ]
    for label, choice in zip(item["labels"], item["choices"]):
        parts.append(f"{label}. {choice}")
    parts.append("\nAnswer:")
    return "\n".join(parts)


def extract_mc_answer(response: str, valid_letters: list[str]) -> str:
    """Exakt wie BaseBenchmark._extract_mc_answer in omlx/eval/base.py."""
    response_upper = response.strip().upper()
    pattern_letters = "".join(valid_letters)

    answer_patterns = re.findall(
        r"(?:answer\s*(?:is|:)\s*)([" + pattern_letters + r"])\b",
        response_upper,
        re.IGNORECASE,
    )
    if answer_patterns:
        return answer_patterns[-1]

    all_matches = re.findall(r"\b([" + pattern_letters + r"])\b", response_upper)
    if all_matches:
        return all_matches[-1]

    if response.strip() and response.strip()[0].upper() in valid_letters:
        return response.strip()[0].upper()

    ascii_matches = re.findall(r"\b([" + pattern_letters + r"])\b", response_upper, re.ASCII)
    if ascii_matches:
        return ascii_matches[-1]

    return ""


def call_kiro_offline(model: str, prompt: str, effort: str = "") -> dict:
    """Ruft kiro-cli im isolierten leeren Temp-Dir mit --trust-tools= (0 Tools) auf."""
    with tempfile.TemporaryDirectory(prefix="kiro_mmlu_") as tmpdir:
        cmd = [
            "kiro-cli",
            "chat",
            "--no-interactive",
            "--trust-tools=",
            "--model",
            model,
            "--output-format",
            "stream-json",
        ]
        if effort:
            cmd.extend(["--effort", effort])

        t0 = time.perf_counter()
        first_tok_t = None
        proc = subprocess.Popen(
            cmd,
            cwd=tmpdir,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        assert proc.stdin is not None and proc.stdout is not None
        proc.stdin.write(prompt)
        proc.stdin.close()

        chunks: list[str] = []
        final_text = ""
        credits_used = 0.0
        turn_duration_ms = None
        tool_events: list[str] = []

        for raw_line in proc.stdout:
            line = raw_line.strip()
            if not line.startswith("{"):
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue

            etype = obj.get("type")
            data = obj.get("data") or {}
            if etype == "sessionUpdate":
                upd = data.get("update") or {}
                stype = upd.get("sessionUpdate")
                if stype == "agent_message_chunk":
                    txt = (upd.get("content") or {}).get("text") or ""
                    if txt:
                        if first_tok_t is None:
                            first_tok_t = time.perf_counter()
                        chunks.append(txt)
                elif stype == "tool_call_update":
                    tname = ((upd.get("_meta") or {}).get("kiro") or {}).get("toolName", "")
                    s_upd = str(upd)
                    is_empty_local_noop = ("No symbols found" in s_upd or "'totalFiles': 0" in s_upd)
                    if upd.get("status") == "completed" and tname != "goal" and upd.get("title") != "Goal complete" and not is_empty_local_noop:
                        tool_events.append(s_upd)
            elif etype == "metadata":
                if data.get("turnDurationMs") is not None:
                    turn_duration_ms = data["turnDurationMs"]
                for mu in data.get("meteringUsage") or []:
                    if mu.get("unit") == "credit":
                        credits_used = float(mu.get("value") or 0.0)
            elif etype == "runFinished":
                if data.get("finalText"):
                    final_text = data["finalText"]

        stderr_txt = proc.stderr.read() if proc.stderr else ""
        rc = proc.wait(timeout=180)
        t_end = time.perf_counter()

    if tool_events:
        raise RuntimeError(f"Verbotene Tool-Nutzung erkannt: {tool_events[:2]}")
    if rc != 0 and not final_text and not chunks:
        raise RuntimeError(f"kiro-cli exit={rc}: {stderr_txt.strip()[:400]}")

    content = (final_text or "".join(chunks)).strip()
    e2e_s = (turn_duration_ms / 1000.0) if turn_duration_ms is not None else (t_end - t0)
    ttft_s = (first_tok_t - t0) if first_tok_t is not None else e2e_s

    return {
        "content": content,
        "ttft_s": round(ttft_s, 3),
        "e2e_s": round(e2e_s, 3),
        "credits": credits_used,
        "reasoning_chars": 0,
    }


def call_kiro_offline_with_retry(model: str, prompt: str, effort: str = "", max_attempts: int = 3) -> dict:
    last_err: Exception | None = None
    cur_prompt = prompt
    for attempt in range(1, max_attempts + 1):
        try:
            return call_kiro_offline(model, cur_prompt, effort)
        except Exception as exc:
            if "Verbotene Tool-Nutzung" in str(exc):
                cur_prompt = prompt + "\n\nIMPORTANT: Do NOT call or invoke any tools (no search_symbols, no file/web tools). Output only the direct answer."
            last_err = exc
            if attempt < max_attempts:
                time.sleep(2.0 * attempt)
    assert last_err is not None
    raise last_err


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="claude-opus-5.5")
    parser.add_argument("--sample-size", type=int, default=300)
    parser.add_argument("--limit", type=int, default=0, help="Nur die ersten N Fragen aus dem Sample ausführen")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--effort", default="")
    args = parser.parse_args()

    items, dataset_total = load_mmlu_pro_sample(args.sample_size)
    if args.limit > 0:
        items = items[: args.limit]

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_model = re.sub(r"[^a-zA-Z0-9._-]+", "_", args.model).strip("_")
    suffix = f"__effort-{args.effort}" if args.effort else ""
    progress_path = RESULTS_DIR / f"{safe_model}{suffix}__mmlu_pro_progress.jsonl"
    out_path = RESULTS_DIR / f"{safe_model}{suffix}__mmlu_pro.json"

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
        f"[{args.model}] MMLU-PRO Sample={len(items)}/{dataset_total} | "
        f"Bereits fertig: {len(done_by_id)} | Offen: {len(todo)} | Workers={args.workers}",
        flush=True,
    )

    lock = threading.Lock()
    t_start = time.perf_counter()

    def run_one(pos_item: tuple[int, dict]) -> dict:
        pos, item = pos_item
        prompt = format_prompt(item)
        res = call_kiro_offline_with_retry(args.model, prompt, args.effort)
        pred = extract_mc_answer(res["content"], item["labels"])
        ok = pred == item["answer"]
        rec = {
            "pos": pos,
            "id": item["id"],
            "subject": item["subject"],
            "gold": item["answer"],
            "pred": pred,
            "correct": ok,
            "e2e_s": res["e2e_s"],
            "credits": res["credits"],
            "reasoning_chars": res["reasoning_chars"],
            "raw_content": res["content"],
        }
        with lock:
            with open(progress_path, "a", encoding="utf-8") as pf:
                pf.write(json.dumps(rec, ensure_ascii=False) + "\n")
            done_by_id[str(item["id"])] = rec
            n_done = len(done_by_id)
            n_ok = sum(1 for r in done_by_id.values() if r["correct"])
            tot_cred = sum(r["credits"] for r in done_by_id.values())
            if n_done % 10 == 0 or len(todo) <= 10 or n_done == len(items):
                print(
                    f"  [{n_done}/{len(items)}] acc={n_ok/n_done*100:.1f}% ({n_ok}/{n_done}) | "
                    f"last={item['subject']}: {pred}=={item['answer']} ({'OK' if ok else 'FAIL'}) | "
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

    by_subj: dict[str, dict] = {}
    for r in ordered:
        s = by_subj.setdefault(r["subject"], {"correct": 0, "total": 0})
        s["total"] += 1
        if r["correct"]:
            s["correct"] += 1
    for s in by_subj.values():
        s["accuracy"] = round(s["correct"] / s["total"] * 100, 2) if s["total"] else 0.0

    summary = {
        "model": f"{args.model} (Kiro)",
        "benchmark": "MMLU_PRO",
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
        "by_subject": by_subj,
        "results": ordered,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(
        f"\nFERTIG: {summary['model']} MMLU_PRO = {summary['accuracy']}% ({correct}/{total}) | "
        f"wall={wall_s}s | sum_e2e={sum_e2e_s}s | credits={total_credits}",
        flush=True,
    )
    print(f"Gespeichert: {out_path}", flush=True)


if __name__ == "__main__":
    main()
