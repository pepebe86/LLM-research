# Apple Silicon LLM Evaluation (`oMLX` vs. Cloud Reference)

Systematische, reproduzierbare Evaluierung von **19 lokalen Open-Weights-LLMs (`oMLX`)** auf Apple Silicon (`Mac Studio M5 Max, 128 GB`) im direkten Vergleich zu **9 Cloud-Referenzmodellen** (`Anthropic`, `OpenAI`, `Z.ai`, `DeepSeek`, `MiniMax`, `Moonshot AI` via `kiro-cli`).

Dieses Repository enthält:
- den **interaktiven zweisprachigen Ergebnisbericht (DE / EN)** unter [`webapp/site/index.html`](webapp/site/index.html) (läuft direkt im Browser über `file://` oder GitHub Pages – kein Server nötig),
- die vollständigen Rohdaten (`eval_results/`, `150` Speed-Runs, `64` Benchmark-Runs / `12.512` Einzelaufgaben, `46` Praxis-Runs / `506` Cases),
- die automatisierte Testsuite (`eval_suite/`),
- das zero-dependency Python-CLI-Tool [`tools/analyze.py`](tools/analyze.py) inkl. **SQLite-** (`exports/eval.db`) und **CSV-Export** sowie [`tools/build_single_html.py`](tools/build_single_html.py) für ein einzelnes Offline-HTML-Release-Artefakt.

---

## 1. Testumfang auf einen Blick

| Säule | Umfang | Details |
| :--- | :--- | :--- |
| **Speed & Scaling** | `1k → 128k` Kontext + `1x–8x` Batching | `PP TPS`, `TG TPS`, `TTFT`, `TPOT`, `E2E`, `Peak MLX RAM` & GPU-Auslastung (`code_mixed`, `19` lokale Modelle) |
| **Standard-Benchmarks** | `8` Benchmarks (`n = 1.564` Aufgaben) | `MMLU-Pro` (300), `ARC-Challenge` (200), `Winogrande` (200), `SafetyBench` (200), `MBPP` (200), `LiveCodeBench` (200), `HumanEval` (164), `GSM8K` (100) |
| **Praxis-Suite** | `11` automatisierte Cases (`TC-01`–`TC-03`, `TC-07`–`TC-14`) | Concurrency-Bugfix, JSON-Schema, Refactoring, Fachdeutsch, Multi-File-Coding, UX-Dashboard, Langzeit-Chat (`~48k`), Chirurgisches Editing (`SEARCH/REPLACE`), Halluzinations- & Over-Refusal-Checks, Token-Budget (`max_tokens=2048`) |
| **Thinking-Tax** | `think` vs. `no-think` vs. `effort=low/none` | Direkte Messung von Accuracy-Gewinn gegen Latenz-Overhead, Endlos-Loops und Token-Cutoffs |

---

## 2. Zentrale Erkenntnisse

* **Stärkstes Cloud-LLM:** `Claude Opus 5.5` (`94.2 % Ø` über 8 Benchmarks, `27/27` in der Praxis-Suite, `0` Cutoffs; ~`137` Credits für alle 8 Benchmarks).
* **Bestes Preis-/Leistungsverhältnis (Cloud):** `Claude Haiku 5.5` (`91.4 % Ø`, `94.5 %` LiveCodeBench, `25/27` Praxis bei nur `~6.9` Kiro-Credits gesamt).
* **Höchste lokale Intelligenz (≤ 32k Kontext):** `Gemma 4 31B` (`94.3 % Ø` im Think-Modus, `95.0 %` LiveCodeBench, `26/27` Praxis auf ~21 GB Basis-RAM – fällt ab 64k–128k auf `15.1 tok/s` ab; für Langkontext ist das MoE `Gemma 4 26B-A4B` mit `92.9 % Ø` deutlich schneller).
* **Stärkstes lokales Heavyweight (128 GB):** `Qwen 3.8 Flash Next` mit `effort=low` (`93.3 % Ø`, `27/27` Praxis, `45.6s` TTFT und `67.5 tok/s` Decode @ `128k` auf ~`73–79 GB` RAM).
* **Bester lokaler Allrounder (32 GB Sweetspot):** `Qwen 3.6 35B-A3B` (`90.7 % Ø`, `111.3 tok/s` @ `128k`, `374 tok/s` @ `8x`-Batch) bzw. Architektur-Zwilling `Ornith 1.5 35B-A3B` (`25/27` Praxis).
* **Bestes LLM unter 16 GB RAM:** `Gemma 4 12B` (`91.1 % Ø`, `8.4–15.8 GB` RAM); für niedrigere Latenz bei `16 GB` System-RAM `GPT-OSS 20B` (`11.3–14.6 GB`).
* **Praxis-Überraschung (`No-Think`):** `Inkling 2 Mini` erreicht im `No-Think`-Modus `27/27 (100 %)` in der Praxis-Suite bei `18.2–23.7 GB` RAM und `89.5 tok/s` @ `128k`.
* **Bester Batch- & KV-Scaler (64 GB+):** `Nemotron 3.5 Bolt 74B-A9B` (`3.81×` Continuous-Batching-Speedup auf `230.6 tok/s` @ `8x` bei nur `+3.89 GB` KV-Wachstum bis `128k`).

---

## 3. Schnellstart: Bericht öffnen & Daten auswerten

### Interaktiver Ergebnisbericht (kein Server nötig)
Öffne [`webapp/site/index.html`](webapp/site/index.html) direkt im Browser (`file://`) oder aktiviere **GitHub Pages** auf dem Repository-Root (die Root-[`index.html`](index.html) leitet automatisch weiter). Oben links im Seitenmenü lässt sich jederzeit zwischen **DE** und **EN** sowie **Hell/Dunkel** umschalten.

Um eine einzelne, autarke Offline-HTML-Datei (z. B. für GitHub Releases) zu erzeugen:
```bash
python3 tools/build_single_html.py --out dist/llm-benchmark-report.html
```

### CLI-Auswertung (Python ≥ 3.10, Zero-Dependency)
```bash
# 1. Standard-Benchmarks filtern & als Markdown / CSV ausgeben
python3 tools/analyze.py summary --bench livecodebench --format md
python3 tools/analyze.py summary --format csv > summary.csv

# 2. Praxis-Suite (TC-01..TC-14) vergleichen
python3 tools/analyze.py praxis

# 3. Thinking-Tax (think vs. no-think / effort-low)
python3 tools/analyze.py thinking-tax

# 4. 128k Speed-Sweeps & Continuous Batching
python3 tools/analyze.py speed --type single --pp 131072
python3 tools/analyze.py speed --type batch

# 5. Kompletten Datenbestand in eine SQLite-Datenbank exportieren
python3 tools/analyze.py export-sqlite --out exports/eval.db

# 6. Eigene Ergebnis-JSON gegen die Baseline vergleichen
python3 tools/analyze.py compare path/to/your_result.json
```

---

## 4. Technische Dokumentation & Reproduzierbarkeit

* [Methodik & Benchmark-Design](docs/METHODOLOGY.md) – Stichprobengrößen, Sampling (`temperature = 0.0`), Fehlerklassifikation (`ok`, `cutoff`, `format`, `api`, `empty`, `wrong`) und Einordnung Lokal vs. Cloud.
* [Hardware & Runtime-Umgebung](docs/ENVIRONMENT.md) – Mac Studio M5 Max (`18c/40c`, `128 GB`), `iogpu.wired_limit_mb=114688`, `oMLX`-Konfiguration, Quantisierungs-Tags (`oQ4e-mtp`, `MXFP4-Q8`, `MLX-4bit`).
* [Datenformate & Reproduktion](docs/DATA_SCHEMA_AND_REPRODUCING.md) – Schemas der JSON-Dateien in `eval_results/` und CLI-Kommandos zum Nachfahren der Suite.

---

## 5. Repository-Struktur

```text
├── index.html                  # GitHub-Pages-Redirect auf webapp/site/index.html
├── docs/                       # Methodik, Testumgebung, Datenformate & Reproduktion
├── benchmarks/                 # Extrahierte .jsonl-Datensätze + extract_benchmarks.py
├── eval_suite/                 # Automatisierte Runner (oMLX & kiro-cli) + testcases.py
├── eval_results/               # Rohdaten (JSON) + speed_tg1024/
├── exports/eval.db             # Fertig exportierte SQLite-Datenbank
├── tools/
│   ├── analyze.py              # Zero-Dependency CLI-Auswertungstool (Table/MD/CSV/JSON/SQLite)
│   └── build_single_html.py    # Bundler für eine einzelne Offline-HTML-Datei
└── webapp/
    ├── data.js                 # Konsolidierte Benchmark-Daten für den Web-Report
    └── site/                   # Zweisprachiger (DE/EN) 7-Seiten-Web-Report
```

---

## Lizenz

* Code (`eval_suite/`, `tools/`, `webapp/`): `MIT`
* Benchmark-Datensätze unter `benchmarks/data/`: unterliegen den jeweiligen Lizenzen der Original-Benchmarks (`MMLU-Pro`, `ARC-Challenge`, `Winogrande`, `GSM8K`, `HumanEval`, `MBPP`, `LiveCodeBench`, `SafetyBench`).
