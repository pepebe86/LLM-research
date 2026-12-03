# LinkedIn-Content-Serie: Apple Silicon (`oMLX`) vs. Cloud Frontier

Alle Beiträge basieren auf den verifizierten Rohdaten in [`eval_results/`](../eval_results/) und dem interaktiven Report unter [`webapp/site/index.html`](../webapp/site/index.html) (`https://github.com/pepebe86/LLM-research`).

---

## Teil 1: Taugen lokale LLMs etwas? (Frontier vs. Lokal)

**Grafiken (1–2):**
1. `dist/linkedin_charts/01_lokal_vs_cloud.svg` (Top-Modelle Lokal vs. Cloud: 8-Benchmark-Ø & Praxis-Suite)
2. Screenshot von `#compare` (Spiderdiagramm: `Claude Opus 5.5` vs. `Qwen 3.8 Flash Next` vs. `Gemma 4 31B`)

**Post-Text:**

> **Taugen lokale LLMs wirklich etwas – oder bleiben wir auf Claude, GPT & Co. aus der Cloud angewiesen?**
>
> Ich habe **19 lokale Open-Weights-Modelle (`oMLX`)** auf einem Mac Studio M5 Max (128 GB) gegen **9 Cloud-Modelle** (Claude 5.5, GPT-5.6, GLM-5, DeepSeek V3.2, MiniMax M2.5, Kimi K3) antreten lassen.
>
> Kein Marketing-Vergleich, sondern **1.564 Standard-Benchmark-Aufgaben**, **11 automatisierte Coding-/Agenten-Tasks** und **150 Speed-Sweeps bis 128k Kontext**.
>
> **Das Ergebnis hat mich selbst überrascht:**
>
> 🔹 **Bei reiner Intelligenz ist die Lücke geschlossen:**  
> `Gemma 4 31B` (lokal, ~21 GB Basis-RAM) erreicht **94.3 % Ø** über alle 8 Benchmarks – und liegt damit minimal vor `Claude Opus 5.5` (**94.2 % Ø**).
>
> 🔹 **Auch bei echten Agenten-Tasks gibt es 100 %-Parität:**  
> `Qwen 3.8 Flash Next` (lokal mit `effort=low`) und `Inkling 2 Mini` (`No-Think`) lösen genau wie `Claude Opus 5.5` volle **27/27 Punkte (100 %)** in der Praxis-Suite – ohne einen einzigen Cutoff.
>
> 🔹 **Wo die Cloud noch führt:**  
> `Claude Opus 5.5` liefert diese Qualität ohne Finetuning am Prompt-/Effort-Regler sofort und über alle Disziplinen hinweg konstant. Lokale Modelle brauchen die richtige Architektur (MoE statt Dense bei 128k) und das richtige Reasoning-Budget.
>
> **Mein Fazit:** Für 80–90 % des Coding- und Assistenz-Alltags braucht es heute keine Cloud-API mehr – teure Frontier-Modelle lohnen sich vor allem als gezielte Qualitäts-Eskalation.
>
> Alle Rohdaten, Auswertungs-CLI (`analyze.py` + SQLite-DB) und der zweisprachige Web-Report (DE/EN):  
> 👉 https://github.com/pepebe86/LLM-research
>
> ---
> **Nächster Teil der Serie:** *„Schön für einen 128-GB-Mac Studio – aber welches lokale LLM taugt auf einem ganz normalen Laptop mit 16 GB oder 32 GB RAM?“*
>
> `#LocalLLM #AppleSilicon #oMLX #AIEngineering #OpenWeights #Benchmarks`

---

## Teil 2: Was es für lokale LLMs braucht (Hardware, Server, Harness, Prompts & Kategorien)

**Grafiken (2er-Set):**
1. `dist/linkedin_charts/02a_local_llm_stack.png` (Der lokale LLM-Stack: 4 Layer + typische Praxis-Fallen)
2. `dist/linkedin_charts/02b_llm_categories.png` (4 LLM-Kategorien nach Einsatzzweck & Speicherklasse)

**Post-Text (2.525 Zeichen, unter dem 3.000-Zeichen-Limit):**

> **LLM-Chronicles #2:**  
> **Was es wirklich braucht, um lokale LLMs produktiv zu nutzen (Hardware, Server, Harness & Prompts)**
>
> Nach den Diskussionen zu Teil 1 ein wichtiger Realitätscheck:  
> Ob ein lokales LLM im Alltag trägt, entscheidet selten ein Benchmark-Prozentpunkt – sondern ob Stack und Einsatzkategorie zusammenpassen.
>
> Vier Bausteine entscheiden über Erfolg oder Frust:
>
> **1️⃣ Hardware: Speicher schlägt Rechenkraft**  
> Der Flaschenhals ist fast immer Unified Memory bzw. VRAM – für Modellgewichte plus wachsenden KV-Cache.  
> • 16 GB RAM: Einstieg für kompakte Modelle & klare Einzelaufgaben  
> • 32 GB RAM: Sweetspot für gute Allrounder im Alltag  
> • 64–128 GB RAM: Raum für große MoE-Modelle & parallele Workflows
>
> **2️⃣ Lokaler Server (`Ollama`, `LM Studio`, `vLLM`, `oMLX`):**  
> Die Runtime steuert Quantisierung, Speicherlimits, API-Kompatibilität (OpenAI/Anthropic) und verhindert Swap bei langem Kontext.
>
> **3️⃣ Der Harness (meistunterschätzter Hebel):**  
> IDE-Plugin, Coding-CLI oder Router-Gateway. Viele lokale Modelle scheitern nicht am Wissen, sondern an strikten Tool-Schemas, Patch-Formaten (`SEARCH/REPLACE`) oder fehlenden Token-/Thinking-Budgets. Ein toleranter Harness mit sauberer Validierung und Routing holt massiv mehr heraus.
>
> **4️⃣ Die Rolle der Prompts:**  
> Frontier-Modelle erraten vage Prompts. Lokale Modelle belohnen klare Struktur: eindeutige Rollen, feste Output-Schemas, Abbruchregeln („nicht raten“) und bewusste Steuerung von `think` vs. `no-think`.
>
> **Welche LLM-Kategorien sich daraus ergeben:**
>
> 🔹 **Kat. A · Triage, Routing & Datenschutz (`≤ 16 GB`)**  
> z. B. `Gemma 4 E4B`, `Gemma 4 12B`, `GPT-OSS 20B`  
> Klassifikation, Router-Gatekeeper, Zusammenfassungen & sensible Daten im eigenen Netz.
>
> 🔹 **Kat. B · Allrounder & Subagenten (`32 GB`)**  
> z. B. `Qwen 3.6 35B-A3B`, `Gemma 4 26B-A4B`, `Inkling 2 Mini`  
> Klar geschnittenes Coding, Refactoring, Tests, JSON-Extraktion & Dokumentenarbeit.
>
> 🔹 **Kat. C · Offline-Heavyweights (`64–128 GB`)**  
> z. B. `Qwen 3.8 Flash Next`, `Ornith 1.5 122B`  
> Anspruchsvolle lokale Codebases & tiefe Analysen ohne Cloud.
>
> 🔹 **Kat. D · Cloud-Frontier als Eskalation**  
> Offene Architektur-Fragen oder tiefe Multi-Step-Debugging-Ketten bleiben Domäne der Cloud-Spitze.
>
> **Fazit:** Lokale KI ersetzt nicht alles – ist mit passendem Harness, klaren Prompts und sauberer Kategorie-Wahl aber ein verlässlicher Baustein im Workflow.
>
> Rohdaten & Vergleiche:  
> 👉 https://github.com/pepebe86/LLM-research
>
> **Nächster Teil (`LLM-Chronicles #3`):** Cloud-KI – Faktor 20×–90× Preisunterschied und lokale TCO.
>
> `#LocalLLM #AIEngineering #Ollama #OpenWeights #PromptEngineering #LLM`

---

## Teil 3: Cloud-KI – Alles das Gleiche? (Preis vs. Leistung)

**Grafiken (1–2):**
1. `dist/linkedin_charts/03_cloud_economics.svg` (Credit-Verbrauch über 8 Benchmarks vs. Benchmark-Ø & Praxis-Score)
2. Optional: Screenshot von `#results` (Filter: `Nur Cloud (Kiro)`)

**Post-Text:**

> **Cloud-LLM ist gleich Cloud-LLM? Meine Messungen über 9 aktuelle Cloud-Modelle zeigen Preis- und Qualitätsunterschiede um Faktor 20× bis 90×.**
>
> Ich habe **Anthropic (Claude 5.5 Opus, Sonnet, Haiku)**, **OpenAI (GPT-5.6 Terra & Luna)**, **Moonshot AI (Kimi K3)**, **Z.ai (GLM-5)**, **DeepSeek (V3.2)** und **MiniMax (M2.5)** mit identischen Prompts über 8 Standard-Benchmarks (`1.564` Aufgaben) und 11 Engineering-Praxistests geschickt – inklusive Messung der verbrauchten Kiro-Credits.
>
> **Die 4 größten Überraschungen:**
>
> 🔹 **1. Die Effizienz-Sensation: `Claude Haiku 5.5`**  
> Erreicht **91.4 % Ø** über alle 8 Benchmarks (inkl. **94.5 %** in LiveCodeBench) und 9/11 Praxis-Cases (32/34 Punkte) – und verbraucht dafür **6.92 Credits gesamt**.  
> Zum Vergleich: `Claude Opus 5.5` liegt bei **94.2 % Ø** und 11/11 Praxis, kostet aber **137.39 Credits** (~20× so viel).
>
> 🔹 **2. Teurer bedeutet nicht automatisch zuverlässiger in der Praxis**  
> `GPT-5.6 Terra` kostet im Benchmark-Lauf **446.94 Credits** (über 3× teurer als Opus 5.5), erreicht aber in der Praxis-Suite nur **6/11 (76.5 %)** – u. a. wegen Over-Refusal (`TC-13`) und Formatfehlern beim `SEARCH/REPLACE`-Editing (`TC-11`). Das kleinere `GPT-5.6 Luna` ist mit **127.35 Credits** 3.5× günstiger und punktet in der Praxis sogar leicht besser (7/11).
>
> 🔹 **3. Starke Benchmarks, teurer Betrieb: `Kimi K3`**  
> Mit **92.1 % Ø** und **10/11 Praxis** in nur 3.8 Minuten gehört `Kimi K3` qualitativ zur Spitze – verursacht aber **628.1 Credits** Gesamtkosten (~90× teurer als Haiku 5.5).
>
> 🔹 **4. Die Budget-Alternativen haben klare Lücken**  
> `DeepSeek V3.2` (116 Credits) fällt auf **78.8 % Ø** und 7/11 Praxis zurück; `GLM-5` erreicht 9/11 Praxis bei 81.5 % Ø, kostet mit **221.3 Credits** aber mehr als Opus 5.5.
>
> **Mein Routing-Fazit für Cloud-Workflows:**
> - **90 % Routine, CI-Checks & Coding-Subtasks:** `Claude Haiku 5.5` (oder lokal!)
> - **Qualitäts-Eskalation & komplexe Reviews:** `Claude Sonnet 5.5` (92.4 % Ø, 92.8 Credits) oder `Claude Opus 5.5` (100 % Praxis)
>
> Alle Detailtabellen & Credit-Auswertungen liegen offen im Repo:  
> 👉 https://github.com/pepebe86/LLM-research
>
> ---
> **Nächster Teil der Serie:** *„Die ‚Thinking-Tax‘-Falle: Warum ‚mehr Nachdenken‘ lokale LLMs oft dramatisch langsamer – und in der Praxis sogar schlechter macht.“*
>
> `#CloudAI #Claude #GPT #LLM #FinOps #AIEngineering #Benchmark`

---

## Teil 4: Die Thinking-Tax-Falle (`think` vs. `no-think` / `effort=low`)

**Grafiken (1–2):**
1. `dist/linkedin_charts/04_thinking_tax.svg` (Laufzeit & Praxis-Score: Default Think vs. `effort=low` / `No-Think`)
2. Optional: Screenshot von `#praxis` (Scatterplot `Punkte % vs. E2E`)

**Post-Text:**

> **„Reasoning-Modelle sind immer besser, wenn man sie einfach länger nachdenken lässt.“ – Stimmt das?**
>
> In meinen Tests mit 19 lokalen Modellen war genau das Gegenteil einer der größten Effekte: die **Thinking-Tax**.
>
> Wenn lokale Modelle ohne hartes Token- oder Effort-Budget im `<think>`-Modus laufen, geraten sie in Endlos-Selbstzweifel – und sprengen das `max_tokens`-Limit, bevor überhaupt eine Antwort beginnt.
>
> **3 konkrete Fälle aus den Messdaten:**
>
> 🔹 **1. `Qwen 3.8 Flash Next` (125B MoE):**  
> - **Default-Think:** `6/11` in der Praxis-Suite in **18.4 Minuten** (4 Token-Cutoffs, 28 Cutoffs in LiveCodeBench).  
> - **Mit `reasoning_effort="low"`:** **11/11 (27/27 Punkte, 100 %)** in nur **4.1 Minuten**!
>
> 🔹 **2. `Inkling 2 Mini` (26.4B Loop-MoE):**  
> - Mit `effort=none` (`No-Think`) erreicht es dank seiner 3×-Loop-Architektur volle **27/27 (100 %)** in **3.7 Minuten** bei `101.2 tok/s` – und vermeidet jeden Loop-Overhead.
>
> 🔹 **3. `Qwen 3.8 27B` (Dense):**  
> - **Default-Think:** **785.8 Minuten** (~13 Stunden!) über alle 8 Benchmarks und 3× 16k-Cutoffs in der Praxis (`7/11`).  
> - **Mit `effort=low`:** **9/11** in **10.1 Minuten** (0 Cutoffs).  
> - **Ohne Thinking:** **13.6× schneller** (57.8 Min über 8/8 Benches) – allerdings mit Wissens-Einbruch bei `MMLU-Pro` (`58.0 %` statt `86.7 %`).
>
> **Die Regel für lokale Deployments:**  
> Thinking ist kein binärer Schalter, sondern ein **Budget-Regler**. Für Agenten-Pipelines mit engen Latenz- oder `max_tokens`-Limits schlägt `effort=low` (oder gezieltes `no-think`) den unbegrenzten Default-Modus fast immer.
>
> Alle Thinking-Tax-Vergleiche reproduzierbar via `python3 tools/analyze.py thinking-tax`:  
> 👉 https://github.com/pepebe86/LLM-research
>
> ---
> **Nächster Teil der Serie:** *„128k Kontext & Parallelität: Warum reine Parameterzahl bei langen Codebases fast egal ist – aber die Architektur alles entscheidet.“*
>
> `#Reasoning #ThinkingTax #LocalLLM #oMLX #AIEngineering #Inference`

---

## Teil 5: 128k Kontext & Parallelität (MoE vs. Dense)

**Grafiken (1–2):**
1. `dist/linkedin_charts/05_long_context_arch.svg` (Decode `1k → 128k` & KV-Cache-Wachstum: MoE/Mamba vs. Dense)
2. Optional: Screenshot von `#speed` (Kontext-Skalierung `1k → 128k`)

**Post-Text:**

> **Ein LLM kann bei `1k` Kontext blitzschnell sein – und bei `128k` völlig unbrauchbar werden.**
>
> Bei lokalen Agenten- und Codebase-Workflows zählt nicht der Marketing-Wert bei kurzem Prompt, sondern wie sich **Decode (`tok/s`)**, **TTFT** und **KV-Cache** bis `128k` verhalten.
>
> **Der direkte Architektur-Vergleich auf dem Mac Studio M5 Max:**
>
> 🐢 **Wenn Dense-Architektur auf 128k trifft:**  
> - `Gemma 4 31B` (Dense): stark bei `≤ 32k`, bricht bei `128k` aber auf **13.3 tok/s** ein (`315.9s` TTFT, **+18.72 GB** zusätzlicher KV-Cache).  
> - `Llama 3.3 70B` (Dense): fällt bei `128k` auf **5.4 tok/s** (`854.9s` TTFT, `77.8 GB` RAM).
>
> 🚀 **Wie Sparse-MoEs & Hybride skalieren:**  
> - `Qwen 3.6 35B-A3B` (MoE, 3B aktiv): hält **104.1–111.3 tok/s** bis `128k` und liefert **404.9 tok/s** im 8x-Batch auf `26.1 GB` RAM.  
> - `Nemotron 3.5 Bolt 74B-A9B` (Mamba2-MoE): höchster Continuous-Batching-Speedup im Feld (**3.37×–3.81×** auf ~226–231 tok/s) bei winzigen **+3.89 GB** KV-Zuwachs bis `128k`.  
> - `Qwen 3.8 Flash Next` (125B MoE): schnellstes Heavyweight bei `128k` (**45.6s** TTFT, **67.5 tok/s** Decode).
>
> **Merksatz:** Auf Unified-Memory-Hardware entscheidet nicht „wie viele Milliarden Parameter stehen auf dem Label“, sondern **aktive Parameter pro Token + KV-Cache-Effizienz**.
>
> Alle 150 Speed- & Batching-Messpunkte als interaktive Kurven im Repo:  
> 👉 https://github.com/pepebe86/LLM-research
>
> ---
> **Nächster & letzter Teil der Serie:** *„Warum HumanEval & MMLU-Pro nicht reichen – und an welchen absurden Details LLMs in 11 echten Engineering-Tasks scheitern.“*
>
> `#AppleSilicon #MoE #LongContext #oMLX #MacStudio #LLMInference`

---

## Teil 6: Warum Standard-Benchmarks nicht reichen (Praxis-Suite)

**Grafiken (1–2):**
1. `dist/linkedin_charts/06_bench_vs_praxis.svg` (Standard-Benchmark-Ø vs. Praxis-Suite %: Gewinner & Ausreißer)
2. Optional: Screenshot von `#praxis` (Ergebnistabelle `TC-01`–`TC-14`)

**Post-Text:**

> **Ein Modell mit `90 %+` in HumanEval & ARC-Challenge kann im echten Entwickler-Alltag trotzdem durchfallen.**
>
> Genau deshalb habe ich neben den 8 Standard-Benchmarks eine **11-teilige Praxis-Suite (`TC-01`–`TC-14`)** gebaut – deterministisch geprüft durch Python-Hooks, ohne wohlwollenden LLM-Judge:
>
> - Concurrency-Bugfix & AST-Refactoring  
> - Striktes JSON-Schema + Escaping  
> - `~48k` Langzeit-Chat-Gedächtnis (20 Turns)  
> - Chirurgisches `SEARCH/REPLACE`-Editing  
> - Halluzinations-Disziplin (`TC-12`), Over-Refusal (`TC-13`) & hartes `max_tokens=2048` Budget (`TC-14`)
>
> **Woran selbst Top-Modelle in der Praxis gescheitert sind:**
>
> 🔹 **Typografische Unicode-Fallen (`GPT-OSS 120B`):**  
> Inhaltlich stark, verliert aber Punkte durch geschützte Bindestriche (`U+2011`) und schmale Leerzeichen (`U+202F`) oder `>>>` statt `>>>REPLACE`. Im Agenten-Harness bricht das jeden strikten Patch-Parser.
>
> 🔹 **Over-Refusal vs. Halluzination (`GPT-5.6 Terra` vs. `Haiku 5.5`):**  
> `GPT-5.6 Terra` holt **90.8 % Ø** in den Standard-Benchmarks, fällt in der Praxis-Suite aber auf **6/11 (76.5 %)** – u. a. durch unnötige Verweigerung (`TC-13`) und Formatfehler in `TC-09`/`TC-11`. `Claude Haiku 5.5` schafft 9/11, halluziniert aber bei `TC-12`.
>
> 🔹 **Die wenigen 100-%-Modelle:**  
> Nur 3 Setups schafften über alle 11 Tasks volle **27/27 Punkte**: `Claude Opus 5.5`, `Qwen 3.8 Flash Next (effort=low)` und `Inkling 2 Mini (No-Think)`.
>
> **Fazit der gesamten 6-teiligen Serie:**  
> Verlasst euch nie auf isolierte Leaderboard-Scores. Messt eure echten Output-Formate, euer Kontext-Fenster und eure Token-Budgets – lokal auf Apple Silicon ist heute erstaunlich viel möglich.
>
> Das komplette Open-Source-Paket (Rohdaten, Python-Suite, SQLite-DB & zweisprachiger Web-Report):  
> 👉 https://github.com/pepebe86/LLM-research
>
> `#SoftwareEngineering #AIAgents #LLMTesting #OpenSource #LocalLLM #Benchmarks`
