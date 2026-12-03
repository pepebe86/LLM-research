window.I18N_DATA = {
  candidates_en: {
    "Ornith-1.5-122B-oQ4e-mtp": {
      category: "Large Open-Weights MoE",
      intro: "122B Mixture-of-Experts model based on Qwen3.5-MoE with 256 experts and Multi-Token Prediction (MTP).",
      expectation: "Tests the vendor's self-play training claim (frontier-level SWE-Bench/coding scores): expected are deep concurrency bug analysis, precise multi-file coding, and clean instruction following without hallucinations."
    },
    "Qwen3.8-Flash-Next-oQ4e-mtp": {
      category: "Hybrid MoE + N-Gram Engram",
      intro: "125B MoE with only 6B active parameters, combined with a 51B N-gram Engram structure, MTP draft heads, and native vision.",
      expectation: "Tests the Engram + sparse MoE architecture promise: expected are extreme prefill and long-context speeds up to 128k alongside high coding and knowledge quality despite only 6B active parameters."
    },
    "Qwen3.6-35B-A3B-oQ4e-mtp": {
      category: "Compact All-Round MoE",
      intro: "35B MoE with only 3B active parameters per token, MTP support, and native multimodality.",
      expectation: "Tests the all-rounder claim of the 35B-A3B class: expected are high single-stream and batch throughput, clean tool/JSON formatting, and reliable everyday utility under 25 GB base RAM."
    },
    "gemma-4-26B-A4B-it-oQ4e-mtp": {
      category: "Efficiency MoE (Gemma 4)",
      intro: "Google's 26B MoE model with 4B active parameters, MTP, and vision capability.",
      expectation: "Tests Google's efficiency promise for Gemma 4 MoE: expected are strong algorithmics, Python, and math scores with minimal KV-cache growth and clean German language quality."
    },
    "gemma-4-31B-it-oQ4e-mtp": {
      category: "Dense Flagship (Mid-Size)",
      intro: "Classic 31B dense model from the Gemma 4 family with MTP and vision.",
      expectation: "Benchmark for dense vs. MoE: expected is superior precision in knowledge and complex reasoning compared to MoE peers – at the cost of higher prefill latency and KV-cache growth."
    },
    "Groot-19B-A3B-261023-oQ4e-fp16-mtp": {
      category: "Lightweight Community MoE",
      intro: "19B MoE (3B active) on Qwen basis with FP16 MTP components for compact memory budgets.",
      expectation: "Tests the community claim that 19B-A3B with FP16 MTP suffices for demanding algorithmic coding: expected are high token rates and solid unit-test synthesis on a small footprint."
    },
    "gpt-oss-120b-MXFP4-Q8": {
      category: "OpenAI Open-Weights MoE (120B)",
      intro: "OpenAI's ~120B MoE with 5.1B active parameters in MXFP4-Q8 quantization.",
      expectation: "Tests OpenAI's open-weights parity claim against compact cloud tiers: expected are strict format/schema adherence, low hallucination rates, and balanced dual-use handling without over-refusal."
    },
    "gpt-oss-20b-MXFP4-Q8": {
      category: "OpenAI Open-Weights MoE (20B)",
      intro: "Compact ~21B variant of the GPT-OSS family with 3.6B active parameters.",
      expectation: "Tests the practical utility of OpenAI's smallest open-weights model: expected are very low latency, tiny KV cache, and solid baseline coding/tool calling."
    },
    "Qwen3-Coder-Next-MLX-4bit": {
      category: "Specialized Hybrid Coding MoE",
      intro: "80B hybrid architecture (DeltaNet + MoE) with 3B active parameters, specifically trained for software engineering.",
      expectation: "Tests the agentic coding specialist claim: expected are precise refactoring, clean SEARCH/REPLACE patches, multi-file coding, and stable decode rates over long code contexts."
    },
    "Ornith-1.5-35B-A3B-oQ4e-mtp": {
      category: "Compact MoE (Ornith 1.5)",
      intro: "35B-A3B variant of the Ornith 1.5 series on Qwen3.5-MoE architecture with MTP.",
      expectation: "Tests the self-improving tuning claim in the compact 35B format: expected are stronger bugfixing and agentic scores over the Qwen base at identical speed."
    },
    "Qwen3.8-27B-oQ4e-mtp": {
      category: "Dense All-Rounder (27B)",
      intro: "27B dense model from the Qwen3.8 generation with MTP support.",
      expectation: "Tests the dense quality claim in the 27B segment: expected are broad knowledge, strong German phrasing, and a clear reasoning gain – at the potential cost of thinking overhead."
    },
    "NVIDIA-Nemotron-3.5-Bolt-74B-A9B-MLX-4bit": {
      category: "Mamba2-MoE Hybrid",
      intro: "NVIDIA's 74B hybrid combining state-space layers (Mamba2) and MoE (9B active) including vision.",
      expectation: "Tests NVIDIA's hybrid claim (Mamba2 + MoE): expected are linear long-context scaling without KV-cache explosion, strong batching, and high reasoning quality from 9B active parameters."
    },
    "Inkling-2-Mini-oQ4e-mtp": {
      category: "Recurrent Loop-MoE + DSpark",
      intro: "26.4B MoE (3.4B active) from Thinking Machines Lab featuring 3× loop reasoning and DSpark attention.",
      expectation: "Tests the loop-reasoning claim ('more intelligence per parameter via recurrent loops'): expected are strong logic and engineering accuracy – to be weighed against loop latency."
    },
    "Qwen3.8-9B-Distill-uncensored-heretic-oQ4e-mtp": {
      category: "Ultra-Compact Distill (9B)",
      intro: "9B dense distillation on Gated-DeltaNet basis, uncensored ('heretic' tuning) with MTP.",
      expectation: "Tests two claims at once: does a 9B distillation retain usable coding/knowledge quality, and does uncensored tuning reliably avoid unnecessary refusals (over-refusal)?"
    },
    "Muse-Glimmer-30B-oQ4e": {
      category: "Community Dense Reference (30B)",
      intro: "30B dense model with vision support in oQ4e format (without MTP draft head).",
      expectation: "Tests a community fine-tune in the 30B dense class as well as the real-world speed penalty of omitting MTP compared to MTP-accelerated peers."
    },
    "Llama-3.3-70B-Instruct-4bit": {
      category: "Classic 70B Dense Baseline",
      intro: "Meta's established 70B dense instruct model in standard MLX 4-bit quantization.",
      expectation: "Tests how competitive classic 70B dense models remain in knowledge and instruction following – and where bandwidth limits hit at 128k context."
    },
    "Mistral-Small-3.2-24B-Instruct-2506-MLX-4bit": {
      category: "24B Dense Reference (Mistral)",
      intro: "Mistral Small 3.2 (24B dense) with vision support in standard MLX 4-bit.",
      expectation: "Tests Mistral's claim for strong European language and code quality in the 24B format: expected are clean technical phrasing, reliable JSON, and fast short-context responses."
    },
    "gemma-4-12B-it-oQ4e-mtp": {
      category: "Compact Mid-Class Dense (12B)",
      intro: "12B dense variant of the Gemma 4 family with MTP.",
      expectation: "Tests how much of Gemma 4's coding and reasoning quality survives in a 12B (~8.4 GB) footprint – ideal for smaller 16–24 GB Macs."
    },
    "gemma-4-E4B-it-oQ4e-mtp": {
      category: "Edge Class (E4B)",
      intro: "Smallest model in the test field: Gemma 4 Edge with MTP and vision.",
      expectation: "Tests the edge claim: is a ~5.3 GB model still capable of structured JSON, basic coding tasks, and honest refusal on hallucination traps?"
    },
    "claude-opus-5.5 (Kiro)": {
      category: "Cloud Frontier Anchor",
      intro: "Anthropic's flagship model, evaluated zero-shot via Kiro CLI without tool access.",
      expectation: "Tests the frontier leadership claim: expected to set the upper bar across almost every discipline (concurrency analysis, architecture, multi-file coding, hallucination discipline)."
    },
    "claude-sonnet-5.5 (Kiro)": {
      category: "Cloud Balanced Reference",
      intro: "Anthropic's workhorse tier between Opus and Haiku, executed via Kiro CLI.",
      expectation: "Tests the everyday workhorse claim: expected is near-Opus coding and praxis quality at noticeably lower latency and credit cost."
    },
    "claude-haiku-5.5 (Kiro)": {
      category: "Cloud Compact Reference",
      intro: "Anthropic's fast, cost-efficient compact model via Kiro CLI.",
      expectation: "Tests the efficiency claim against local top MoEs: expected are ultra-low credit costs (0.06×) and high speed with surprisingly strong coding competence."
    },
    "gpt-5.6-terra (Kiro)": {
      category: "Cloud Mid-Tier (OpenAI)",
      intro: "OpenAI's mid-tier cloud reference via Kiro CLI in tool-free mode.",
      expectation: "Tests OpenAI's quality claim in algorithmics, math (GSM8K), and strict instruction adherence – including behavior under tight token budgets."
    },
    "gpt-5.6-luna (Kiro)": {
      category: "Cloud Compact (OpenAI)",
      intro: "More compact, faster OpenAI cloud tier via Kiro CLI.",
      expectation: "Tests the compact tier's price-performance ratio: expected are very short response times with solid standard-benchmark accuracy."
    },
    "glm-5 (Kiro)": {
      category: "Cloud Reference (Z.ai)",
      intro: "Z.ai's current cloud model, tested under identical Kiro conditions.",
      expectation: "Tests parity with Western mid-tier models: expected are strong math and knowledge scores plus solid praxis performance."
    },
    "minimax-m2.5 (Kiro)": {
      category: "Cloud Reference (MiniMax)",
      intro: "MiniMax M2.5 as a cost-effective cloud reference via Kiro CLI.",
      expectation: "Tests the budget cloud claim (0.25× credits): expected are competitive coding and praxis scores with moderate reasoning overhead."
    },
    "deepseek-3.2 (Kiro)": {
      category: "Cloud MoE Reference (DeepSeek)",
      intro: "DeepSeek V3.2 via Kiro CLI as a reference for efficient open-frontier architectures.",
      expectation: "Tests DeepSeek's reputation as a price-performance champion in math, algorithmics, and code synthesis."
    },
    "kimi-k3 (Kiro, high)": {
      category: "Cloud Reference (Moonshot AI)",
      intro: "Moonshot AI's Kimi K3 with high reasoning effort via Kiro CLI.",
      expectation: "Tests Moonshot's high-effort reasoning claim: expected is maximum depth on complex logic and math – while tracking latency and credit consumption."
    },
    "NVIDIA-Nemotron-3.5-Lightning-30B-A3B-oQ4e-mtp": {
      category: "Mamba-MoE Hybrid + MTP",
      intro: "NVIDIA's 30B-A3B hybrid model (52 Mamba-Attention-MoE layers) with Multi-Token Prediction (MTP) in oQ4e quantization.",
      expectation: "Tests NVIDIA's speed and KV-cache claim in the 30B tier: expected are flat RAM usage up to 128k, 250+ tok/s decode with MTP, and a strong quality boost in thinking mode."
    },
    "Devstral-Small-2-24B-Instruct-2512-mixed46-mlx": {
      category: "24B Dense Coder (Mistral)",
      intro: "Mistral AI's compact 24B coding specialist (mistral3 dense) in mixed 4/6-bit MLX quantization without thinking mode.",
      expectation: "Tests Mistral's pure non-thinking approach for code and math: expected are solid short-context answers and high batch scaling on a compact 15 GB footprint."
    }
  },
  conclusions_en: {
    "claude-opus-5.5 (Kiro)": {
      claimStatus: "Fulfilled",
      claimNote: "Leads the cloud field as expected with 94.2% avg across standard benchmarks and 27/27 (100%) in the praxis suite (0 cutoffs); sole dip is HumanEval (86.6%).",
      efficiency: "Top quality at elevated credit usage (~131 credits across 8 benchmarks); best reserved for complex escalations rather than high-volume tasks.",
      useCases: ["Complex architecture & concurrency reviews", "End-to-end multi-file coding", "Quality reference & second opinion"]
    },
    "claude-sonnet-5.5 (Kiro)": {
      claimStatus: "Fulfilled",
      claimNote: "Delivers near-Opus quality at 92.4% avg and 26/27 (96.3%) praxis score in significantly less runtime (38.2m total).",
      efficiency: "Strong balance of quality, speed, and cost (~88 credits total, ~33% cheaper than Opus at nearly identical praxis accuracy).",
      useCases: ["Daily cloud all-rounder & code reviews", "Fast refactoring & bugfixing", "Balanced agent orchestrator"]
    },
    "claude-haiku-5.5 (Kiro)": {
      claimStatus: "Exceeded",
      claimNote: "Outperforms compact-tier expectations by a wide margin: 91.4% avg (94.5% LiveCodeBench) and 25/27 (92.6%) in the praxis suite.",
      efficiency: "Unrivaled cloud price-performance winner: only ~6.6 credits across all 8 benchmarks (~20× cheaper than Opus, ~67× cheaper than GPT-5.6 Terra).",
      useCases: ["High-frequency agent subtasks & CI checks", "Low-cost fallback to local models", "Fast coding & JSON pipelines"]
    },
    "gpt-5.6-terra (Kiro)": {
      claimStatus: "Partially Fulfilled",
      claimNote: "Strong in standard benchmarks (90.8% avg, 93.5% LiveCodeBench), but drops in the praxis suite (23/27, 85.2%) due to token-budget and detail misses.",
      efficiency: "Very high credit usage (~443 credits total) relative to praxis output – significantly costlier per point than the Claude family.",
      useCases: ["Algorithmics & math (GSM8K)", "Standalone tasks without tight token limits"]
    },
    "gpt-5.6-luna (Kiro)": {
      claimStatus: "Partially Fulfilled",
      claimNote: "Solid 89.4% avg in standard benchmarks at fast runtime (35.9m), but finishes last in the cloud praxis suite (16/27, 59.3%) with 2 cutoffs.",
      efficiency: "At ~126 credits nearly as expensive as Claude Opus 5.5 (~131 credits), while delivering noticeably lower praxis reliability.",
      useCases: ["Fast standard QA & simple classification", "Not recommended for complex multi-step coding"]
    },
    "deepseek-3.2 (Kiro)": {
      claimStatus: "Partially Fulfilled",
      claimNote: "Strong math (98.0% GSM8K) and 24/27 (88.9%) praxis score, but trails in coding benchmarks (78.7% overall avg) and runs much slower (189.5m).",
      efficiency: "Moderate credit spend (~116 credits), but high runtime-to-score ratio compared to Haiku or Sonnet.",
      useCases: ["Math & logical word problems", "Low-cost second opinion on praxis tasks"]
    },
    "glm-5 (Kiro)": {
      claimStatus: "Partially Fulfilled",
      claimNote: "Strong on GSM8K (97.0%) and praxis suite (25/27, 92.6%), but trails Western cloud tiers on LiveCodeBench (77.0%) and SafetyBench (76.0%).",
      efficiency: "Relatively high credit spend (~219 credits) at 100.2m runtime – weaker price-performance than Claude Sonnet/Haiku.",
      useCases: ["Solid praxis assistance & math", "Alternative cloud reference"]
    },
    "minimax-m2.5 (Kiro)": {
      claimStatus: "Partially Fulfilled",
      claimNote: "Good baseline in standard benchmarks (83.0% avg) and praxis (24/27, 88.9%), but drops on LiveCodeBench (61.5%) with long thinking times (123.4m).",
      efficiency: "Mid-range credit spend (~111 credits), but weaker speed-to-score ratio than compact peers.",
      useCases: ["General text & knowledge tasks", "Less suited for demanding algorithmic coding"]
    },
    "kimi-k3 (Kiro, high)": {
      claimStatus: "Fulfilled",
      claimNote: "Delivers on the high-effort reasoning claim with 92.1% avg across standard benchmarks and 26/27 (96.3%) in the praxis suite.",
      efficiency: "Extremely high credit consumption (~623 credits in high-effort mode) – high quality, economically viable only for targeted hard cases.",
      useCases: ["Complex reasoning & logic analysis", "Deep code audits without budget/time pressure"]
    },
    "Qwen3.8-Flash-Next-oQ4e-mtp": {
      claimStatus: "Exceeded",
      claimNote: "Engram + sparse MoE claim fully validated: 93.3% Best-of avg, 27/27 (100%) praxis suite (with effort=low), and fastest 128k heavyweight (45.6s TTFT / 67.5 tok/s). Note: default think hits 4 cutoffs; effort=low resolves all.",
      efficiency: "Best overall package of frontier quality and long-context speed in the 80 GB class (~73–79 GB RAM); beats several cloud references.",
      useCases: ["Primary local model on 128 GB Macs for large codebases (64k–128k)", "Complex refactoring & bugfixing (with effort=low)", "Offline alternative to Claude Sonnet"]
    },
    "Ornith-1.5-122B-oQ4e-mtp": {
      claimStatus: "Fulfilled",
      claimNote: "Confirms the self-play coding profile with 91.5% Best-of avg and 26/27 (96.3%) praxis score (0 cutoffs). Weakness: 128k decode drops to 36.6 tok/s.",
      efficiency: "Very high quality per token up to 32k context (~73–77 GB RAM), overtaken in speed from 64k onward by Qwen 3.8 Flash Next.",
      useCases: ["Quality flagship for complex tasks up to 32k context", "Offline multi-file coding & reviews"]
    },
    "gpt-oss-120b-MXFP4-Q8": {
      claimStatus: "Partially Fulfilled",
      claimNote: "Strong 89.2% Best-of avg in standard benchmarks and tiny KV growth (+4.7 GB), but trails Qwen/Ornith/Gemma in the praxis suite (22/27, 81.5%).",
      efficiency: "Solid 64 GB heavyweight (~59–64 GB RAM) with strong hallucination discipline, but modest 128k decode (40.3 tok/s) for its size.",
      useCases: ["Factuality & compliance tasks on 64–96 GB Macs", "When strict format/refusal discipline outweighs peak coding"]
    },
    "Qwen3-Coder-Next-MLX-4bit": {
      claimStatus: "Partially Fulfilled",
      claimNote: "Meets long-context worker speed claims (58.0 tok/s @ 128k, +3.78 GB KV, 306.4 tok/s 8x batch), but lags without thinking on standard benchmarks (80.5% avg) and praxis (20/27, 74.1%).",
      efficiency: "Very strong pure no-think throughput for its 43 GB footprint, though outperformed in quality by smaller MoEs like Qwen 3.6 35B-A3B.",
      useCases: ["Fast no-think code completions & simple patches", "Batching worker on 48–64 GB RAM"]
    },
    "NVIDIA-Nemotron-3.5-Bolt-74B-A9B-MLX-4bit": {
      claimStatus: "Fulfilled",
      claimNote: "Confirms Mamba2 hybrid benefits: only +3.89 GB KV growth up to 128k, highest 8x batch speedup (3.81× to 230.6 tok/s), and strong 89.5% Best-of avg.",
      efficiency: "Great long-context memory profile (~45.5–49.4 GB RAM), though slower at 1k single-stream than 35B MoEs.",
      useCases: ["Parallel batch workloads with long context on 64–96 GB Macs", "Hybrid alternative in the 48 GB tier"]
    },
    "Llama-3.3-70B-Instruct-4bit": {
      claimStatus: "Not Fulfilled",
      claimNote: "Highlights classic 70B dense limits without MoE: 76.8% avg, 20/27 (74.1%) praxis, +40.0 GB KV explosion to 77.8 GB @ 128k, and collapse to 5.4 tok/s.",
      efficiency: "Weakest speed-to-RAM ratio in the entire field; modern 26B–35B MoEs outperform it on both quality and throughput.",
      useCases: ["Historical dense baseline only", "Not recommended for modern local workflows"]
    },
    "gemma-4-31B-it-oQ4e-mtp": {
      claimStatus: "Fulfilled",
      claimNote: "Highest standard-benchmark average of all tested models (94.3% Best-of avg, 95.0% LiveCodeBench) and 26/27 (96.3%) praxis – but drops sharply past 32k context (15.1 tok/s & +18.8 GB KV @ 128k).",
      efficiency: "Peak local intelligence on ~21 GB base RAM for short/medium contexts (≤32k); unsuitable for 128k or heavy batching.",
      useCases: ["Complex single tasks & code audits up to 32k context", "High-accuracy local model on 32–48 GB Macs"]
    },
    "gemma-4-26B-A4B-it-oQ4e-mtp": {
      claimStatus: "Exceeded",
      claimNote: "Strong 92.9% Best-of avg (94.0% LiveCodeBench) with only 4B active parameters, 16.4–23.6 GB RAM, and 332.7 tok/s 8x batch. Slightly softer in praxis (20/27, 74.1%).",
      efficiency: "Outstanding intelligence-to-RAM ratio for standard coding and knowledge on 32 GB Macs.",
      useCases: ["Efficient daily coder on 32 GB systems", "Parallel batch requests with high code quality"]
    },
    "Qwen3.6-35B-A3B-oQ4e-mtp": {
      claimStatus: "Exceeded",
      claimNote: "Hits the local sweetspot: 90.7% Best-of avg, 24/27 (88.9%) praxis, fastest 128k decode in the entire field (111.3 tok/s), and 374.0 tok/s 8x batch on 21.6–26.0 GB RAM.",
      efficiency: "Best all-round balance of speed, long-context stability, and quality in the 32 GB segment.",
      useCases: ["Primary everyday agent on 32–64 GB Macs", "Fast long-context sessions up to 128k", "Multi-agent / continuous batching"]
    },
    "Ornith-1.5-35B-A3B-oQ4e-mtp": {
      claimStatus: "Fulfilled",
      claimNote: "Very strong praxis suite score (25/27, 92.6%), 88.3% Best-of avg, 90.8 tok/s @ 128k, and 389.7 tok/s 8x batch with +3.65 GB KV growth.",
      efficiency: "Excellent praxis-focused twin to Qwen 3.6 35B-A3B with an even higher praxis hit rate.",
      useCases: ["Agentic coding & bugfixing on 32 GB Macs", "Fast worker in a dual-model setup"]
    },
    "Qwen3.8-27B-oQ4e-mtp": {
      claimStatus: "Fulfilled",
      claimNote: "High knowledge accuracy (92.1% Best-of avg) and strong praxis score (25/27, 92.6% with effort=low). Dense penalty: 46.7 tok/s @ 128k and long thinking runtime (783m total).",
      efficiency: "High quality on 32–48 GB Macs, but noticeably slower than 35B-A3B MoEs – best operated with effort=low or no-think.",
      useCases: ["Knowledge & language-heavy tasks up to 32k", "With effort=low as a precise code reviewer"]
    },
    "Inkling-2-Mini-oQ4e-mtp": {
      claimStatus: "Exceeded",
      claimNote: "Praxis suite surprise: scores 27/27 (100%) in no-think mode and 90.8% Best-of avg on just 18.2–23.7 GB RAM at 89.5 tok/s @ 128k.",
      efficiency: "Sluggish in default think due to loop overhead (2 cutoffs), but delivers an exceptional quality-to-RAM ratio in no-think or effort=low.",
      useCases: ["Versatile all-rounder for 32 GB Macs (in no-think mode)", "Tool calling, JSON schema & praxis automation"]
    },
    "gpt-oss-20b-MXFP4-Q8": {
      claimStatus: "Fulfilled",
      claimNote: "Minimal KV growth (+3.32 GB to 14.6 GB @ 128k), very low latency (120 tok/s @ 1k, 294 tok/s @ 8x), and solid 86.8% Best-of avg / 23/27 (85.2%) praxis.",
      efficiency: "Excellent speed per GB of RAM in the 16–24 GB segment.",
      useCases: ["Fast low-latency assistant for 16–24 GB Macs", "Lightweight secondary worker alongside a large model"]
    },
    "Groot-19B-A3B-261023-oQ4e-fp16-mtp": {
      claimStatus: "Fulfilled",
      claimNote: "High speed (194 tok/s @ 1k, 107.2 tok/s @ 128k, 374.8 tok/s @ 8x) on 13.5–17.0 GB RAM with 83.2% Best-of avg and 22/27 (81.5%) praxis.",
      efficiency: "Very fast MoE for 24 GB systems, though trailing Gemma 4 26B-A4B and Qwen 3.6 35B-A3B in quality depth.",
      useCases: ["Fast code synthesis on 24 GB Macs", "High-throughput batching under tight RAM"]
    },
    "Mistral-Small-3.2-24B-Instruct-2506-MLX-4bit": {
      claimStatus: "Partially Fulfilled",
      claimNote: "Very fast on short-context runs (25m total), but trails newer models with 71.5% avg, sharp 128k drop (12.1 tok/s), and +20.0 GB KV growth.",
      efficiency: "Technically superseded by compact MoEs like Qwen 3.6 35B-A3B or Gemma 4 26B-A4B.",
      useCases: ["Simple short-context text tasks", "Fallback for pure Mistral compatibility"]
    },
    "Muse-Glimmer-30B-oQ4e": {
      claimStatus: "Fulfilled",
      claimNote: "Strong 89.6% Best-of avg, 24/27 (88.9%) praxis, and tiny KV growth (+1.85 GB), but extremely slow decode without MTP (25.9 tok/s @ 1k, 21.6 tok/s @ 128k).",
      efficiency: "High quality on 24–32 GB Macs, losing interactivity due to missing MTP.",
      useCases: ["Asynchronous background jobs without latency pressure", "Non-MTP quality baseline"]
    },
    "gemma-4-12B-it-oQ4e-mtp": {
      claimStatus: "Exceeded",
      claimNote: "Impressive 91.1% avg across standard benchmarks and 24/27 (88.9%) praxis on just 8.4–15.8 GB RAM plus 265.7 tok/s in 8x batching.",
      efficiency: "Top recommendation for 16–24 GB Macs: combines strong coding and knowledge scores with a compact footprint.",
      useCases: ["Primary model for 16–24 GB MacBooks", "Mobile offline development"]
    },
    "Qwen3.8-9B-Distill-uncensored-heretic-oQ4e-mtp": {
      claimStatus: "Partially Fulfilled",
      claimNote: "Extremely fast (260.7 tok/s @ 1k, 557.7 tok/s @ 8x) and tiny (6.8–12.5 GB RAM), reaching 81.5% Best-of avg, but drops in praxis (17/27, 63.0%) due to cutoffs and coding gaps.",
      efficiency: "Very high speed per GB, but noticeably below the 12B–26B class in quality.",
      useCases: ["Ultra-compact 16 GB setups", "Simple text/classification tasks at max speed"]
    },
    "gemma-4-E4B-it-oQ4e-mtp": {
      claimStatus: "Fulfilled",
      claimNote: "Fastest model in 8x batching (592.4 tok/s) on tiny 5.3–10.0 GB RAM; 73.1% avg and 18/27 (66.7%) praxis realistically mark the edge lower bound.",
      efficiency: "Ideal as an ultra-light edge worker, though too small for demanding coding.",
      useCases: ["Edge devices & 8–16 GB RAM", "Simple routing, classification & JSON extraction"]
    },
    "NVIDIA-Nemotron-3.5-Lightning-30B-A3B-oQ4e-mtp": {
      claimStatus: "Fulfilled",
      claimNote: "Validates the high-speed Mamba-MoE claim: 254.0 tok/s @ 128k with only +1.8 GB KV growth (22.5 → 24.3 GB), 371.7 tok/s in 8x batch, and 87.7% avg in think mode (vs 70.9% no-think). Praxis suite: 7/11 (think) / 5/11 (no-think).",
      efficiency: "Outstanding throughput up to 128k on 32 GB Macs, though trailing Qwen 3.6 35B-A3B on the practical suite and hitting 60 cutoffs @ 32k on LiveCodeBench (think).",
      useCases: ["Very fast long-context generation up to 128k on 32 GB Macs", "Batching worker and standard coding in think mode"]
    },
    "Devstral-Small-2-24B-Instruct-2512-mixed46-mlx": {
      claimStatus: "Partially Fulfilled",
      claimNote: "Strong on GSM8K (96.0%), ARC-C (90.5%), HumanEval (84.1%), and 8x batch scaling (6.31x to 224.1 tok/s), but drops sharply at 128k (13.3 tok/s, 208.8s TTFT), MMLU-Pro (47.0%), and on the practical suite (4/11).",
      efficiency: "Compact 15.3 GB footprint for short prompts, but outperformed at long context and agentic workflows by modern 26B–35B MoEs.",
      useCases: ["Short-context code and math tasks without thinking overhead", "Batch processing under tight base RAM"]
    }
  }
};
