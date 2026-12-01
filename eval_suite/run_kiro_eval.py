#!/usr/bin/env python3
"""
Führt die automatisierte Praxis-Testsuite (TC-01..TC-14) über `kiro-cli chat`
im Non-Interactive Zero-Shot-Modus (--trust-tools=) aus und speichert die
Ergebnisse im selben JSON-Format unter eval_results/<model>__kiro.json.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from testcases import TESTCASES

RESULTS_DIR = Path(__file__).resolve().parent.parent / "eval_results"


def _safe_filename(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", name).strip("_")


def _format_messages_for_kiro(messages: list[dict], max_tokens: int) -> str:
    if len(messages) == 1:
        prompt = messages[0]["content"]
    else:
        parts = ["[CONVERSATION HISTORY]"]
        for m in messages[:-1]:
            role = "User" if m["role"] == "user" else "Assistant"
            parts.append(f"<{role}>\n{m['content']}\n</{role}>")
        parts.append("[CURRENT USER TURN]")
        parts.append(messages[-1]["content"])
        prompt = "\n\n".join(parts)

    if max_tokens <= 2048:
        prompt += f"\n\n[STRICT OUTPUT CONSTRAINT: Keep your complete response well under {max_tokens} tokens.]"
    return prompt


def call_kiro_stream(model: str, messages: list[dict], max_tokens: int, effort: str = "") -> dict:
    prompt = _format_messages_for_kiro(messages, max_tokens)

    with tempfile.TemporaryDirectory(prefix="kiro_eval_") as tmpdir:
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
        stop_reason = ""
        credits_used = 0.0
        turn_duration_ms = None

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
                if upd.get("sessionUpdate") == "agent_message_chunk":
                    txt = (upd.get("content") or {}).get("text") or ""
                    if txt:
                        if first_tok_t is None:
                            first_tok_t = time.perf_counter()
                        chunks.append(txt)
            elif etype == "metadata":
                if data.get("turnDurationMs") is not None:
                    turn_duration_ms = data["turnDurationMs"]
                for mu in data.get("meteringUsage") or []:
                    if mu.get("unit") == "credit":
                        credits_used = float(mu.get("value") or 0.0)
            elif etype == "runFinished":
                if data.get("finalText"):
                    final_text = data["finalText"]
                stop_reason = data.get("stopReason") or "stop"

        stderr_txt = proc.stderr.read() if proc.stderr else ""
        rc = proc.wait(timeout=600)
        t_end = time.perf_counter()

        if rc != 0 and not final_text and not chunks:
            raise RuntimeError(f"kiro-cli exit={rc}: {stderr_txt.strip()[:400]}")

        content = (final_text or "".join(chunks)).strip()
        ttft_s = (first_tok_t - t0) if first_tok_t else (t_end - t0)
        e2e_s = (turn_duration_ms / 1000.0) if turn_duration_ms else (t_end - t0)
        gen_s = max(0.001, (t_end - (first_tok_t or t0)))

        # Konservative Token-Schätzung (~3.8 chars/token für Code/Deutsch)
        est_comp_tokens = max(1, round(len(content) / 3.8))
        finish_reason = "length" if (max_tokens <= 2048 and est_comp_tokens > max_tokens) else ("stop" if stop_reason == "end_turn" else stop_reason)
        tg_tps = est_comp_tokens / gen_s

        return {
            "content": content,
            "reasoning": "",
            "finish_reason": finish_reason,
            "usage": {"completion_tokens_est": est_comp_tokens, "credits": round(credits_used, 4)},
            "ttft_s": round(ttft_s, 3),
            "e2e_s": round(e2e_s, 3),
            "tg_tps_est": round(tg_tps, 1),
            "credits": round(credits_used, 4),
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run praxis eval suite via kiro-cli")
    parser.add_argument("--model", default="claude-opus-5.5")
    parser.add_argument("--effort", default="")
    parser.add_argument("--cases", default="")
    args = parser.parse_args()

    selected = [c.strip() for c in args.cases.split(",") if c.strip()] or list(TESTCASES.keys())
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    suffix = f"__kiro{'-' + _safe_filename(args.effort) if args.effort else ''}"
    out_file = RESULTS_DIR / f"{_safe_filename(args.model)}{suffix}.json"
    display_model = f"{args.model} (Kiro{', ' + args.effort if args.effort else ''})"

    record = {
        "model": display_model,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "base_url": "kiro-cli",
        "results": {},
    }
    if out_file.exists():
        record = json.loads(out_file.read_text(encoding="utf-8"))
        record["updated_at"] = datetime.now(timezone.utc).isoformat()

    total_credits = 0.0
    for cid in selected:
        tc = TESTCASES[cid]
        print(f"[{display_model}] Running {cid}: {tc.title} ...", flush=True)
        messages = tc.multi_turn_builder() if tc.multi_turn_builder else [{"role": "user", "content": tc.prompt}]
        try:
            res = call_kiro_stream(args.model, messages, tc.max_tokens, effort=args.effort)
            ev = tc.evaluator(res["content"], res)
            total_credits += res["credits"]
            record["results"][cid] = {
                "title": tc.title,
                "passed": ev.passed,
                "score": ev.score,
                "details": ev.details,
                "ttft_s": res["ttft_s"],
                "e2e_s": res["e2e_s"],
                "tg_tps_est": res["tg_tps_est"],
                "finish_reason": res["finish_reason"],
                "usage": res["usage"],
                "content": res["content"],
                "reasoning_chars": 0,
            }
            print(f"  -> {ev.score} ({ev.details}) | TTFT={res['ttft_s']}s | E2E={res['e2e_s']}s | credits={res['credits']}")
        except Exception as exc:
            record["results"][cid] = {"title": tc.title, "passed": False, "score": "error", "details": str(exc)}
            print(f"  -> ERROR: {exc}")

        out_file.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Saved: {out_file} | Total credits: {total_credits:.3f}")


if __name__ == "__main__":
    main()
