#!/usr/bin/env python3
"""Generate 6 clean 16:9 (1200x675) SVG charts for the LinkedIn series from verified data."""

from __future__ import annotations

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "dist" / "linkedin_charts"

BG = "#0F1115"
CARD = "#171A21"
BORDER = "#2A303C"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
ACCENT = "#34D399"
CLOUD = "#60A5FA"
WARN = "#FBBF24"
RED = "#F87171"
PURPLE = "#A78BFA"


def svg_header(title: str, subtitle: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" width="1200" height="675" style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:{BG};">
  <rect width="1200" height="675" fill="{BG}" />
  <rect x="28" y="24" width="1144" height="627" rx="18" fill="{CARD}" stroke="{BORDER}" stroke-width="1.5" />
  <text x="64" y="78" fill="{TEXT}" font-size="28" font-weight="700">{escape(title)}</text>
  <text x="64" y="108" fill="{MUTED}" font-size="16">{escape(subtitle)}</text>
'''


def svg_footer() -> str:
    return f'  <text x="64" y="628" fill="{MUTED}" font-size="13">Quelle: Mac Studio M5 Max (128 GB, oMLX) vs. Cloud (kiro-cli) · github.com/pepebe86/LLM-research</text>\n</svg>\n'


def chart_01_lokal_vs_cloud() -> str:
    rows = [
        ("Gemma 4 31B (Lokal, Think)", 94.3, 96.3, False),
        ("Claude Opus 5.5 (Cloud)", 94.2, 100.0, True),
        ("Qwen 3.8 Flash Next (Lokal, effort=low)", 93.3, 100.0, False),
        ("Gemma 4 26B-A4B (Lokal, MoE)", 92.9, 88.9, False),
        ("Claude Sonnet 5.5 (Cloud)", 92.4, 97.1, True),
        ("Kimi K3 (Cloud, high)", 92.1, 96.3, True),
        ("Claude Haiku 5.5 (Cloud)", 91.4, 94.1, True),
        ("Inkling 2 Mini (Lokal, No-Think)", 90.8, 100.0, False),
        ("Qwen 3.6 35B-A3B (Lokal, MoE)", 90.7, 92.6, False),
    ]
    out = [svg_header(
        "Teil 1: Lokal (oMLX) vs. Cloud-Frontier",
        "8 Standard-Benchmarks (Ø %) vs. Praxis-Suite (% Punkte) — Mac Studio M5 Max 128 GB"
    )]
    # Legend
    out.append(f'<rect x="64" y="128" width="14" height="14" rx="3" fill="{ACCENT}" />')
    out.append(f'<text x="86" y="140" fill="{TEXT}" font-size="14">Lokal (oMLX) · Benchmark-Ø</text>')
    out.append(f'<rect x="290" y="128" width="14" height="14" rx="3" fill="{CLOUD}" />')
    out.append(f'<text x="312" y="140" fill="{TEXT}" font-size="14">Cloud (Kiro) · Benchmark-Ø</text>')
    out.append(f'<rect x="520" y="128" width="14" height="14" rx="3" fill="{WARN}" />')
    out.append(f'<text x="542" y="140" fill="{TEXT}" font-size="14">Praxis-Suite (%)</text>')

    start_y = 176
    row_h = 46
    x0 = 370
    max_w = 720
    for i, (name, avg, prax, is_cloud) in enumerate(rows):
        y = start_y + i * row_h
        col = CLOUD if is_cloud else ACCENT
        w1 = (avg / 100.0) * max_w
        w2 = (prax / 100.0) * max_w
        out.append(f'<text x="{x0 - 16}" y="{y + 16}" text-anchor="end" fill="{TEXT}" font-size="14.5" font-weight="600">{escape(name)}</text>')
        out.append(f'<rect x="{x0}" y="{y}" width="{max_w}" height="12" rx="4" fill="#232834" />')
        out.append(f'<rect x="{x0}" y="{y}" width="{w1:.1f}" height="12" rx="4" fill="{col}" />')
        out.append(f'<text x="{x0 + w1 + 8:.1f}" y="{y + 11}" fill="{col}" font-size="12.5" font-weight="700">{avg:.1f}%</text>')
        out.append(f'<rect x="{x0}" y="{y + 15}" width="{max_w}" height="10" rx="4" fill="#232834" />')
        out.append(f'<rect x="{x0}" y="{y + 15}" width="{w2:.1f}" height="10" rx="4" fill="{WARN}" opacity="0.9" />')
        out.append(f'<text x="{x0 + w2 + 8:.1f}" y="{y + 24}" fill="{WARN}" font-size="12" font-weight="700">{prax:.1f}%</text>')

    out.append(svg_footer())
    return "".join(out)


def chart_02_ram_tiers() -> str:
    rows = [
        ("Gemma 4 E4B (Edge)", 5.3, 10.0, 82.0, "291.8 tok/s @ 1k"),
        ("Gemma 4 12B (≤ 16 GB)", 8.4, 15.8, 91.1, "Bestes LLM < 16 GB"),
        ("GPT-OSS 20B (Low-Latency)", 11.3, 14.6, 85.1, "+2.85 GB KV bis 128k"),
        ("Inkling 2 Mini (No-Think)", 18.2, 23.7, 90.8, "27/27 Praxis · 89.5 tok/s"),
        ("Gemma 4 26B-A4B (MoE)", 16.7, 23.6, 92.9, "Schnell & sparsam @ 128k"),
        ("Qwen 3.6 35B-A3B (MoE)", 21.6, 26.0, 90.7, "111.3 tok/s @ 128k"),
        ("Gemma 4 31B (Dense ≤ 32k)", 21.1, 39.8, 94.3, "94.3% Ø (13.3 tok/s @ 128k)"),
    ]
    out = [svg_header(
        "Teil 2: Lokale LLMs für 16 GB & 32 GB RAM",
        "Speicherbedarf (1k Basis → 128k Peak) und gemessener Benchmark-Ø (%)"
    )]
    x0, max_w = 320, 420
    for i, (name, r1, r128, avg, note) in enumerate(rows):
        y = 168 + i * 60
        w1 = (r1 / 45.0) * max_w
        w128 = (r128 / 45.0) * max_w
        out.append(f'<text x="{x0 - 16}" y="{y + 18}" text-anchor="end" fill="{TEXT}" font-size="15" font-weight="600">{escape(name)}</text>')
        out.append(f'<rect x="{x0}" y="{y + 4}" width="{max_w}" height="18" rx="5" fill="#232834" />')
        out.append(f'<rect x="{x0}" y="{y + 4}" width="{w128:.1f}" height="18" rx="5" fill="{CLOUD}" opacity="0.45" />')
        out.append(f'<rect x="{x0}" y="{y + 4}" width="{w1:.1f}" height="18" rx="5" fill="{ACCENT}" />')
        out.append(f'<text x="{x0 + w128 + 10:.1f}" y="{y + 18}" fill="{TEXT}" font-size="13" font-weight="700">{r1:.1f} → {r128:.1f} GB</text>')
        out.append(f'<text x="890" y="{y + 18}" fill="{WARN}" font-size="15" font-weight="700">{avg:.1f}% Ø</text>')
        out.append(f'<text x="975" y="{y + 18}" fill="{MUTED}" font-size="13">{escape(note)}</text>')
    # 16 GB & 32 GB reference lines
    for gb, lbl in [(16, "16 GB"), (32, "32 GB")]:
        lx = x0 + (gb / 45.0) * max_w
        out.append(f'<line x1="{lx:.1f}" y1="150" x2="{lx:.1f}" y2="575" stroke="{RED}" stroke-width="1.5" stroke-dasharray="5,4" />')
        out.append(f'<text x="{lx:.1f}" y="142" text-anchor="middle" fill="{RED}" font-size="12" font-weight="700">{lbl}</text>')
    out.append(svg_footer())
    return "".join(out)


def chart_03_cloud_economics() -> str:
    rows = [
        ("Claude Haiku 5.5", 6.92, 91.4, "94.1% Praxis"),
        ("Claude Sonnet 5.5", 92.82, 92.4, "97.1% Praxis"),
        ("MiniMax M2.5", 112.36, 83.0, "88.2% Praxis"),
        ("DeepSeek V3.2", 116.00, 78.8, "7/11 Praxis"),
        ("GPT-5.6 Luna", 127.35, 89.4, "70.6% Praxis"),
        ("Claude Opus 5.5", 137.39, 94.2, "100% Praxis"),
        ("GLM-5", 221.31, 81.5, "9/11 Praxis"),
        ("GPT-5.6 Terra", 446.94, 90.8, "76.5% Praxis"),
        ("Kimi K3 (high)", 622.66, 92.1, "96.3% Praxis"),
    ]
    out = [svg_header(
        "Teil 3: Cloud-KI – Preis (Credits) vs. Qualität",
        "Kiro-Credits für alle 8 Standard-Benchmarks im Vergleich zu Benchmark-Ø und Praxis-Suite"
    )]
    x0, max_w = 240, 660
    for i, (name, cred, avg, prax) in enumerate(rows):
        y = 165 + i * 48
        w = (cred / 650.0) * max_w
        col = ACCENT if cred < 20 else (CLOUD if cred < 150 else RED)
        out.append(f'<text x="{x0 - 14}" y="{y + 18}" text-anchor="end" fill="{TEXT}" font-size="15" font-weight="600">{escape(name)}</text>')
        out.append(f'<rect x="{x0}" y="{y + 4}" width="{max_w}" height="18" rx="5" fill="#232834" />')
        out.append(f'<rect x="{x0}" y="{y + 4}" width="{max(6, w):.1f}" height="18" rx="5" fill="{col}" />')
        out.append(f'<text x="{x0 + max(6, w) + 10:.1f}" y="{y + 18}" fill="{TEXT}" font-size="13.5" font-weight="700">{cred:.1f} Cr</text>')
        out.append(f'<text x="1020" y="{y + 18}" fill="{WARN}" font-size="13.5" font-weight="700">{avg:.1f}% Ø · {escape(prax)}</text>')
    out.append(svg_footer())
    return "".join(out)


def chart_04_thinking_tax() -> str:
    pairs = [
        ("Qwen 3.8 Flash Next", "Default Think: 6/11 Praxis (18.4m)", 54.5, "effort=low: 11/11 Praxis (4.1m)", 100.0),
        ("Inkling 2 Mini", "Default Think: Pool-/Loop-Overhead", 75.0, "No-Think (v0.8.4): 11/11 Praxis (3.7m)", 100.0),
        ("Qwen 3.8 27B (Praxis)", "Default Think: 7/11 Praxis (24.3m)", 63.6, "effort=low: 9/11 Praxis (10.1m)", 81.8),
        ("Qwen 3.8 27B (8 Benches)", "Think: 785.8m (13h, 91.6% Ø)", 91.6, "No-Think: 57.8m (13.6x faster, 80.5% Ø)", 80.5),
    ]
    out = [svg_header(
        "Teil 4: Die Thinking-Tax-Falle",
        "Warum unbegrenztes Default-Reasoning in Endlos-Loops & Cutoffs endet — und wie Budgetierung hilft"
    )]
    x0, max_w = 270, 560
    for i, (model, l1, v1, l2, v2) in enumerate(pairs):
        y = 175 + i * 105
        w1 = (v1 / 100.0) * max_w
        w2 = (v2 / 100.0) * max_w
        out.append(f'<text x="{x0 - 16}" y="{y + 28}" text-anchor="end" fill="{TEXT}" font-size="16" font-weight="700">{escape(model)}</text>')
        out.append(f'<rect x="{x0}" y="{y}" width="{w1:.1f}" height="22" rx="5" fill="{RED}" opacity="0.85" />')
        out.append(f'<text x="{x0 + w1 + 10:.1f}" y="{y + 16}" fill="{RED}" font-size="13.5" font-weight="600">{escape(l1)}</text>')
        out.append(f'<rect x="{x0}" y="{y + 30}" width="{w2:.1f}" height="22" rx="5" fill="{ACCENT}" />')
        out.append(f'<text x="{x0 + w2 + 10:.1f}" y="{y + 46}" fill="{ACCENT}" font-size="13.5" font-weight="700">{escape(l2)}</text>')
    out.append(svg_footer())
    return "".join(out)


def chart_05_long_context() -> str:
    rows = [
        ("Qwen 3.6 35B-A3B (MoE)", 181.2, 104.1, "+4.5 GB KV", True),
        ("Groot 19B-A3B (MoE)", 191.5, 99.4, "+3.5 GB KV", True),
        ("Inkling 2 Mini (Loop-MoE)", 134.8, 89.5, "+5.5 GB KV", True),
        ("Qwen 3.8 Flash Next (MoE)", 91.8, 67.5, "+6.2 GB KV", True),
        ("Nemotron 3.5 Bolt (Mamba-MoE)", 67.2, 49.4, "+3.9 GB KV · 3.81x Batch", True),
        ("Gemma 4 31B (Dense)", 43.2, 13.3, "+18.7 GB KV!", False),
        ("Llama 3.3 70B (Dense)", 11.0, 5.4, "+40.0 GB KV!", False),
    ]
    out = [svg_header(
        "Teil 5: 128k Langkontext — MoE/Hybrid vs. Dense",
        "Token Generation (tok/s) bei 1k vs. 128k Kontext & KV-Cache-Wachstum"
    )]
    x0, max_w = 300, 540
    for i, (name, t1, t128, kv, is_moe) in enumerate(rows):
        y = 170 + i * 62
        w1 = (t1 / 200.0) * max_w
        w128 = (t128 / 200.0) * max_w
        col = ACCENT if is_moe else RED
        out.append(f'<text x="{x0 - 16}" y="{y + 22}" text-anchor="end" fill="{TEXT}" font-size="14.5" font-weight="600">{escape(name)}</text>')
        out.append(f'<rect x="{x0}" y="{y}" width="{w1:.1f}" height="14" rx="4" fill="{CLOUD}" opacity="0.6" />')
        out.append(f'<text x="{x0 + w1 + 8:.1f}" y="{y + 12}" fill="{CLOUD}" font-size="12">{t1:.1f} tok/s @ 1k</text>')
        out.append(f'<rect x="{x0}" y="{y + 18}" width="{w128:.1f}" height="16" rx="4" fill="{col}" />')
        out.append(f'<text x="{x0 + w128 + 8:.1f}" y="{y + 31}" fill="{col}" font-size="13" font-weight="700">{t128:.1f} tok/s @ 128k ({escape(kv)})</text>')
    out.append(svg_footer())
    return "".join(out)


def chart_06_bench_vs_praxis() -> str:
    rows = [
        ("Claude Opus 5.5 (Cloud)", 94.2, 100.0, "0 Cutoffs · Referenz"),
        ("Qwen 3.8 Flash Next (effort=low)", 93.3, 100.0, "27/27 Praxis"),
        ("Inkling 2 Mini (No-Think)", 90.8, 100.0, "27/27 Praxis Überraschung"),
        ("GPT-5.6 Terra (Cloud)", 90.8, 76.5, "Over-Refusal & Formatfehler"),
        ("Groot 19B-A3B (Lokal)", 86.1, 58.8, "93% LCB, aber Agenten-Schwäche"),
        ("Mistral Small 3.2 24B (Lokal)", 71.5, 45.5, "Nur 5/11 Praxis-Cases"),
    ]
    out = [svg_header(
        "Teil 6: Standard-Benchmarks vs. echte Engineering-Praxis",
        "Warum ein hoher Benchmark-Schnitt (Ø %) noch keine Agenten-Zuverlässigkeit garantiert"
    )]
    x0, max_w = 300, 560
    for i, (name, b_avg, p_pct, note) in enumerate(rows):
        y = 175 + i * 70
        w1 = (b_avg / 100.0) * max_w
        w2 = (p_pct / 100.0) * max_w
        gap_col = RED if (b_avg - p_pct) > 10 else ACCENT
        out.append(f'<text x="{x0 - 16}" y="{y + 24}" text-anchor="end" fill="{TEXT}" font-size="15" font-weight="600">{escape(name)}</text>')
        out.append(f'<rect x="{x0}" y="{y}" width="{w1:.1f}" height="15" rx="4" fill="{CLOUD}" />')
        out.append(f'<text x="{x0 + w1 + 8:.1f}" y="{y + 12}" fill="{CLOUD}" font-size="12.5" font-weight="700">{b_avg:.1f}% Benchmarks</text>')
        out.append(f'<rect x="{x0}" y="{y + 19}" width="{w2:.1f}" height="15" rx="4" fill="{gap_col}" />')
        out.append(f'<text x="{x0 + w2 + 8:.1f}" y="{y + 31}" fill="{gap_col}" font-size="12.5" font-weight="700">{p_pct:.1f}% Praxis ({escape(note)})</text>')
    out.append(svg_footer())
    return "".join(out)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    charts = {
        "01_lokal_vs_cloud.svg": chart_01_lokal_vs_cloud(),
        "02_ram_tiers.svg": chart_02_ram_tiers(),
        "03_cloud_economics.svg": chart_03_cloud_economics(),
        "04_thinking_tax.svg": chart_04_thinking_tax(),
        "05_long_context_arch.svg": chart_05_long_context(),
        "06_bench_vs_praxis.svg": chart_06_bench_vs_praxis(),
    }
    for fname, content in charts.items():
        (OUT_DIR / fname).write_text(content, encoding="utf-8")
        print("Wrote", OUT_DIR / fname)


if __name__ == "__main__":
    main()
