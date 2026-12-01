#!/usr/bin/env python3
"""
Praxis-Eval-Runner gegen die lokale oMLX-API (http://localhost:8000/v1).
Speichert Ergebnisse strikt getrennt pro Modell-ID in eval_results/<model_id>.json.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from testcases import TESTCASES

DEFAULT_BASE_URL = os.getenv("OMLX_BASE", "http://localhost:8000")
DEFAULT_API_KEY = os.getenv("OMLX_KEY", "5201")
RESULTS_DIR = Path(__file__).resolve().parent.parent / "eval_results"


def _safe_filename(model_id: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", model_id).strip("_")


def _split_think(raw: str) -> tuple[str, str]:
    m = re.search(r"<think>(.*?)</think>(.*)", raw, flags=re.DOTALL)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return "", raw.strip()


def call_omlx_stream(
    base_url: str,
    api_key: str,
    model: str,
    messages: list[dict],
    max_tokens: int,
    temperature: float = 0.0,
    reasoning_effort: str = "",
    no_thinking: bool = False,
    enable_thinking: bool = False,
) -> dict:
    url = f"{base_url.rstrip('/')}/v1/chat/completions"
    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    if no_thinking:
        payload["chat_template_kwargs"] = {"enable_thinking": False}
        payload["reasoning_effort"] = "none"
    elif enable_thinking:
        payload["chat_template_kwargs"] = {"enable_thinking": True}
    elif reasoning_effort:
        payload["reasoning_effort"] = reasoning_effort
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    t0 = time.perf_counter()
    first_tok_t = None
    chunks: list[str] = []
    reasoning_chunks: list[str] = []
    finish_reason = ""
    usage: dict = {}

    with urllib.request.urlopen(req, timeout=600) as resp:
        for raw_line in resp:
            line = raw_line.decode("utf-8", errors="replace").strip()
            if not line.startswith("data:"):
                continue
            data_str = line[5:].strip()
            if data_str == "[DONE]":
                break
            obj = json.loads(data_str)
            if obj.get("usage"):
                usage = obj["usage"]
            choices = obj.get("choices") or []
            if not choices:
                continue
            ch = choices[0]
            if ch.get("finish_reason"):
                finish_reason = ch["finish_reason"]
            delta = ch.get("delta") or {}
            rc = delta.get("reasoning_content") or delta.get("reasoning") or ""
            cc = delta.get("content") or ""
            if (rc or cc) and first_tok_t is None:
                first_tok_t = time.perf_counter()
            if rc:
                reasoning_chunks.append(rc)
            if cc:
                chunks.append(cc)

    t_end = time.perf_counter()
    ttft_s = (first_tok_t - t0) if first_tok_t else (t_end - t0)
    e2e_s = t_end - t0
    gen_s = max(0.001, t_end - (first_tok_t or t0))

    raw_content = "".join(chunks)
    inline_think, clean_content = _split_think(raw_content)
    reasoning_text = "".join(reasoning_chunks) or inline_think

    comp_tokens = usage.get("completion_tokens") or max(1, len((reasoning_text + clean_content).split()))
    tg_tps = comp_tokens / gen_s

    return {
        "content": clean_content,
        "reasoning": reasoning_text,
        "finish_reason": finish_reason,
        "usage": usage,
        "ttft_s": round(ttft_s, 3),
        "e2e_s": round(e2e_s, 3),
        "tg_tps_est": round(tg_tps, 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run praxis eval suite per model against oMLX")
    parser.add_argument("--model", required=True, help="Exakte oMLX Model-ID")
    parser.add_argument("--cases", default="", help="Komma-getrennte Liste (z. B. TC-01,TC-08); leer = alle")
    parser.add_argument("--reasoning-effort", default="", help="Optionaler reasoning_effort (z. B. low, medium, high, xhigh)")
    parser.add_argument("--no-thinking", action="store_true", help="Deaktiviert Thinking explizit (enable_thinking=false, reasoning_effort=none)")
    parser.add_argument("--thinking", action="store_true", help="Aktiviert Thinking explizit (enable_thinking=true)")
    parser.add_argument("--only-cutoffs", action="store_true", help="Nur Cutoff-Cases aus Basis-JSON wiederholen und Rest übernehmen")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--api-key", default=DEFAULT_API_KEY)
    args = parser.parse_args()

    selected = [c.strip() for c in args.cases.split(",") if c.strip()] or list(TESTCASES.keys())
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    base_file = RESULTS_DIR / f"{_safe_filename(args.model)}.json"
    suffix = "__no-think" if args.no_thinking else (f"__effort-{_safe_filename(args.reasoning_effort)}" if args.reasoning_effort else "")
    out_file = RESULTS_DIR / f"{_safe_filename(args.model)}{suffix}.json"
    display_model = f"{args.model} (no-think)" if args.no_thinking else (f"{args.model} (effort={args.reasoning_effort})" if args.reasoning_effort else args.model)

    record = {
        "model": display_model,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "base_url": args.base_url,
        "results": {},
    }
    if out_file.exists():
        record = json.loads(out_file.read_text(encoding="utf-8"))
        record["updated_at"] = datetime.now(timezone.utc).isoformat()
    elif args.only_cutoffs and base_file.exists():
        base_rec = json.loads(base_file.read_text(encoding="utf-8"))
        record["results"] = dict(base_rec.get("results", {}))

    if args.only_cutoffs:
        src = record["results"] or (json.loads(base_file.read_text(encoding="utf-8")).get("results", {}) if base_file.exists() else {})
        selected = [cid for cid, r in src.items() if not r.get("passed") and r.get("finish_reason") == "length"]
        if not selected:
            print(f"[{args.model}] Keine Cutoffs gefunden, nichts zu tun.")
            return
        print(f"[{args.model}] Wiederhole nur Cutoffs ({len(selected)}): {selected}", flush=True)

    for cid in selected:
        tc = TESTCASES[cid]
        print(f"[{args.model}] Running {cid}: {tc.title} ...", flush=True)
        messages = tc.multi_turn_builder() if tc.multi_turn_builder else [{"role": "user", "content": tc.prompt}]
        try:
            res = call_omlx_stream(
                args.base_url,
                args.api_key,
                args.model,
                messages,
                tc.max_tokens,
                reasoning_effort=args.reasoning_effort,
                no_thinking=args.no_thinking,
                enable_thinking=args.thinking,
            )
            ev = tc.evaluator(res["content"], res)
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
                "reasoning_chars": len(res["reasoning"]),
                "mode": "no-think" if args.no_thinking else (f"effort={args.reasoning_effort}" if args.reasoning_effort else ""),
            }
            print(f"  -> {ev.score} ({ev.details}) | TTFT={res['ttft_s']}s | E2E={res['e2e_s']}s | ~{res['tg_tps_est']} tok/s")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            record["results"][cid] = {"title": tc.title, "passed": False, "score": "error", "details": str(exc)}
            print(f"  -> ERROR: {exc}")

        out_file.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Saved model results to: {out_file}")


if __name__ == "__main__":
    main()
