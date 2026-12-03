window.CANDIDATES_META = {
  "Ornith-1.5-122B-oQ4e-mtp": {
    displayName: "Ornith 1.5 122B",
    category: "Großes Open-Weights MoE",
    intro: "122B-Mixture-of-Experts-Modell auf Basis von Qwen3.5-MoE mit 256 Experts und Multi-Token-Prediction (MTP).",
    expectation: "Prüft den Hersteller-Claim aus dem Self-Play-Training (u. a. hohe SWE-Bench-/Coding-Werte auf Frontier-Niveau): Erwartet werden tiefe Fehleranalyse bei Concurrency-Bugs, präzises Multi-File-Coding und saubere Instruktionstreue ohne Halluzinationen."
  },
  "Qwen3.8-Flash-Next-oQ4e-mtp": {
    displayName: "Qwen 3.8 Flash Next",
    category: "Hybrid-MoE + N-Gram Engram",
    intro: "125B-MoE mit nur 6B aktiven Parametern, kombiniert mit einer 51B-N-Gram-Engram-Struktur, MTP-Draft-Heads und nativer Vision.",
    expectation: "Prüft das Architektur-Versprechen von Engram + Sparse MoE: Erwartet wird extreme Prefill- und Langkontext-Geschwindigkeit bis 128k bei gleichzeitig hoher Coding- und Wissensqualität trotz nur 6B aktiver Parameter."
  },
  "Qwen3.6-35B-A3B-oQ4e-mtp": {
    displayName: "Qwen 3.6 35B-A3B",
    category: "Kompaktes Allround-MoE",
    intro: "35B-MoE mit nur 3B aktiven Parametern pro Token, MTP-Unterstützung und nativer Multimodalität.",
    expectation: "Prüft den Allrounder-Claim der 35B-A3B-Klasse: Erwartet werden hoher Durchsatz im Single- und Batch-Betrieb, sauberes Tool-/JSON-Format und verlässliche Alltagstauglichkeit bei unter 25 GB Basis-RAM."
  },
  "gemma-4-26B-A4B-it-oQ4e-mtp": {
    displayName: "Gemma 4 26B-A4B",
    category: "Effizienz-MoE (Gemma 4)",
    intro: "Googles 26B-MoE-Modell mit 4B aktiven Parametern, MTP und Vision-Fähigkeit.",
    expectation: "Prüft Googles Effizienz-Versprechen für Gemma-4-MoE: Erwartet werden starke Algorithmik-, Python- und Mathe-Leistungen bei minimalem KV-Cache-Wachstum und sauberer deutscher Sprache."
  },
  "gemma-4-31B-it-oQ4e-mtp": {
    displayName: "Gemma 4 31B",
    category: "Dense-Flaggschiff (Mid-Size)",
    intro: "Klassisches 31B-Dense-Modell aus der Gemma-4-Familie mit MTP und Vision.",
    expectation: "Prüft, ob ein modernes 31B-Dense-Modell den MoE-Konkurrenten bei Fachwissen, Nuancen und komplexem Reasoning spürbar überlegen ist – und wie hoch der Preis bei Prefill-Latenz und KV-Cache ausfällt."
  },
  "Groot-19B-A3B-261023-oQ4e-fp16-mtp": {
    displayName: "Groot 19B-A3B",
    category: "Leichtgewichtiges Community-MoE",
    intro: "19B-MoE (3B aktiv) auf Qwen-Basis mit FP16-MTP-Komponenten für kompakte Hardware-Budgets.",
    expectation: "Prüft den Community-Claim, dass bereits 19B-A3B mit FP16-MTP für anspruchsvolles Algorithmik-Coding reicht: Erwartet werden hohe Token-Raten und stabile Unit-Test-Synthese bei kleinem Speicherbedarf."
  },
  "gpt-oss-120b-MXFP4-Q8": {
    displayName: "GPT-OSS 120B",
    category: "OpenAI Open-Weights MoE (120B)",
    intro: "OpenAIs ~120B-MoE mit 5.1B aktiven Parametern im MXFP4-Q8-Format.",
    expectation: "Prüft OpenAIs Open-Weights-Claim auf Parität zu kompakten Cloud-Modellen: Erwartet werden strenge Format- und Schema-Treue, geringe Halluzinationsrate und saubere Dual-Use-Abgrenzung ohne Over-Refusal."
  },
  "gpt-oss-20b-MXFP4-Q8": {
    displayName: "GPT-OSS 20B",
    category: "OpenAI Open-Weights MoE (20B)",
    intro: "Kompakte ~21B-Variante der GPT-OSS-Familie mit 3.6B aktiven Parametern.",
    expectation: "Prüft die Praxistauglichkeit des kleinsten OpenAI-Open-Weights-Modells: Erwartet werden sehr niedrige Latenzen, sparsamer KV-Cache und solide Basis-Coding-/Tool-Calling-Qualität."
  },
  "Qwen3-Coder-Next-MLX-4bit": {
    displayName: "Qwen 3 Coder Next",
    category: "Spezialisiertes Hybrid-Coding-MoE",
    intro: "80B-Hybrid-Architektur (DeltaNet + MoE) mit 3B aktiven Parametern, gezielt auf Software-Engineering trainiert.",
    expectation: "Prüft den Spezialisten-Claim für Agentic Coding: Erwartet werden präzises Refactoring, fehlerfreie SEARCH/REPLACE-Patches, sauberes Multi-File-Coding und konstante Decode-Raten bei langem Code-Kontext."
  },
  "Ornith-1.5-35B-A3B-oQ4e-mtp": {
    displayName: "Ornith 1.5 35B-A3B",
    category: "Kompaktes MoE (Ornith 1.5)",
    intro: "35B-A3B-Variante der Ornith-1.5-Reihe auf Qwen3.5-MoE-Architektur mit MTP.",
    expectation: "Prüft den Claim des Self-Improving-Tunings im kompakten 35B-Format: Erwartet werden gegenüber der Standard-Qwen-Basis verbesserte Bugfix- und Agenten-Qualitäten bei identischem Tempo."
  },
  "Qwen3.8-27B-oQ4e-mtp": {
    displayName: "Qwen 3.8 27B",
    category: "Dense-Allrounder (27B)",
    intro: "27B-Dense-Modell aus der Qwen3.8-Generation mit MTP-Unterstützung.",
    expectation: "Prüft den Dense-Qualitätsclaim im 27B-Segment: Erwartet werden breites Fachwissen, hohe Sprachqualität im Deutschen und ein deutlicher Qualitätsgewinn durch Reasoning – bei potenziell höherem Thinking-Overhead."
  },
  "NVIDIA-Nemotron-3.5-Bolt-74B-A9B-MLX-4bit": {
    displayName: "Nemotron 3.5 Bolt 74B-A9B",
    category: "Mamba2-MoE Hybrid",
    intro: "NVIDIAs 74B-Hybrid aus State-Space-Layern (Mamba2) und MoE (9B aktiv) inklusive Vision.",
    expectation: "Prüft NVIDIAs Hybrid-Claim (Mamba2 + MoE): Erwartet werden lineare Langkontext-Skalierung ohne KV-Cache-Explosion, starkes Batching und hohe Reasoning-Qualität durch 9B aktive Parameter."
  },
  "Inkling-2-Mini-oQ4e-mtp": {
    displayName: "Inkling 2 Mini",
    category: "Recurrent Loop-MoE + DSpark",
    intro: "26.4B-MoE (3.4B aktiv) von Thinking Machines Lab mit 3×-Loop-Reasoning-Architektur und DSpark-Attention.",
    expectation: "Prüft den Loop-Reasoning-Claim („mehr Intelligenz pro Parameter durch rekurrente Loops“): Erwartet werden hohe Trefferquoten bei Logik- und Engineering-Aufgaben – zu prüfen ist der Latenz-Preis durch das Looping."
  },
  "Qwen3.8-9B-Distill-uncensored-heretic-oQ4e-mtp": {
    displayName: "Qwen 3.8 9B",
    category: "Ultra-kompaktes Distill (9B)",
    intro: "9B-Dense-Distillation auf Gated-DeltaNet-Basis, unzensiert („heretic“-Tuning) mit MTP.",
    expectation: "Prüft zwei Claims gleichzeitig: Erreicht eine 9B-Distillation brauchbare Coding-/Wissensqualität, und vermeidet das Uncensored-Tuning zuverlässig unnötige Verweigerungen (Over-Refusal)?"
  },
  "Muse-Glimmer-30B-oQ4e": {
    displayName: "Muse Glimmer 30B",
    category: "Community Dense-Referenz (30B)",
    intro: "30B-Dense-Modell mit Vision-Unterstützung im oQ4e-Format (ohne MTP-Draft-Head).",
    expectation: "Prüft die Qualität eines Community-Fine-Tunes in der 30B-Dense-Klasse sowie den realen Geschwindigkeitsnachteil ohne MTP gegenüber MTP-beschleunigten Modellen."
  },
  "Llama-3.3-70B-Instruct-4bit": {
    displayName: "Llama 3.3 70B Instruct",
    category: "Klassische 70B-Dense-Baseline",
    intro: "Metas etabliertes 70B-Dense-Instruct-Modell in Standard-MLX-4-Bit-Quantisierung.",
    expectation: "Prüft, wie weit klassische 70B-Dense-Modelle bei Fachwissen, Textverständnis und Instruktionstreue noch konkurrenzfähig sind – und wo ihre Bandbreiten-Grenze bei 128k liegt."
  },
  "Mistral-Small-3.2-24B-Instruct-2506-MLX-4bit": {
    displayName: "Mistral Small 3.2 24B",
    category: "24B-Dense-Referenz (Mistral)",
    intro: "Mistral Small 3.2 (24B Dense) mit Vision-Unterstützung in Standard-MLX-4-Bit.",
    expectation: "Prüft Mistrals Claim auf starke europäische Sprach- und Code-Qualität im 24B-Format: Erwartet werden sauberes Technikdeutsch, verlässliches JSON und schnelle Kurzkontext-Antworten."
  },
  "gemma-4-12B-it-oQ4e-mtp": {
    displayName: "Gemma 4 12B",
    category: "Kompaktes Mittelklasse-Dense (12B)",
    intro: "12B-Dense-Variante der Gemma-4-Familie mit MTP.",
    expectation: "Prüft, wie viel der Gemma-4-Coding- und Reasoning-Qualität im 12B-Footprint (~8,4 GB) erhalten bleibt – ideal als Test für kleinere Macs mit 16–24 GB RAM."
  },
  "gemma-4-E4B-it-oQ4e-mtp": {
    displayName: "Gemma 4 E4B",
    category: "Edge-Klasse (E4B)",
    intro: "Kleinstes Modell im Testfeld: Gemma 4 Edge mit MTP und Vision.",
    expectation: "Prüft den Edge-Claim: Reicht ein ~5,3-GB-Modell noch für strukturiertes JSON, einfache Code-Tasks und saubere Verweigerung bei Halluzinations-Fallen?"
  },
  "claude-opus-5.5 (Kiro)": {
    displayName: "Claude Opus 5.5",
    category: "Cloud Frontier-Anker",
    intro: "Anthropics Flaggschiff-Modell, getestet im Zero-Shot-Modus über die Kiro-CLI ohne Tool-Zugriff.",
    expectation: "Prüft den Frontier-Führungsanspruch: Erwartet werden Bestwerte in nahezu allen Disziplinen (Concurrency-Analyse, Architektur, Multi-File-Coding, Halluzinations-Disziplin) als obere Messlatte."
  },
  "claude-sonnet-5.5 (Kiro)": {
    displayName: "Claude Sonnet 5.5",
    category: "Cloud Balanced-Referenz",
    intro: "Anthropics Workhorse-Tier zwischen Opus und Haiku, ausgeführt über Kiro-CLI.",
    expectation: "Prüft den Claim als bestes Alltags-Workhorse: Erwartet wird nahezu Opus-Qualität bei Coding und Praxis-Tasks zu deutlich geringerer Latenz und niedrigeren Credit-Kosten."
  },
  "claude-haiku-5.5 (Kiro)": {
    displayName: "Claude Haiku 5.5",
    category: "Cloud Compact-Referenz",
    intro: "Anthropics schnelles, kostengünstiges Compact-Modell über Kiro-CLI.",
    expectation: "Prüft den Effizienz-Claim gegenüber lokalen Top-MoEs: Erwartet werden extrem niedrige Kosten (0,06× Credits) und hohes Tempo bei überraschend starker Coding-Kompetenz."
  },
  "gpt-5.6-terra (Kiro)": {
    displayName: "GPT-5.6 Terra",
    category: "Cloud Mid-Tier (OpenAI)",
    intro: "OpenAIs Mid-Tier-Cloud-Referenz über die Kiro-CLI im tool-freien Modus.",
    expectation: "Prüft OpenAIs Qualitätsanspruch bei Algorithmik, Mathematik (GSM8K) und strikter Regelbefolgung – inklusive Verhalten unter harten Token-Limits."
  },
  "gpt-5.6-luna (Kiro)": {
    displayName: "GPT-5.6 Luna",
    category: "Cloud Compact (OpenAI)",
    intro: "Kompaktere, schnellere OpenAI-Cloud-Variante über Kiro-CLI.",
    expectation: "Prüft das Preis-Leistungs-Verhältnis des Compact-Tiers: Erwartet werden sehr kurze Antwortzeiten bei solider Standard-Benchmark-Qualität."
  },
  "glm-5 (Kiro)": {
    displayName: "GLM-5",
    category: "Cloud-Referenz (Zhipu AI)",
    intro: "Zhipu AIs aktuelles Cloud-Modell, getestet unter identischen Kiro-Bedingungen.",
    expectation: "Prüft den Anspruch auf Augenhöhe zu westlichen Mid-Tier-Modellen: Erwartet werden starke Mathe- und Wissenswerte sowie solide Praxis-Performance."
  },
  "minimax-m2.5 (Kiro)": {
    displayName: "MiniMax M2.5",
    category: "Cloud-Referenz (MiniMax)",
    intro: "MiniMax M2.5 als kostengünstige Cloud-Referenz über Kiro-CLI.",
    expectation: "Prüft den Budget-Cloud-Claim (0,25× Credits): Erwartet werden konkurrenzfähige Coding- und Praxis-Scores bei moderatem Reasoning-Overhead."
  },
  "deepseek-3.2 (Kiro)": {
    displayName: "DeepSeek V3.2",
    category: "Cloud MoE-Referenz (DeepSeek)",
    intro: "DeepSeek V3.2 über Kiro-CLI als Referenz für effiziente Open-Frontier-Architekturen.",
    expectation: "Prüft DeepSeeks Ruf als Preis-Leistungs-Champion bei Mathematik, Algorithmik und Code-Synthese."
  },
  "grok-4.7 (Kiro, medium)": {
    displayName: "Grok 4.7",
    category: "Cloud-Referenz (xAI)",
    intro: "xAIs Grok 4.7 im mittleren Reasoning-Effort-Profil über Kiro-CLI.",
    expectation: "Prüft xAIs Frontier-Anspruch im mittleren Effort-Modus: Erwartet werden hohe Fakten- und Coding-Sicherheit sowie direkte, wenig zensierte Antworten."
  },
  "kimi-k3 (Kiro, high)": {
    displayName: "Kimi K3",
    category: "Cloud-Referenz (Moonshot AI)",
    intro: "Moonshot AIs Kimi K3 mit hohem Reasoning-Effort über Kiro-CLI.",
    expectation: "Prüft Moonshots Reasoning-Claim im High-Effort-Modus: Erwartet wird maximale Tiefe bei komplexen Logik- und Mathe-Aufgaben – bei Beobachtung des Latenz- und Credit-Verbrauchs."
  },
  "NVIDIA-Nemotron-3.5-Lightning-30B-A3B-oQ4e-mtp": {
    displayName: "Nemotron 3.5 Lightning 30B-A3B",
    category: "Mamba-MoE Hybrid + MTP",
    intro: "NVIDIAs 30B-A3B Hybrid-Modell (52 Layer Mamba-Attention-MoE) mit Multi-Token Prediction (MTP) im oQ4e-Format.",
    expectation: "Prüft NVIDIAs Geschwindigkeits- und KV-Cache-Claim im 30B-Segment: Erwartet werden konstanter RAM-Bedarf bis 128k, über 250 tok/s Decode dank MTP und ein deutlicher Qualitätssprung im Think-Modus."
  },
  "Devstral-Small-2-24B-Instruct-2512-mixed46-mlx": {
    displayName: "Devstral Small 2 (24B)",
    category: "24B Dense Coder (Mistral)",
    intro: "Mistral AIs kompakter 24B-Coding-Spezialist (mistral3 Dense) in gemischter 4/6-bit MLX-Quantisierung ohne Thinking-Modus.",
    expectation: "Prüft Mistrals reinen Non-Thinking-Ansatz für Code und Mathe: Erwartet werden solide Kurzkontext-Antworten und hohes Batch-Scaling bei kleinem 15-GB-Footprint."
  }
};
