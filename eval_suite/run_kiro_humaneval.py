#!/usr/bin/env python3
"""
Führt den exakten oMLX HumanEval Benchmark (Full n=164) über `kiro-cli chat`
im Non-Interactive Zero-Tool-Modus (--trust-tools=, kein Internet) aus und
prüft die generierten Python-Funktionen in einer ressourcenlimitierten Sandbox.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import tempfile
import threading
import time
from datetime import datetime, timezone

from run_kiro_mmlu_pro import (
    OMLX_EVAL_DIR,
    RESULTS_DIR,
    call_kiro_offline_with_retry,
)

DATA_PATH = OMLX_EVAL_DIR / "data" / "humaneval.jsonl"
EXEC_TIMEOUT_SECONDS = 15
EXEC_MEMORY_LIMIT_BYTES = 256 * 1024 * 1024

_LAUNCHER = """\
import os, resource, sys
mem, cpu, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
for limit, value in ((resource.RLIMIT_AS, mem), (resource.RLIMIT_CPU, cpu)):
    try:
        resource.setrlimit(limit, (value, value))
    except (ValueError, OSError):
        pass
sys.argv = [path]
sys.path[0] = os.path.dirname(path)
with open(path) as f:
    code = compile(f.read(), path, "exec")
exec(code, {"__name__": "__main__", "__file__": path, "__builtins__": __builtins__})
"""


def _get_imports(prompt: str) -> str:
    lines = []
    for line in prompt.split("\n"):
        stripped = line.strip()
        if stripped.startswith("import ") or stripped.startswith("from "):
            lines.append(line)
    return "\n".join(lines)


def _body_under(prompt: str, body: str) -> str:
    lines = body.split("\n")
    last = next((line for line in reversed(prompt.split("\n")) if line.strip()), "")
    pad = last[: len(last) - len(last.lstrip())] or "    "
    rest = lines[1:]
    if all(not line.strip() or line[0] not in " \t" for line in rest):
        rest = [pad + line if line.strip() else line for line in rest]
    return "\n".join([pad + lines[0].lstrip(), *rest])


def _extract_last_code_block(response: str) -> str:
    response = response.strip()
    blocks = re.findall(r"```python\s*\n(.*?)```", response, re.DOTALL)
    if blocks:
        return blocks[-1].strip()
    blocks = re.findall(r"```\s*\n(.*?)```", response, re.DOTALL)
    if blocks:
        return blocks[-1].strip()
    lines = response.split("\n")
    code_lines = []
    in_code = False
    for line in lines:
        if not in_code and (
            line.startswith("def ")
            or line.startswith("class ")
            or line.startswith("import ")
            or line.startswith("from ")
            or line.startswith("#")
        ):
            in_code = True
        if in_code:
            code_lines.append(line)
    return "\n".join(code_lines) if code_lines else response


def extract_humaneval_code(response: str, item: dict) -> str:
    code = _extract_last_code_block(response)
    imports = _get_imports(item["prompt"])
    if "def " in code and imports:
        if not any(line.strip().startswith(("import ", "from ")) for line in code.split("\n")):
            return imports + "\n\n" + code
    if "def " not in code:
        return item["prompt"] + _body_under(item["prompt"], code)
    return code


def execute_with_tests(code: str, test_code: str, entry_point: str) -> tuple[bool, str]:
    script = f"{code}\n\n{test_code}\n\ncheck({entry_point})\n"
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


def load_humaneval() -> list[dict]:
    items = []
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                it = json.loads(line)
                items.append({
                    "id": it["task_id"],
                    "prompt": it["prompt"],
                    "test": it["test"],
                    "entry_point": it["entry_point"],
                })
    return items


def format_prompt(item: dict) -> str:
    return (
        "Complete the following Python function. "
        "Provide only the complete function implementation, no explanations.\n\n"
        f"{item['prompt']}"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="claude-opus-5.5")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--effort", default="")
    args = parser.parse_args()

    items = load_humaneval()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_model = re.sub(r"[^a-zA-Z0-9._-]+", "_", args.model).strip("_")
    suffix = f"__effort-{args.effort}" if args.effort else ""
    progress_path = RESULTS_DIR / f"{safe_model}{suffix}__humaneval_progress.jsonl"
    out_path = RESULTS_DIR / f"{safe_model}{suffix}__humaneval.json"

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
        f"[{args.model}] HUMANEVAL Full={len(items)} | Bereits fertig: {len(done_by_id)} | "
        f"Offen: {len(todo)} | Workers={args.workers}",
        flush=True,
    )

    lock = threading.Lock()
    t_start = time.perf_counter()

    def run_one(pos_item: tuple[int, dict]) -> dict:
        pos, item = pos_item
        res = call_kiro_offline_with_retry(args.model, format_prompt(item), args.effort)
        code = extract_humaneval_code(res["content"], item)
        ok, err = execute_with_tests(code, item["test"], item["entry_point"]) if code.strip() else (False, "Empty code")
        rec = {
            "pos": pos,
            "id": item["id"],
            "entry_point": item["entry_point"],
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
                    f"  [HUMANEVAL {n_done}/{len(items)}] acc={n_ok/n_done*100:.1f}% ({n_ok}/{n_done}) | "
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
        "benchmark": "HUMANEVAL",
        "sample_size": len(items),
        "dataset_total": len(items),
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
        f"\nFERTIG: {summary['model']} HUMANEVAL = {summary['accuracy']}% ({correct}/{total}) | "
        f"wall={wall_s}s | sum_e2e={sum_e2e_s}s | credits={total_credits}",
        flush=True,
    )
    print(f"Gespeichert: {out_path}", flush=True)


if __name__ == "__main__":
    main()
