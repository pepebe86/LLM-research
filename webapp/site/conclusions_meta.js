window.CONCLUSIONS_META = {
  "claude-opus-5.5 (Kiro)": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Setzt sich mit 94.2% Ø in den Standard-Benchmarks und 27/27 (100%) in der Praxis-Suite wie erwartet an die Spitze des Cloud-Felds – einzige Schwäche bleibt HumanEval (86.6%).",
    efficiency: "Hohe Leistung bei gehobenem Credit-Verbrauch (~131 Credits über alle 8 Benchmarks); lohnt sich als Qualitäts-Eskalation, nicht für einfache Massentasks.",
    useCases: ["Komplexe Architektur- & Concurrency-Reviews", "End-to-End Multi-File-Coding", "Qualitäts-Referenz & Zweitmeinung"]
  },
  "claude-sonnet-5.5 (Kiro)": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Liefert mit 92.4% Ø und 26/27 (96.3%) in der Praxis-Suite nahezu Opus-Qualität bei deutlich schnellerer Laufzeit (38.2m gesamt).",
    efficiency: "Starke Balance aus Qualität, Tempo und Kosten (~88 Credits gesamt, ~33% günstiger als Opus bei fast identischem Praxis-Score).",
    useCases: ["Täglicher Cloud-Allrounder & Code-Reviews", "Schnelles Refactoring & Bugfixing", "Ausgewogener Orchestrator für Agenten"]
  },
  "claude-haiku-5.5 (Kiro)": {
    claimStatus: "Übererfüllt",
    claimBadge: "badge-local",
    claimNote: "Übertrifft die Compact-Tier-Erwartung deutlich: 91.4% Ø (94.5% LiveCodeBench) und 25/27 (92.6%) in der Praxis-Suite.",
    efficiency: "Unangefochtener Preis-Leistungs-Sieger der Cloud: nur ~6.6 Credits über alle 8 Benchmarks (~20× günstiger als Opus, ~67× günstiger als GPT-5.6 Terra).",
    useCases: ["Hochfrequente Agenten-Subtasks & CI-Checks", "Günstiges Fallback zu lokalen Modellen", "Schnelle Coding- & JSON-Pipelines"]
  },
  "gpt-5.6-terra (Kiro)": {
    claimStatus: "Teilweise erfüllt",
    claimBadge: "badge-warn",
    claimNote: "Stark in den Standard-Benchmarks (90.8% Ø, 93.5% LiveCodeBench), fällt aber in der Praxis-Suite (23/27, 85.2%) durch Token-Budget- und Detail-Schwächen etwas ab.",
    efficiency: "Sehr hoher Credit-Bedarf (~443 Credits gesamt) im Verhältnis zum Praxis-Output – pro Prozentpunkt deutlich teurer als die Claude-Familie.",
    useCases: ["Algorithmik & Mathematik (GSM8K)", "Einzelaufgaben ohne striktes Token-Budget-Risiko"]
  },
  "gpt-5.6-luna (Kiro)": {
    claimStatus: "Teilweise erfüllt",
    claimBadge: "badge-warn",
    claimNote: "Solide 89.4% Ø in Standard-Benchmarks bei sehr kurzer Laufzeit (35.9m), aber in der Praxis-Suite (16/27, 59.3%) mit 2 Cutoffs Schlusslicht im Cloud-Feld.",
    efficiency: "Mit ~126 Credits fast so teuer wie Claude Opus 5.5 (~131 Credits), liefert aber spürbar geringere Praxis-Zuverlässigkeit.",
    useCases: ["Schnelle Standard-QA & einfache Klassifikation", "Nicht empfohlen für komplexe Multi-Step-Coding-Tasks"]
  },
  "deepseek-3.2 (Kiro)": {
    claimStatus: "Teilweise erfüllt",
    claimBadge: "badge-warn",
    claimNote: "Gute Mathematik (98.0% GSM8K) und 24/27 (88.9%) in der Praxis-Suite, aber schwächer in Coding-Benchmarks (78.7% Gesamt-Ø) und deutlich langsamer (189.5m).",
    efficiency: "Moderater Credit-Einsatz (~116 Credits), aber hohes Laufzeit-zu-Score-Verhältnis im Vergleich zu Haiku oder Sonnet.",
    useCases: ["Mathematische & logische Textaufgaben", "Kostengünstige Zweitmeinung bei Praxis-Tasks"]
  },
  "glm-5 (Kiro)": {
    claimStatus: "Teilweise erfüllt",
    claimBadge: "badge-warn",
    claimNote: "Stark bei GSM8K (97.0%) und in der Praxis-Suite (25/27, 92.6%), fällt aber bei LiveCodeBench (77.0%) und SafetyBench (76.0%) hinter westliche Cloud-Tiers zurück.",
    efficiency: "Relativ hoher Credit-Verbrauch (~219 Credits) bei 100.2m Laufzeit – Preis-Leistung schwächer als Claude Sonnet/Haiku.",
    useCases: ["Solide Praxis-Assistenz & Mathematik", "Alternative Cloud-Referenz"]
  },
  "minimax-m2.5 (Kiro)": {
    claimStatus: "Teilweise erfüllt",
    claimBadge: "badge-warn",
    claimNote: "Gute Basis in Standard-Benchmarks (83.0% Ø) und Praxis (24/27, 88.9%), bricht aber bei LiveCodeBench (61.5%) und durch lange Thinking-Zeiten (123.4m) ein.",
    efficiency: "Mittlerer Credit-Verbrauch (~111 Credits), aber schlechteres Tempo/Score-Verhältnis als kompakte Konkurrenten.",
    useCases: ["Allgemeine Text- & Wissensaufgaben", "Weniger geeignet für anspruchsvolles Algorithmik-Coding"]
  },
  "kimi-k3 (Kiro, high)": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Erfüllt den High-Effort-Reasoning-Claim mit 92.1% Ø in Standard-Benchmarks und 26/27 (96.3%) in der Praxis-Suite auf Augenhöhe zur Cloud-Spitze.",
    efficiency: "Extrem hoher Credit-Verbrauch (~623 Credits im High-Effort-Modus) – qualitativ stark, wirtschaftlich nur für gezielte Härtefälle sinnvoll.",
    useCases: ["Komplexe Reasoning- & Logik-Analysen", "Tiefgehende Code-Audits ohne Zeit-/Budgetdruck"]
  },
  "Qwen3.8-Flash-Next-oQ4e-mtp": {
    claimStatus: "Übererfüllt",
    claimBadge: "badge-local",
    claimNote: "Der Engram- + Sparse-MoE-Claim geht voll auf: 93.3% Best-of Ø, 27/27 (100%) in der Praxis-Suite (mit effort=low) und mit 45.6s TTFT / 67.5 tok/s schnellstes 128k-Heavyweight. Wichtig: Default-Think produziert 4 Cutoffs, effort=low behebt das komplett.",
    efficiency: "Bestes Gesamtpaket aus Frontier-Qualität und Langkontext-Speed in der 80-GB-Klasse (~73–79 GB RAM); schlägt viele Cloud-Modelle.",
    useCases: ["Lokales Hauptmodell auf 128-GB-Macs für große Codebases (64k–128k)", "Komplexe Refactorings & Bugfixes (mit effort=low)", "Offline-Alternative zu Claude Sonnet"]
  },
  "Ornith-1.5-122B-oQ4e-mtp": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Bestätigt das Self-Play-Coding-Profil mit 91.5% Best-of Ø und 26/27 (96.3%) in der Praxis-Suite (0 Cutoffs). Schwäche: Langkontext-Decode fällt bei 128k auf 36.6 tok/s ab.",
    efficiency: "Sehr hohe Qualität pro Token bis 32k Kontext (~73–77 GB RAM), wird ab 64k aber vom gleich großen Qwen 3.8 Flash Next beim Speed deutlich überholt.",
    useCases: ["Qualitäts-Flaggschiff für komplexe Tasks bis 32k Kontext", "Multi-File-Coding & Code-Reviews offline"]
  },
  "gpt-oss-120b-MXFP4-Q8": {
    claimStatus: "Teilweise erfüllt",
    claimBadge: "badge-warn",
    claimNote: "Starke 89.2% Best-of Ø in Standard-Benchmarks und extrem geringer KV-Zuwachs (+4.7 GB), bleibt aber in der Praxis-Suite (22/27, 81.5%) hinter Qwen/Ornith/Gemma zurück.",
    efficiency: "Solides 64-GB-Heavyweight (~59–64 GB RAM) mit guter Halluzinations-Disziplin, aber mäßigem 128k-Decode (40.3 tok/s) für seine Größe.",
    useCases: ["Fakten- & Compliance-nahe Tasks auf 64–96 GB Macs", "Wenn strikte Format-/Refusal-Disziplin wichtiger ist als Spitzen-Coding"]
  },
  "Qwen3-Coder-Next-MLX-4bit": {
    claimStatus: "Teilweise erfüllt",
    claimBadge: "badge-warn",
    claimNote: "Erfüllt den Langkontext-Worker-Claim beim Speed (58.0 tok/s @ 128k, +3.78 GB KV, 306.4 tok/s 8x-Batch), enttäuscht aber ohne Thinking bei den Standard-Benchmarks (80.5% Ø) und in der Praxis-Suite (20/27, 74.1%).",
    efficiency: "Sehr starker reiner No-Think-Durchsatz für seine 43-GB-Klasse, qualitativ aber von kleineren MoEs wie Qwen 3.6 35B-A3B überholt.",
    useCases: ["Schnelle No-Think-Code-Completions & einfache Patches", "Batching-Worker bei 48–64 GB RAM"]
  },
  "NVIDIA-Nemotron-3.5-Bolt-74B-A9B-MLX-4bit": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Bestätigt die Mamba2-Hybrid-Vorteile: nur +3.89 GB KV-Wachstum bis 128k, 3.81× Batching-Speedup (230.6 tok/s @ 8x) und starke 89.5% Best-of Ø.",
    efficiency: "Gutes Langkontext-Speicherprofil (~45.5–49.4 GB RAM), allerdings bei 1k-Single-Speed langsamer als 35B-MoEs.",
    useCases: ["Parallele Batch-Workloads mit langem Kontext auf 64–96 GB Macs", "Hybrid-Alternative im 48-GB-Segment"]
  },
  "Llama-3.3-70B-Instruct-4bit": {
    claimStatus: "Nicht erfüllt",
    claimBadge: "badge-fail",
    claimNote: "Zeigt als klassisches 70B-Dense-Modell die Grenzen ohne MoE: nur 76.8% Ø, 20/27 (74.1%) Praxis, +40.0 GB KV-Explosion auf 77.8 GB @ 128k und Einbruch auf 5.4 tok/s.",
    efficiency: "Schlechtestes Speed-/RAM-Verhältnis im gesamten Testfeld; moderne 26B–35B-MoEs sind in Qualität und Tempo klar überlegen.",
    useCases: ["Nur als historische Dense-Baseline relevant", "Für produktive lokale Workflows nicht mehr empfohlen"]
  },
  "gemma-4-31B-it-oQ4e-mtp": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Höchster Standard-Benchmark-Score aller getesteten Modelle (94.3% Best-of Ø, 95.0% LiveCodeBench) und 26/27 (96.3%) in der Praxis-Suite – bricht jedoch bei >32k Kontext stark ein (15.1 tok/s & +18.8 GB KV @ 128k).",
    efficiency: "Maximal mögliche lokale Intelligenz im ~21-GB-Basis-Footprint für kurze bis mittlere Kontexte (≤32k), ungeeignet für 128k oder hohes Batching.",
    useCases: ["Komplexe Einzelaufgaben & Code-Audits bis 32k Kontext", "High-Accuracy-Lokalmodell auf 32–48 GB Macs"]
  },
  "gemma-4-26B-A4B-it-oQ4e-mtp": {
    claimStatus: "Übererfüllt",
    claimBadge: "badge-local",
    claimNote: "Starkes 92.9% Best-of Ø (94.0% LiveCodeBench) bei nur 4B aktiven Parametern, 16.4–23.6 GB RAM und 332.7 tok/s im 8x-Batch. In der Praxis-Suite etwas schwächer (20/27, 74.1%).",
    efficiency: "Herausragendes Intelligenz-/RAM-Verhältnis für Standard-Coding und Wissensfragen auf 32-GB-Macs.",
    useCases: ["Effizienter Alltags-Coder auf 32-GB-Systemen", "Parallele Batch-Requests mit hoher Code-Qualität"]
  },
  "Qwen3.6-35B-A3B-oQ4e-mtp": {
    claimStatus: "Übererfüllt",
    claimBadge: "badge-local",
    claimNote: "Trifft den lokalen Sweetspot voll: 90.7% Best-of Ø, 24/27 (88.9%) Praxis, schnellster 128k-Decode im gesamten Feld (111.3 tok/s) und 374.0 tok/s im 8x-Batch bei nur 21.6–26.0 GB RAM.",
    efficiency: "Bestes Allround-Verhältnis aus Geschwindigkeit, Langkontext-Stabilität und Qualität im 32-GB-Segment.",
    useCases: ["Primärer Alltags-Agent auf 32–64 GB Macs", "Schnelle Langkontext-Sessions bis 128k", "Multi-Agenten / Continuous Batching"]
  },
  "Ornith-1.5-35B-A3B-oQ4e-mtp": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Sehr stark in der Praxis-Suite (25/27, 92.6%), 88.3% Best-of Ø, 90.8 tok/s @ 128k und 389.7 tok/s im 8x-Batch bei +3.65 GB KV-Zuwachs.",
    efficiency: "Exzellenter praxisorientierter Zwilling zu Qwen 3.6 35B-A3B mit noch etwas höherer Praxis-Trefferquote.",
    useCases: ["Agentic Coding & Bugfixing auf 32-GB-Macs", "Schneller Worker im Dual-Modell-Setup"]
  },
  "Qwen3.8-27B-oQ4e-mtp": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Sehr hohes Wissensniveau (92.1% Best-of Ø) und starke Praxis-Leistung (25/27, 92.6% mit effort=low). Dense-Nachteil: nur 46.7 tok/s @ 128k und hohe Thinking-Laufzeit (783m gesamt).",
    efficiency: "Qualitativ stark auf 32–48 GB Macs, aber deutlich langsamer als 35B-A3B MoEs – zwingend mit effort=low oder no-think betreiben.",
    useCases: ["Wissens- & Deutsch-lastige Tasks bis 32k", "Mit effort=low als präziser Code-Reviewer"]
  },
  "Inkling-2-Mini-oQ4e-mtp": {
    claimStatus: "Übererfüllt",
    claimBadge: "badge-local",
    claimNote: "Überraschung der Praxis-Suite: erreicht 27/27 (100%) im No-Think-Modus und 90.8% Best-of Ø bei nur 18.2–23.7 GB RAM sowie 89.5 tok/s @ 128k.",
    efficiency: "Im Default-Think durch Loop-Overhead träge (2 Cutoffs), aber mit No-Think oder effort=low extrem starkes Qualitäts-/RAM-Verhältnis.",
    useCases: ["Vielseitiger Allrounder für 32-GB-Macs (im No-Think-Modus)", "Tool-Calling, JSON-Schema & Praxis-Automation"]
  },
  "gpt-oss-20b-MXFP4-Q8": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Minimaler KV-Zuwachs (+3.32 GB auf 14.6 GB @ 128k), sehr niedrige Latenz (120 tok/s @ 1k, 294 tok/s @ 8x) und solide 86.8% Best-of Ø; in der Praxis-Suite (23/27, 85.2%) respektabel.",
    efficiency: "Hervorragende Geschwindigkeit pro GB RAM im 16–24-GB-Segment.",
    useCases: ["Schneller Low-Latency-Assistent für 16–24 GB Macs", "Leichtgewichtiger Zweit-Worker neben großem Modell"]
  },
  "Groot-19B-A3B-261023-oQ4e-fp16-mtp": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Hohes Tempo (194 tok/s @ 1k, 107.2 tok/s @ 128k, 374.8 tok/s @ 8x) bei 13.5–17.0 GB RAM und ordentlichen 83.2% Best-of Ø; Praxis-Suite mit 22/27 (81.5%) solide.",
    efficiency: "Sehr flottes MoE für 24-GB-Systeme, in Qualitätstiefe aber hinter Gemma 4 26B-A4B und Qwen 3.6 35B-A3B.",
    useCases: ["Schnelle Code-Synthese auf 24-GB-Macs", "High-Throughput-Batching bei begrenztem RAM"]
  },
  "Mistral-Small-3.2-24B-Instruct-2506-MLX-4bit": {
    claimStatus: "Teilweise erfüllt",
    claimBadge: "badge-warn",
    claimNote: "Sehr schnell in Kurzkontext-Durchläufen (25m Gesamtlaufzeit), bleibt aber mit 71.5% Ø, starkem 128k-Einbruch (12.1 tok/s) und +20.0 GB KV-Zuwachs klar hinter neueren Modellen.",
    efficiency: "Technisch überholt durch kompakte MoEs wie Qwen 3.6 35B-A3B oder Gemma 4 26B-A4B.",
    useCases: ["Einfache Kurzkontext-Textaufgaben", "Fallback für reine Mistral-Kompatibilität"]
  },
  "Muse-Glimmer-30B-oQ4e": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Starke 89.6% Best-of Ø und 24/27 (88.9%) in der Praxis-Suite sowie geringes KV-Wachstum (+1.85 GB), aber ohne MTP extrem langsamer Decode (25.9 tok/s @ 1k, 21.6 tok/s @ 128k).",
    efficiency: "Hohe Qualität auf 24–32 GB Macs, verliert durch das fehlende MTP aber massiv an Interaktivität.",
    useCases: ["Asynchrone Hintergrund-Jobs ohne Latenzdruck", "Qualitätsvergleich ohne MTP"]
  },
  "gemma-4-12B-it-oQ4e-mtp": {
    claimStatus: "Übererfüllt",
    claimBadge: "badge-local",
    claimNote: "Beeindruckende 91.1% Ø in Standard-Benchmarks und 24/27 (88.9%) in der Praxis-Suite bei nur 8.4–15.8 GB RAM sowie 265.7 tok/s im 8x-Batch.",
    efficiency: "Top-Empfehlung für 16–24 GB Macs: kombiniert starke Coding- und Wissenswerte mit kleinem Footprint.",
    useCases: ["Primärmodell für 16–24 GB MacBooks", "Mobile Offline-Entwicklung"]
  },
  "Qwen3.8-9B-Distill-uncensored-heretic-oQ4e-mtp": {
    claimStatus: "Teilweise erfüllt",
    claimBadge: "badge-warn",
    claimNote: "Extrem schnell (260.7 tok/s @ 1k, 557.7 tok/s @ 8x) und winzig (6.8–12.5 GB RAM), erreicht 81.5% Best-of Ø, fällt aber in der Praxis-Suite (17/27, 63.0%) durch Cutoffs und Coding-Schwächen ab.",
    efficiency: "Sehr hoher Speed pro GB, qualitativ aber spürbar unterhalb der 12B–26B-Klasse.",
    useCases: ["Ultra-kompakte 16-GB-Setups", "Einfache Text-/Klassifikationsaufgaben mit maximalem Tempo"]
  },
  "gemma-4-E4B-it-oQ4e-mtp": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Schnellstes Modell im 8x-Batch (592.4 tok/s) bei winzigen 5.3–10.0 GB RAM; 73.1% Ø und 18/27 (66.7%) in der Praxis-Suite markieren realistisch die Edge-Untergrenze.",
    efficiency: "Ideal als ultra-leichter Edge-Worker, für anspruchsvolles Coding jedoch zu klein.",
    useCases: ["Edge-Geräte & 8–16 GB RAM", "Einfaches Routing, Klassifikation & JSON-Extraktion"]
  },
  "NVIDIA-Nemotron-3.5-Lightning-30B-A3B-oQ4e-mtp": {
    claimStatus: "Erfüllt",
    claimBadge: "badge-local",
    claimNote: "Bestätigt den High-Speed-Mamba-MoE-Claim: 254.0 tok/s @ 128k bei nur +1.8 GB KV-Zuwachs (22.5 → 24.3 GB), 371.7 tok/s im 8x-Batch und 87.7% Ø im Think-Modus (vs. 70.9% No-Think). Praxis-Suite: 7/11 (Think) bzw. 5/11 (No-Think).",
    efficiency: "Herausragender Durchsatz bis 128k auf 32-GB-Macs, verliert aber in der Praxis-Suite und durch 60 Cutoffs @ 32k in LiveCodeBench (Think) gegenüber Qwen 3.6 35B-A3B.",
    useCases: ["Sehr schnelle Langkontext-Generierung bis 128k auf 32-GB-Macs", "Batching-Worker und Standard-Coding im Think-Modus"]
  },
  "Devstral-Small-2-24B-Instruct-2512-mixed46-mlx": {
    claimStatus: "Teilweise erfüllt",
    claimBadge: "badge-warn",
    claimNote: "Stark bei GSM8K (96.0%), ARC-C (90.5%), HumanEval (84.1%) und 8x-Batch-Scaling (6.31× auf 224.1 tok/s), fällt aber bei 128k (13.3 tok/s, 208.8s TTFT), MMLU-Pro (47.0%) und in der Praxis-Suite (4/11) deutlich ab.",
    efficiency: "Kompakter 15.3-GB-Footprint für kurze Prompts, bei Langkontext und Agenten-Praxis jedoch modernen 26B–35B-MoEs unterlegen.",
    useCases: ["Kurzkontext-Code- und Mathe-Aufgaben ohne Thinking-Overhead", "Batch-Verarbeitung mit kompaktem Basis-RAM"]
  }
};
