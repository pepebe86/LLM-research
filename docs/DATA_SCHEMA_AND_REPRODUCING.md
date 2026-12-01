# Datenformate & Reproduzierbarkeit

Dieses Dokument beschreibt die Struktur der Ergebnisdateien in `eval_results/` sowie die Befehle zur Reproduktion und Aggregation der Benchmarks.

---

## 1. Ergebnisformate in `eval_results/`

### A. Praxis-Suite (`eval_results/<model_id>.json` & `*__kiro.json`)
Enthält die Ergebnisse der automatisierten Praxis-Testcases (`TC-01`–`TC-14`):
```json
{
  "model": "Qwen3.6-35B-A3B-oQ4e-mtp",
  "updated_at": "2026-11-25T12:59:56.498593+00:00",
  "base_url": "http://localhost:8000",
  "results": {
    "TC-01": {
      "title": "Subtiler Concurrency- & State-Bugfix",
      "passed": true,
      "score": "3/3",
      "details": "...",
      "ttft_s": 0.42,
      "e2e_s": 3.18,
      "tg_tps_est": 185.4,
      "finish_reason": "stop",
      "usage": { "prompt_tokens": 310, "completion_tokens": 420 },
      "content": "...",
      "reasoning_chars": 1240,
      "mode": "think"
    }
  }
}
```

### B. Standard-Benchmarks (`eval_results/<model>__<bench>[__<variant>].json`)
Enthält Item-genaue Ergebnisse für `mmlu_pro`, `arc_challenge`, `winogrande`, `gsm8k`, `humaneval`, `mbpp`, `livecodebench` und `safetybench`:
```json
{
  "model": "glm-5 (Kiro)",
  "benchmark": "GSM8K",
  "sample_size": 100,
  "dataset_total": 1319,
  "accuracy": 97.0,
  "correct": 97,
  "total": 100,
  "sum_e2e_s": 650.12,
  "wall_s": 216.19,
  "total_credits": 14.245,
  "updated_at": "2026-11-27T20:44:40.074122+00:00",
  "offline_no_tools": true,
  "results": [
    {
      "pos": 0,
      "id": "...",
      "gold": "...",
      "pred": "...",
      "correct": true,
      "e2e_s": 5.12,
      "credits": 0.14,
      "raw_content": "..."
    }
  ]
}
```
*Hinweis:* Dateien mit Suffix `*_progress.jsonl` sind Zwischenstände für unterbrochene Läufe (Resumability) und werden bei der Aggregation ignoriert.

### C. Speed- & Batching-Sweeps (`eval_results/speed_tg1024/<model_id>.json`)
Enthält rohe oMLX-Benchmark-Messreihen (`PP`/`TG`, `TTFT`, `TPOT`, `Peak Memory`, Systemmetriken):
```json
{
  "bench_id": "bench-50e36fbd5ed3",
  "status": "completed",
  "context_profile": "code_mixed",
  "results": [
    {
      "test_type": "...",
      "pp": 1024,
      "tg": 1024,
      "ttft_ms": 290.0,
      "tpot_ms": 5.1,
      "gen_tps": 196.0,
      "processing_tps": 3530.0,
      "e2e_latency_s": 5.51,
      "total_throughput": 360.0,
      "peak_memory_bytes": 24330000000,
      "prompt_tokens": 1024,
      "completion_tokens": 1024,
      "cached_tokens": 0,
      "system_metrics": {}
    }
  ]
}
```

---

## 2. Reproduktion & Datenaggregation

### Praxis-Eval für ein einzelnes lokales Modell ausführen
```bash
export OMLX_BASE="http://localhost:8000"
export OMLX_KEY="<dein-api-key>"

# Standardlauf (alle 11 automatisierten Testcases)
python3 eval_suite/run_eval.py --model "Qwen3.6-35B-A3B-oQ4e-mtp"

# Ohne Thinking / mit reduziertem Reasoning-Budget
python3 eval_suite/run_eval.py --model "Qwen3.6-35B-A3B-oQ4e-mtp" --no-thinking
python3 eval_suite/run_eval.py --model "gpt-oss-120b-MXFP4-Q8" --reasoning-effort low

# Nur fehlgeschlagene Cutoff-Cases wiederholen
python3 eval_suite/run_eval.py --model "Qwen3.6-35B-A3B-oQ4e-mtp" --only-cutoffs
```

### Alle in oMLX geladenen/verfügbaren Modelle sequentiell testen
```bash
# Dry-Run zur Kontrolle der erkannten Modelle
python3 eval_suite/run_all.py --dry-run

# Vollständiger Durchlauf inkl. automatischem Model-Unload & Report
python3 eval_suite/run_all.py --skip-existing
```

### Cloud-Referenzlauf via `kiro-cli`
```bash
python3 eval_suite/run_kiro_eval.py --model "claude-sonnet-5.5"
```

### Reports & Dashboard-Daten neu generieren
```bash
# Markdown-Vergleichstabelle (eval_results/PRAXIS_EVAL_VERGLEICH.md)
python3 eval_suite/report.py

# Aggregiertes Dashboard-Dataset (webapp/bbench_data.js)
python3 webapp/build_data_v3.py
```

---

## 3. CLI-Auswertungstool (`tools/analyze.py`)

Zum direkten Einlesen, Filtern und Exportieren aller Ergebnisdateien aus `eval_results/` (ohne externe Python-Abhängigkeiten):

```bash
# Standard-Benchmarks (table | md | csv | json)
python3 tools/analyze.py summary --bench livecodebench --format md

# Praxis-Suite (TC-01..TC-14) über alle Modelle & Varianten
python3 tools/analyze.py praxis

# Thinking-Tax-Analyse (think vs. no-think / effort-low)
python3 tools/analyze.py thinking-tax

# Speed- & Batching-Sweeps aus eval_results/speed_tg1024/
python3 tools/analyze.py speed --type single --pp 131072
python3 tools/analyze.py speed --type batch

# Eigene Ergebnis-JSON gegen die gespeicherten Baseline-Läufe vergleichen
python3 tools/analyze.py compare eval_results/glm-5__gsm8k.json

# Gesamten Datenbestand in eine SQLite-Datenbank exportieren (bench_runs, bench_items, praxis_runs, praxis_cases, speed_runs)
python3 tools/analyze.py export-sqlite --out exports/eval.db
```
