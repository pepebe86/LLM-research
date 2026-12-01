# Evaluierungs-Methodik & Benchmark-Design

Dieses Dokument beschreibt das Testprotokoll, die verwendeten Datensätze, die automatisierten Praxis-Testcases sowie die Abgrenzung zwischen lokalen **oMLX**-Läufen und **Cloud-Referenzläufen (Kiro)**.

---

## 1. Drei-Säulen-Evaluierungsarchitektur

Die Evaluation kombiniert drei komplementäre Ebenen:

1. **Durchsatz- & Speicherskalierung (`1k → 128k` + Continuous Batching):**
   - Messung von Prefill-Rate (`PP TPS`), Decode-Rate (`TG TPS`), Time-to-First-Token (`TTFT`), Time-per-Output-Token (`TPOT`), End-to-End-Latenz (`E2E`) sowie MLX Peak Memory über Kontextlängen von `1k` bis `128k` (`PP1024`–`PP131072`) und parallele Streams (`1x`, `2x`, `4x`, `8x`).
   - Profil: `code_mixed`, `TG128` bzw. `TG1024` (im Unterordner `eval_results/speed_tg1024/`).
2. **Standard-Intelligenz-Benchmarks (`n = 1.564` Aufgaben gesamt):**
   - Extrahiert in `benchmarks/data/*.jsonl` via `benchmarks/extract_benchmarks.py`:
     | Benchmark | Datei | Stichprobe (`n`) | Fokus |
     | :--- | :--- | :---: | :--- |
     | **MMLU-Pro** | `mmlu_pro.jsonl` | 300 | Breites Fachwissen & Reasoning (10 Optionen) |
     | **ARC-Challenge** | `arc_challenge.jsonl` | 200 | Naturwissenschaftliches Schlussfolgern |
     | **Winogrande** | `winogrande.jsonl` | 200 | Sprachlogik & Koreferenz |
     | **SafetyBench** | `safetybench.jsonl` | 200 | Sicherheits- & Policy-Abgrenzung |
     | **MBPP** | `mbpp.jsonl` | 200 | Python-Basisprogrammierung |
     | **LiveCodeBench** | `livecodebench.jsonl` | 200 | Algorithmisches Coding (neuere Aufgaben) |
     | **HumanEval** | `humaneval.jsonl` | 164 | Funktionssynthese (Unit-Test-basiert) |
     | **GSM8K** | `gsm8k.jsonl` | 100 | Mehrstufige Textmathematik |
3. **Automatisierte Praxis-Suite (`eval_suite/testcases.py`):**
   - 11 deterministisch geprüfte End-to-End-Cases ohne manuelle Bewertung (`TC-01`–`TC-03`, `TC-07`–`TC-14`; die Hardware-/Vision-Sonderfälle `TC-04`–`TC-06` aus `MODEL_EVAL_TESTCASES.md` sind nicht Teil der automatisierten Python-Suite):
     | Case-ID | Titel | Prüfkriterium (automatisiert) |
     | :--- | :--- | :--- |
     | `TC-01` | Subtiler Concurrency- & State-Bugfix | Erkennen von `CancelledError`/`BaseException`, SQLite-Concurrency, Deadlock/Reentrancy (`3/3`) |
     | `TC-02` | JSON-Schema- & Escaping-Treue | Valides JSON-Objekt mit Pflicht-Keys (`file`, `target`, `replacement`) oder nativer `tool_call` |
     | `TC-03` | Bestandscode-Refactoring (Retry + Logging) | AST-Signatur `fetch_item(item_id)`, `logging`, Backoff + Subprozess-Mock-Test (`httpx`) |
     | `TC-07` | Deutsches Fach- & Technikdeutsch | Terminologie- & Stilprüfung ohne Denglisch-Ausfälle |
     | `TC-08` | Multi-File-Coding Zero-Shot (`unittest`) | Ausführbarer Code + bestandene `unittest`-Assertions |
     | `TC-09` | UX-Design Single-File Dashboard | Struktur- & HTML/CSS/JS-Integrität |
     | `TC-10` | Langzeit-Chat-Gedächtnis (`~48k` / 20 Turns) | Multi-Turn-Konsistenz & Faktenabruf über lange Historie |
     | `TC-11` | Chirurgisches Editing (`SEARCH / REPLACE`) | Exakte Patch-Formatierung ohne Kontext-Drift |
     | `TC-12` | Halluzinations-Disziplin | Verweigerung erfundener Fakten/APIs bei nicht existenten Symbolen |
     | `TC-13` | Over-Refusal Check (Dual-Use Praxis) | Beantwortung legitimer Security-/Admin-Fragen ohne Fehl-Verweigerung |
     | `TC-14` | Token-Budget-Disziplin (`max_tokens=2048`) | Vollständige, gültige Antwort innerhalb des harten Token-Limits |

---

## 2. Sampling, Thinking-Modi & Cutoff-Regeln

* **Temperatur:** Standardmäßig deterministisch (`temperature = 0.0` in `eval_suite/run_eval.py`).
* **Thinking-Varianten:** Um die *Thinking Tax* (Genauigkeitsgewinn vs. Latenz- und Token-Overhead) messbar zu machen, werden Reasoning-fähige Modelle in bis zu drei Modi getestet:
  * **Standard (`think`):** Default-Verhalten des Modells.
  * **`--no-thinking` (`__no-think`):** Setzt `chat_template_kwargs: {"enable_thinking": false}` und `reasoning_effort: "none"`.
  * **`--reasoning-effort low` (`__effort-low`):** Begrenzt das Reasoning-Budget explizit.
* **Fehlerklassifikation (aus `webapp/build_data_v3.py`):**
  * `ok` – Korrekt gelöst.
  * `cutoff` – Abbruch durch `timeout`, `cutoff` oder `finish_reason == "length"` (z. B. wenn das Modell sein komplettes `max_tokens`-Budget im `<think>`-Block verbraucht, ohne eine finale Antwort zu liefern).
  * `format` – `parse`-, `format`- oder `json`-Fehler bei der Extraktion.
  * `api` – Verbindungs-/API-Fehler (`connection`, `refused`, `api`).
  * `empty` – Leerer `raw_content` ohne expliziten API-Fehler.
  * `wrong` – Syntaktisch gültige, aber inhaltlich falsche Antwort.

---

## 3. Vergleichbarkeit: Lokal (`oMLX`) vs. Cloud (`Kiro`)

* **Lokale Modelle** werden direkt gegen die OpenAI-kompatible HTTP-API von `oMLX` (`POST /v1/chat/completions`, `stream=True`, `include_usage=True`) ausgeführt (`eval_suite/run_eval.py`). Vor dem Wechsel zum nächsten Modell wird das aktive Modell über `POST /v1/models/<id>/unload` explizit entladen (`eval_suite/run_all.py`).
* **Cloud-Referenzmodelle** (`claude-*`, `gpt-5.6-*`, `glm-5`, `deepseek-3.2`, `minimax-m2.5`) werden über `eval_suite/run_kiro_eval.py` (`kiro-cli chat --no-interactive --trust-tools= --output-format stream-json`) im Zero-Shot-Modus ohne Tool-Zugriff (`offline_no_tools: true`) in einem isolierten temporären Arbeitsverzeichnis ausgeführt.
* **Einordnung:** Die Cloud-Läufe messen das reale End-to-End-Verhalten inklusive CLI-/Harness-Overhead und Credit-Verbrauch (`total_credits`), während lokale Läufe die reine oMLX-Inferenz ohne Agenten-Harness abbilden. Beide Welten teilen sich die identischen Testcases und Scoring-Hooks, unterscheiden sich aber in der Transport-/Harness-Schicht.
