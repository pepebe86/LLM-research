# Apple Silicon LLM Evaluation (`oMLX` vs. Cloud Reference)

Systematic, reproducible evaluation of **19 local open-weights LLMs (`oMLX`)** on Apple Silicon (`Mac Studio M5 Max, 128 GB`) compared directly against **9 cloud frontier reference models** (`Anthropic`, `OpenAI`, `Z.ai`, `DeepSeek`, `MiniMax`, `Moonshot AI` via `kiro-cli`).

This repository contains:
- the **interactive bilingual evaluation report (DE / EN)** at [`webapp/site/index.html`](webapp/site/index.html) (runs directly in any browser via `file://` or GitHub Pages — no web server required),
- the complete raw datasets (`eval_results/`, `150` speed runs, `64` benchmark runs / `12,512` individual items, `46` practice runs / `506` cases),
- the automated test suite (`eval_suite/`),
- the zero-dependency Python CLI tool [`tools/analyze.py`](tools/analyze.py) including **SQLite** (`exports/eval.db`) and **CSV** export, plus [`tools/build_single_html.py`](tools/build_single_html.py) to bundle a standalone single-file HTML report.

---

## 1. Evaluation Scope at a Glance

| Pillar | Scope | Details |
| :--- | :--- | :--- |
| **Speed & Scaling** | `1k → 128k` context + `1x–8x` batching | `PP TPS`, `TG TPS`, `TTFT`, `TPOT`, `E2E`, `Peak MLX RAM` & GPU utilization (`code_mixed`, `19` local models) |
| **Standard Benchmarks** | `8` benchmarks (`n = 1,564` tasks) | `MMLU-Pro` (300), `ARC-Challenge` (200), `Winogrande` (200), `SafetyBench` (200), `MBPP` (200), `LiveCodeBench` (200), `HumanEval` (164), `GSM8K` (100) |
| **Practice Suite** | `11` automated tasks (`TC-01`–`TC-03`, `TC-07`–`TC-14`) | Concurrency bugfix, JSON schema, refactoring, technical German, multi-file coding, UX dashboard, long-context chat (`~48k`), surgical editing (`SEARCH/REPLACE`), hallucination & over-refusal checks, token budget (`max_tokens=2048`) |
| **Thinking Tax** | `think` vs. `no-think` vs. `effort=low/none` | Direct measurement of accuracy gains against latency overhead, endless loops, and token cutoffs |

---

## 2. Key Findings

* **Strongest Cloud LLM:** `Claude Opus 5.5` (`94.2%` avg across 8 benchmarks, `27/27` on the practice suite, `0` cutoffs; ~`137` credits across all 8 benchmarks).
* **Best Price/Performance (Cloud):** `Claude Haiku 5.5` (`91.4%` avg, `94.5%` LiveCodeBench, `25/27` practice at just `~6.9` Kiro credits total).
* **Highest Local Intelligence (≤ 32k Context):** `Gemma 4 31B` (`94.3%` avg in Think mode, `95.0%` LiveCodeBench, `26/27` practice on ~21 GB base RAM — slows down sharply at 64k–128k to `15.1 tok/s`; for long context, the MoE `Gemma 4 26B-A4B` at `92.9%` avg is much faster).
* **Strongest Local Heavyweight (128 GB):** `Qwen 3.8 Flash Next` with `effort=low` (`93.3%` avg, `27/27` practice, `45.6s` TTFT and `67.5 tok/s` decode @ `128k` on ~`73–79 GB` RAM).
* **Best Local All-Rounder (32 GB Sweet Spot):** `Qwen 3.6 35B-A3B` (`90.7%` avg, `111.3 tok/s` @ `128k`, `374 tok/s` @ `8x` batch) and its architectural twin `Ornith 1.5 35B-A3B` (`25/27` practice).
* **Best LLM under 16 GB RAM:** `Gemma 4 12B` (`91.1%` avg, `8.4–15.8 GB` RAM); for lower latency on `16 GB` system RAM, `GPT-OSS 20B` (`11.3–14.6 GB`).
* **Practice Surprise (`No-Think`):** `Inkling 2 Mini` achieves `27/27 (100%)` on the practice suite in `No-Think` mode using `18.2–23.7 GB` RAM and `89.5 tok/s` @ `128k`.
* **Best Batch & KV Scaler (64 GB+):** `Nemotron 3.5 Bolt 74B-A9B` (`3.81×` continuous batching speedup to `230.6 tok/s` @ `8x` with only `+3.89 GB` KV cache growth up to `128k`).

---

## 3. Quick Start: View the Report & Analyze Data

### Interactive Evaluation Report (No Server Required)
Open [`webapp/site/index.html`](webapp/site/index.html) directly in your browser (`file://`) or enable **GitHub Pages** on the repository root (the root [`index.html`](index.html) redirects automatically). Use the toggle in the sidebar footer to switch between **DE** and **EN** as well as **Light/Dark** mode at any time.

To bundle a single self-contained offline HTML file (e.g., for GitHub Releases):
```bash
python3 tools/build_single_html.py --out dist/llm-benchmark-report.html
```

### CLI Analysis (Python ≥ 3.10, Zero-Dependency)
```bash
# 1. Filter standard benchmarks & export as Markdown / CSV
python3 tools/analyze.py summary --bench livecodebench --format md
python3 tools/analyze.py summary --format csv > summary.csv

# 2. Compare Practice Suite (TC-01..TC-14)
python3 tools/analyze.py praxis

# 3. Inspect Thinking Tax (think vs. no-think / effort-low)
python3 tools/analyze.py thinking-tax

# 4. 128k speed sweeps & continuous batching
python3 tools/analyze.py speed --type single --pp 131072
python3 tools/analyze.py speed --type batch

# 5. Export the full dataset to an SQLite database
python3 tools/analyze.py export-sqlite --out exports/eval.db

# 6. Compare your own result JSON against the baseline
python3 tools/analyze.py compare path/to/your_result.json
```

---

## 4. Technical Documentation & Reproducibility

* [Methodology & Benchmark Design](docs/METHODOLOGY.md) – Sample sizes, sampling (`temperature = 0.0`), error classification (`ok`, `cutoff`, `format`, `api`, `empty`, `wrong`), and local vs. cloud framing.
* [Hardware & Runtime Environment](docs/ENVIRONMENT.md) – Mac Studio M5 Max (`18c/40c`, `128 GB`), `iogpu.wired_limit_mb=114688`, `oMLX` setup, and quantization tags (`oQ4e-mtp`, `MXFP4-Q8`, `MLX-4bit`).
* [Data Schema & Reproducing](docs/DATA_SCHEMA_AND_REPRODUCING.md) – JSON schemas in `eval_results/` and CLI commands to reproduce the suite.

---

## 5. Repository Structure

```text
├── index.html                  # GitHub Pages redirect to webapp/site/index.html
├── docs/                       # Methodology, environment, data schema & reproduction
├── benchmarks/                 # Extracted .jsonl datasets + extract_benchmarks.py
├── eval_suite/                 # Automated runners (oMLX & kiro-cli) + testcases.py
├── eval_results/               # Raw JSON results + speed_tg1024/
├── exports/eval.db             # Pre-built SQLite database
├── tools/
│   ├── analyze.py              # Zero-dependency CLI analysis tool (Table/MD/CSV/JSON/SQLite)
│   └── build_single_html.py    # Bundler for a single offline HTML report
└── webapp/
    ├── data.js                 # Consolidated benchmark data for the web report
    └── site/                   # Bilingual (DE/EN) 7-page interactive web report
```

---

## License

* Code (`eval_suite/`, `tools/`, `webapp/`): `MIT`
* Benchmark datasets under `benchmarks/data/`: subject to the respective licenses of the original benchmarks (`MMLU-Pro`, `ARC-Challenge`, `Winogrande`, `GSM8K`, `HumanEval`, `MBPP`, `LiveCodeBench`, `SafetyBench`).
