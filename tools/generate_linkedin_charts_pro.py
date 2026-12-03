#!/usr/bin/env python3
"""Render high-gloss 2x Retina (2400x1350) editorial LinkedIn infographics via HTML/CSS + headless Chrome."""

from __future__ import annotations

import subprocess
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "dist" / "linkedin_charts"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

BASE_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1200px;
    height: 675px;
    overflow: hidden;
    background: #090B10;
    color: #F8FAFC;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
    position: relative;
  }
  .bg-glow-1 {
    position: absolute; top: -180px; left: -120px; width: 620px; height: 620px;
    background: radial-gradient(circle, rgba(16,185,129,0.16) 0%, rgba(16,185,129,0) 70%);
    pointer-events: none;
  }
  .bg-glow-2 {
    position: absolute; bottom: -220px; right: -100px; width: 680px; height: 680px;
    background: radial-gradient(circle, rgba(59,130,246,0.16) 0%, rgba(59,130,246,0) 70%);
    pointer-events: none;
  }
  .frame {
    position: relative;
    z-index: 1;
    width: 1144px;
    height: 627px;
    margin: 24px 28px;
    padding: 30px 36px 24px;
    border-radius: 22px;
    background: linear-gradient(165deg, rgba(24,28,38,0.92) 0%, rgba(15,18,25,0.96) 100%);
    border: 1px solid rgba(255,255,255,0.09);
    box-shadow: 0 24px 60px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.08);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 24px;
  }
  .eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #34D399;
    margin-bottom: 6px;
  }
  .eyebrow-dot {
    width: 7px; height: 7px; border-radius: 50%;
    background: #34D399;
    box-shadow: 0 0 10px #34D399;
  }
  h1 {
    font-size: 27px;
    font-weight: 750;
    letter-spacing: -0.02em;
    line-height: 1.15;
    color: #F8FAFC;
  }
  .sub {
    margin-top: 5px;
    font-size: 13.5px;
    color: #94A3B8;
  }
  .kpis {
    display: flex;
    gap: 12px;
    flex-shrink: 0;
  }
  .kpi {
    padding: 10px 15px;
    border-radius: 14px;
    background: rgba(255,255,255,0.035);
    border: 1px solid rgba(255,255,255,0.08);
    min-width: 138px;
  }
  .kpi-lbl {
    font-size: 10.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94A3B8;
  }
  .kpi-val {
    margin-top: 2px;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
  }
  .kpi-sub {
    font-size: 11px;
    color: #CBD5E1;
    margin-top: 1px;
  }
  .footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11.5px;
    color: #64748B;
    border-top: 1px solid rgba(255,255,255,0.06);
    padding-top: 11px;
  }
  .footer strong { color: #94A3B8; font-weight: 600; }
"""


def render_html_to_png(html: str, name: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    html_path = OUT_DIR / f"{name}.html"
    png_path = OUT_DIR / f"{name}.png"
    html_path.write_text(html, encoding="utf-8")
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            f"--screenshot={png_path}",
            "--window-size=1200,675",
            "--force-device-scale-factor=2",
            "--hide-scrollbars",
            f"file://{html_path}",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    html_path.unlink(missing_ok=True)
    return png_path


def build_chart_01() -> str:
    rows = [
        ("Claude Opus 5.5", 97.1, True),
        ("Qwen 3.8 Flash Next", 96.7, False),
        ("Inkling 2 Mini", 95.4, False),
        ("Kimi K3", 94.2, True),
        ("Claude Haiku 5.5", 92.0, True),
        ("Gemma 4 31B", 89.7, False),
        ("Nemotron 3.5 Bolt", 87.4, False),
        ("GLM-5", 87.1, True),
        ("GPT-OSS 20B", 82.3, False),
        ("GPT-5.6 Terra", 80.6, True),
    ]
    # Scale 75% -> 100% so differences between 80.6% and 97.1% are clearly visible
    min_s, max_s = 75.0, 100.0
    pct_w = lambda v: max(4.0, min(100.0, ((v - min_s) / (max_s - min_s)) * 100.0))

    rows_html = []
    for idx, (model, avg, is_cloud) in enumerate(rows):
        pill_cls = "pill-cloud" if is_cloud else "pill-local"
        pill_txt = "CLOUD" if is_cloud else "LOKAL"
        bar_cls = "bar-cloud" if is_cloud else "bar-local"
        val_col = "#60A5FA" if is_cloud else "#34D399"
        bg_row = "rgba(255,255,255,0.025)" if idx % 2 == 0 else "transparent"
        rows_html.append(f"""
        <div class="row" style="background:{bg_row};">
          <div class="m-info">
            <span class="pill {pill_cls}">{pill_txt}</span>
            <span class="m-name">{escape(model)}</span>
          </div>
          <div class="bar-line">
            <div class="track"><div class="fill {bar_cls}" style="width:{pct_w(avg):.1f}%;"></div></div>
            <span class="val" style="color:{val_col};">{avg:.1f}%</span>
          </div>
        </div>""")

    ticks = "".join(
        f'<span style="left:{((v - min_s) / (max_s - min_s)) * 100:.0f}%;">{v}%</span>'
        for v in [75, 80, 85, 90, 95, 100]
    )
    grid_lines = "".join(
        f'<div class="gline" style="left:{((v - min_s) / (max_s - min_s)) * 100:.0f}%;"></div>'
        for v in [75, 80, 85, 90, 95, 100]
    )

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .legend-row {{
    display: flex; justify-content: space-between; align-items: center;
    margin-top: 2px;
  }}
  .legend {{ display: flex; gap: 20px; font-size: 12px; color: #CBD5E1; }}
  .leg-item {{ display: inline-flex; align-items: center; gap: 7px; }}
  .leg-dot {{ width: 10px; height: 10px; border-radius: 3px; }}
  .scale-note {{ font-size: 11px; color: #64748B; }}
  .chart-box {{
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 5px;
    padding: 4px 0 20px;
  }}
  .grid-overlay {{
    position: absolute;
    top: 0; bottom: 20px;
    left: 260px; right: 64px;
    pointer-events: none;
  }}
  .gline {{
    position: absolute; top: 0; bottom: 0; width: 1px;
    background: rgba(255,255,255,0.06);
  }}
  .axis-ticks {{
    position: absolute;
    bottom: 0; left: 260px; right: 64px;
    height: 16px;
    font-size: 10.5px;
    font-family: "SF Mono", ui-monospace, monospace;
    color: #64748B;
  }}
  .axis-ticks span {{
    position: absolute;
    transform: translateX(-50%);
  }}
  .row {{
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: 260px 1fr;
    align-items: center;
    padding: 7px 12px;
    border-radius: 9px;
  }}
  .m-info {{ display: flex; align-items: center; gap: 10px; padding-right: 12px; }}
  .pill {{
    font-size: 9.5px; font-weight: 800; letter-spacing: 0.06em;
    padding: 2px 7px; border-radius: 999px; flex-shrink: 0;
  }}
  .pill-local {{ background: rgba(16,185,129,0.16); color: #34D399; border: 1px solid rgba(52,211,153,0.3); }}
  .pill-cloud {{ background: rgba(59,130,246,0.16); color: #60A5FA; border: 1px solid rgba(96,165,250,0.3); }}
  .m-name {{ font-size: 14px; font-weight: 650; color: #F1F5F9; white-space: nowrap; }}
  .bar-line {{ display: grid; grid-template-columns: 1fr 56px; align-items: center; gap: 12px; }}
  .track {{ height: 13px; border-radius: 999px; background: rgba(255,255,255,0.05); overflow: hidden; }}
  .fill {{ height: 100%; border-radius: 999px; }}
  .bar-local {{ background: linear-gradient(90deg, #059669 0%, #34D399 100%); box-shadow: 0 0 12px rgba(52,211,153,0.28); }}
  .bar-cloud {{ background: linear-gradient(90deg, #2563EB 0%, #60A5FA 100%); box-shadow: 0 0 12px rgba(96,165,250,0.28); }}
  .val {{
    font-size: 12.5px; font-weight: 800;
    font-family: "SF Mono", ui-monospace, monospace;
    text-align: right;
  }}
</style></head>
<body>
  <div class="bg-glow-1"></div>
  <div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>Teil 1 · Lokal vs. Cloud-Frontier</div>
        <h1>Lokale LLMs schließen zur Cloud-Spitze auf</h1>
        <p class="sub">Kombinierter Gesamt-Score: 50 % Standard-Benchmarks (8 Tests) + 50 % Praxis-Suite (11 Tasks)</p>
      </div>
      <div class="kpis">
        <div class="kpi">
          <div class="kpi-lbl">Top Cloud</div>
          <div class="kpi-val" style="color:#60A5FA;">97.1%</div>
          <div class="kpi-sub">Claude Opus 5.5</div>
        </div>
        <div class="kpi">
          <div class="kpi-lbl">Top Lokal</div>
          <div class="kpi-val" style="color:#34D399;">96.7%</div>
          <div class="kpi-sub">Qwen 3.8 Flash Next</div>
        </div>
      </div>
    </div>

    <div class="legend-row">
      <div class="legend">
        <span class="leg-item"><span class="leg-dot" style="background:#34D399;"></span>Lokal (Open Weights)</span>
        <span class="leg-item"><span class="leg-dot" style="background:#60A5FA;"></span>Cloud-Referenz</span>
      </div>
      <span class="scale-note">Skala: 75 % – 100 % (Fokusbereich)</span>
    </div>

    <div class="chart-box">
      <div class="grid-overlay">{grid_lines}</div>
      {''.join(rows_html)}
      <div class="axis-ticks">{ticks}</div>
    </div>

    <div class="footer">
      <span><strong>Methodik:</strong> 50 % Standard-Benchmarks (n = 1.564) + 50 % deterministische Praxis-Suite (27 Punkte)</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_cover_llm_chronicles() -> str:
    topics = ["Local LLMs", "Cloud Economics", "Thinking-Tax", "128k Context", "Agentic Practice"]
    pills = "".join(f'<span class="t-pill">{escape(t)}</span>' for t in topics)
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .cover-frame {{
    position: relative;
    z-index: 1;
    width: 1144px;
    height: 627px;
    margin: 24px 28px;
    padding: 54px 60px 40px;
    border-radius: 22px;
    background: linear-gradient(155deg, rgba(22,27,38,0.94) 0%, rgba(11,14,21,0.98) 100%);
    border: 1px solid rgba(255,255,255,0.1);
    box-shadow: 0 24px 60px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.09);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
  }}
  .cover-grid {{
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(255,255,255,0.025) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255,255,255,0.025) 1px, transparent 1px);
    background-size: 48px 48px;
    mask-image: radial-gradient(circle at 75% 45%, rgba(0,0,0,0.9) 0%, rgba(0,0,0,0.1) 70%);
    pointer-events: none;
  }}
  .cover-art {{
    position: absolute;
    right: -20px;
    top: 30px;
    width: 520px;
    height: 520px;
    opacity: 0.9;
    pointer-events: none;
  }}
  .cover-main {{
    position: relative;
    z-index: 2;
    max-width: 720px;
    margin-top: 18px;
  }}
  .series-tag {{
    display: inline-flex; align-items: center; gap: 9px;
    padding: 6px 14px; border-radius: 999px;
    background: rgba(52,211,153,0.12);
    border: 1px solid rgba(52,211,153,0.32);
    color: #34D399;
    font-size: 12px; font-weight: 800; letter-spacing: 0.11em; text-transform: uppercase;
    margin-bottom: 24px;
  }}
  .cover-title {{
    font-size: 68px;
    font-weight: 850;
    letter-spacing: -0.035em;
    line-height: 1.03;
    background: linear-gradient(135deg, #FFFFFF 0%, #CBD5E1 55%, #34D399 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 18px;
  }}
  .cover-sub {{
    font-size: 21px;
    font-weight: 450;
    line-height: 1.42;
    color: #94A3B8;
    max-width: 620px;
  }}
  .cover-sub strong {{ color: #E2E8F0; font-weight: 650; }}
  .cover-bottom {{
    position: relative;
    z-index: 2;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 20px;
    border-top: 1px solid rgba(255,255,255,0.08);
    padding-top: 22px;
  }}
  .t-pills {{ display: flex; flex-wrap: wrap; gap: 9px; }}
  .t-pill {{
    font-size: 12px; font-weight: 650;
    color: #CBD5E1;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    padding: 5px 12px;
    border-radius: 8px;
  }}
  .repo-badge {{
    font-family: "SF Mono", ui-monospace, monospace;
    font-size: 12.5px; font-weight: 650;
    color: #60A5FA;
    white-space: nowrap;
  }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="cover-frame">
    <div class="cover-grid"></div>
    <svg class="cover-art" viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <radialGradient id="rg" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#34D399" stop-opacity="0.22"/>
          <stop offset="60%" stop-color="#60A5FA" stop-opacity="0.08"/>
          <stop offset="100%" stop-color="#090B10" stop-opacity="0"/>
        </radialGradient>
      </defs>
      <circle cx="210" cy="200" r="180" fill="url(#rg)" />
      <polygon points="210,55 335,128 335,272 210,345 85,272 85,128" fill="none" stroke="rgba(255,255,255,0.10)" stroke-width="1.2"/>
      <polygon points="210,95 300,147 300,253 210,305 120,253 120,147" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="1"/>
      <polygon points="210,135 266,168 266,232 210,265 154,232 154,168" fill="none" stroke="rgba(255,255,255,0.07)" stroke-width="1"/>
      <line x1="210" y1="55" x2="210" y2="345" stroke="rgba(255,255,255,0.06)" stroke-width="1"/>
      <line x1="85" y1="128" x2="335" y2="272" stroke="rgba(255,255,255,0.06)" stroke-width="1"/>
      <line x1="335" y1="128" x2="85" y2="272" stroke="rgba(255,255,255,0.06)" stroke-width="1"/>
      <polygon points="210,72 318,142 304,262 210,318 112,248 128,145" fill="rgba(52,211,153,0.12)" stroke="#34D399" stroke-width="2.4"/>
      <polygon points="210,64 328,136 285,252 210,295 142,240 116,138" fill="rgba(96,165,250,0.09)" stroke="#60A5FA" stroke-width="2" stroke-dasharray="6,5"/>
      <circle cx="210" cy="72" r="4.5" fill="#34D399"/>
      <circle cx="318" cy="142" r="4.5" fill="#34D399"/>
      <circle cx="304" cy="262" r="4.5" fill="#34D399"/>
      <circle cx="210" cy="318" r="4.5" fill="#34D399"/>
      <circle cx="112" cy="248" r="4.5" fill="#34D399"/>
      <circle cx="128" cy="145" r="4.5" fill="#34D399"/>
    </svg>

    <div class="cover-main">
      <div class="series-tag"><span class="eyebrow-dot"></span>Beitragsreihe · Open Weights vs. Cloud</div>
      <div class="cover-title">LLM-Chronicles</div>
      <p class="cover-sub">
        <strong>Realitätscheck statt Datenblatt-Marketing:</strong><br/>
        Lokale Stacks, Cloud-Ökonomie, Thinking-Tax &amp; echte Engineering-Praxis im systematischen Vergleich.
      </p>
    </div>

    <div class="cover-bottom">
      <div class="t-pills">{pills}</div>
      <div class="repo-badge">github.com/pepebe86/LLM-research</div>
    </div>
  </div>
</body></html>"""


def build_chart_02a_stack() -> str:
    layers = [
        ("04", "Prompts & Struktur", "Klare Rollen · Output-Schemas · Abbruchregeln (think vs. no-think)", "Schärfe statt Raten", "#FBBF24"),
        ("03", "Harness & Integration", "IDE-Plugin · Coding-CLI · Router-Gateway · Patch-Parser · Effort-Budget", "Meistunterschätzter Hebel", "#A78BFA"),
        ("02", "Inference-Server", "Ollama · LM Studio · vLLM · oMLX — Quantisierung, API, Speicherlimits", "Stabile Runtime", "#60A5FA"),
        ("01", "Hardware (VRAM / RAM)", "Unified Memory / VRAM für Modellgewichte + wachsenden KV-Cache", "Echter Flaschenhals", "#34D399"),
    ]
    pitfalls = [
        ("KV-Cache sprengt RAM", "Modell passt bei 1k, swapt aber bei langem Kontext und bricht ein.", "#F87171"),
        ("Endlos-<think>-Loops", "Ohne Effort-/Token-Budget verbraucht Reasoning das Limit vor der Antwort.", "#FBBF24"),
        ("Starre Tool- & Patch-Parser", "Kleine Format-Abweichungen (z. B. SEARCH/REPLACE) lassen Tasks scheitern.", "#A78BFA"),
        ("Vage Prompts", "Frontier-Modelle erraten die Absicht – lokale Modelle brauchen klare Struktur.", "#60A5FA"),
    ]

    layers_html = []
    for num, title, desc, badge, col in layers:
        layers_html.append(f"""
        <div class="layer-card" style="border-left:4px solid {col};">
          <div class="layer-num" style="color:{col};border-color:{col}44;background:{col}18;">{num}</div>
          <div class="layer-body">
            <div class="layer-top">
              <span class="layer-title">{escape(title)}</span>
              <span class="layer-badge" style="color:{col};background:{col}18;border:1px solid {col}40;">{escape(badge)}</span>
            </div>
            <div class="layer-desc">{escape(desc)}</div>
          </div>
        </div>""")

    pitfalls_html = []
    for title, desc, col in pitfalls:
        pitfalls_html.append(f"""
        <div class="pit-item">
          <div class="pit-dot" style="background:{col};box-shadow:0 0 8px {col};"></div>
          <div>
            <div class="pit-title">{escape(title)}</div>
            <div class="pit-desc">{escape(desc)}</div>
          </div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .stack-grid {{
    display: grid;
    grid-template-columns: 1.38fr 0.92fr;
    gap: 22px;
    align-items: stretch;
    padding: 4px 0;
  }}
  .stack-col {{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 10px;
  }}
  .layer-card {{
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 13px 16px;
    border-radius: 13px;
    background: rgba(255,255,255,0.032);
    border: 1px solid rgba(255,255,255,0.08);
  }}
  .layer-num {{
    width: 38px; height: 38px; border-radius: 10px;
    border: 1px solid;
    display: flex; align-items: center; justify-content: center;
    font-family: "SF Mono", ui-monospace, monospace;
    font-size: 14px; font-weight: 800; flex-shrink: 0;
  }}
  .layer-body {{ flex: 1; min-width: 0; }}
  .layer-top {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 4px; }}
  .layer-title {{ font-size: 16px; font-weight: 750; color: #F8FAFC; }}
  .layer-badge {{ font-size: 10.5px; font-weight: 700; padding: 2px 8px; border-radius: 999px; white-space: nowrap; }}
  .layer-desc {{ font-size: 12.5px; color: #94A3B8; line-height: 1.35; }}
  .pit-panel {{
    border-radius: 16px;
    padding: 18px 20px;
    background: linear-gradient(180deg, rgba(248,113,113,0.06) 0%, rgba(255,255,255,0.02) 100%);
    border: 1px solid rgba(248,113,113,0.22);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
  }}
  .pit-hdr {{
    font-size: 12px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase;
    color: #FCA5A5;
    border-bottom: 1px solid rgba(255,255,255,0.07);
    padding-bottom: 9px;
  }}
  .pit-item {{ display: flex; gap: 11px; align-items: flex-start; }}
  .pit-dot {{ width: 8px; height: 8px; border-radius: 50%; margin-top: 6px; flex-shrink: 0; }}
  .pit-title {{ font-size: 13.5px; font-weight: 700; color: #F1F5F9; margin-bottom: 2px; }}
  .pit-desc {{ font-size: 12px; color: #94A3B8; line-height: 1.35; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>LLM-Chronicles #2 · Architektur &amp; Setup</div>
        <h1>Was es für lokale LLMs wirklich braucht</h1>
        <p class="sub">Nicht das Modell allein entscheidet — sondern das Zusammenspiel aus Hardware, Server, Harness &amp; Prompts</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">Stack-Ebenen</div><div class="kpi-val" style="color:#34D399;">4 Layer</div><div class="kpi-sub">Hardware → Prompt</div></div>
        <div class="kpi"><div class="kpi-lbl">Haupt-Hebel</div><div class="kpi-val" style="color:#A78BFA;">Harness</div><div class="kpi-sub">Parser, Budget, Routing</div></div>
      </div>
    </div>

    <div class="stack-grid">
      <div class="stack-col">{''.join(layers_html)}</div>
      <div class="pit-panel">
        <div class="pit-hdr">Woran lokale Setups in der Praxis meist scheitern</div>
        {''.join(pitfalls_html)}
      </div>
    </div>

    <div class="footer">
      <span><strong>Merksatz:</strong> Ein toleranter Harness + klare Prompts holen aus demselben Modell massiv mehr Verlässlichkeit.</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_02b_categories() -> str:
    cards = [
        (
            "Kategorie A",
            "Triage, Routing & Datenschutz",
            "≤ 16 GB RAM",
            "#34D399",
            "Klassifikation, Vorfilterung (Router-Pattern), Entwürfe, Zusammenfassungen & Aufgaben mit strengen Datenschutz-Vorgaben.",
            ["Gemma 4 E4B", "Gemma 4 12B", "GPT-OSS 20B"],
            "Ideal als Gatekeeper im eigenen Netz."
        ),
        (
            "Kategorie B",
            "Lokale Allrounder & Subagenten",
            "32 GB RAM",
            "#A78BFA",
            "Klar umrissenes Coding, Refactoring, Unit-Tests, JSON-Extraktion und Dokumentenarbeit bei sauber geschnittenen Tasks.",
            ["Qwen 3.6 35B-A3B", "Gemma 4 26B-A4B", "Inkling 2 Mini"],
            "Der praktische Alltags-Sweetspot."
        ),
        (
            "Kategorie C",
            "Offline-Heavyweights",
            "64–128 GB RAM",
            "#FBBF24",
            "Anspruchsvolle lokale Codebases, größere Kontextfenster und tiefere Analysen komplett ohne Cloud-Anbindung.",
            ["Qwen 3.8 Flash Next", "Ornith 1.5 122B"],
            "Maximale lokale Tiefe ohne API."
        ),
        (
            "Kategorie D",
            "Cloud-Frontier (Eskalation)",
            "API · On-Demand",
            "#60A5FA",
            "Offene, mehrdeutige Architektur-Entscheidungen, komplexe Multi-Step-Debugging-Ketten und finale Qualitäts-Reviews.",
            ["Claude Opus 5.5", "Claude Sonnet 5.5"],
            "Gezielte Eskalation statt Dauer-Abo."
        ),
    ]

    cards_html = []
    for cat, title, ram, col, desc, models, note in cards:
        pills = "".join(f'<span class="m-pill">{escape(m)}</span>' for m in models)
        cards_html.append(f"""
        <div class="cat-card" style="border-top:3px solid {col};">
          <div class="cat-top">
            <span class="cat-tag" style="color:{col};">{escape(cat)}</span>
            <span class="ram-badge" style="color:{col};background:{col}18;border:1px solid {col}40;">{escape(ram)}</span>
          </div>
          <div class="cat-title">{escape(title)}</div>
          <p class="cat-desc">{escape(desc)}</p>
          <div class="cat-models">{pills}</div>
          <div class="cat-note" style="color:{col};">→ {escape(note)}</div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .cat-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: 1fr 1fr;
    gap: 16px;
    padding: 4px 0;
  }}
  .cat-card {{
    border-radius: 16px;
    padding: 18px 20px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 8px;
  }}
  .cat-top {{ display: flex; justify-content: space-between; align-items: center; }}
  .cat-tag {{ font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; }}
  .ram-badge {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 11px; font-weight: 700; padding: 2px 9px; border-radius: 999px; }}
  .cat-title {{ font-size: 18px; font-weight: 750; color: #F8FAFC; letter-spacing: -0.01em; }}
  .cat-desc {{ font-size: 12.5px; color: #94A3B8; line-height: 1.4; }}
  .cat-models {{ display: flex; flex-wrap: wrap; gap: 7px; margin-top: 2px; }}
  .m-pill {{
    font-family: "SF Mono", ui-monospace, monospace;
    font-size: 11.5px; font-weight: 650;
    color: #E2E8F0;
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.1);
    padding: 3px 9px;
    border-radius: 7px;
  }}
  .cat-note {{ font-size: 12px; font-weight: 650; margin-top: 2px; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>LLM-Chronicles #2 · Modell-Kategorien</div>
        <h1>Welches LLM für welche Aufgabe?</h1>
        <p class="sub">Statt „ein Modell für alles“: Saubere Aufgabenteilung nach Einsatzkategorie &amp; Speicherklasse</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">Lokal</div><div class="kpi-val" style="color:#34D399;">Kat. A–C</div><div class="kpi-sub">Triage bis Heavyweight</div></div>
        <div class="kpi"><div class="kpi-lbl">Eskalation</div><div class="kpi-val" style="color:#60A5FA;">Kat. D</div><div class="kpi-sub">Komplexe Architektur</div></div>
      </div>
    </div>

    <div class="cat-grid">{''.join(cards_html)}</div>

    <div class="footer">
      <span><strong>Routing-Prinzip:</strong> Kleine Aufgaben &amp; sensible Daten bleiben lokal — harte Fälle eskalieren gezielt.</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_02() -> str:
    # (name, tier, r1, r128, mmlu, lcb, prax, tg128)
    rows = [
        ("Claude Opus 5.5", "CLOUD REF", None, None, 90.7, 93.5, 100.0, "Cloud"),
        ("Gemma 4 E4B", "≤16 GB", 5.3, 10.0, 68.3, 77.5, 81.5, "40.8 tok/s"),
        ("Gemma 4 12B", "≤16 GB", 8.4, 15.8, 80.7, 91.5, 85.2, "40.0 tok/s"),
        ("GPT-OSS 20B", "≤16 GB", 11.3, 14.6, 72.0, 84.0, 77.8, "53.1 tok/s"),
        ("Gemma 4 26B-A4B", "≤32 GB", 16.4, 23.6, 87.7, 94.0, 77.8, "44.6 tok/s"),
        ("Inkling 2 Mini", "≤32 GB", 18.2, 23.7, 86.3, 88.5, 100.0, "89.5 tok/s"),
        ("Qwen 3.6 35B-A3B", "≤32 GB", 21.6, 26.0, 86.7, 81.0, 88.9, "111.3 tok/s"),
    ]
    max_gb = 34.0
    w_pct = lambda gb: (gb / max_gb) * 100.0

    def score_cell(v: float) -> str:
        col = "#34D399" if v >= 90 else ("#60A5FA" if v >= 82 else "#FBBF24" if v >= 75 else "#F87171")
        return f'''<div class="sc-cell">
          <div class="sc-track"><div class="sc-fill" style="width:{v:.1f}%;background:{col};"></div></div>
          <span class="sc-val" style="color:{col};">{v:.1f}%</span>
        </div>'''

    rows_html = []
    for idx, (name, tier, r1, r128, mmlu, lcb, prax, tg128) in enumerate(rows):
        is_ref = tier == "CLOUD REF"
        bg_row = "rgba(96,165,250,0.08)" if is_ref else ("rgba(255,255,255,0.025)" if idx % 2 == 1 else "transparent")
        border_extra = "border:1px solid rgba(96,165,250,0.28);margin-bottom:4px;" if is_ref else ""
        pill_cls = "pill-cloud" if is_ref else ("pill-local" if tier == "≤16 GB" else "pill-mid")
        if r1 is None:
            ram_html = '<div class="ram-cloud">Cloud-API (kein lokaler RAM)</div>'
        else:
            ram_html = f'''<div class="ram-wrap">
              <div class="ram-track">
                <div class="ram-128" style="width:{w_pct(r128):.1f}%;"></div>
                <div class="ram-1" style="width:{w_pct(r1):.1f}%;"></div>
              </div>
              <span class="ram-lbl">{r1:.1f}→{r128:.1f} GB</span>
            </div>'''
        rows_html.append(f"""
        <div class="row2" style="background:{bg_row};{border_extra}">
          <div class="m-info">
            <span class="pill {pill_cls}">{tier}</span>
            <span class="m-name">{escape(name)}</span>
          </div>
          {ram_html}
          {score_cell(mmlu)}
          {score_cell(lcb)}
          {score_cell(prax)}
          <div class="tg-val" style="color:{'#60A5FA' if is_ref else '#CBD5E1'};">{escape(tg128)}</div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .pill-local {{ background: rgba(16,185,129,0.16); color: #34D399; border: 1px solid rgba(52,211,153,0.3); }}
  .pill-mid {{ background: rgba(167,139,250,0.16); color: #A78BFA; border: 1px solid rgba(167,139,250,0.3); }}
  .pill-cloud {{ background: rgba(59,130,246,0.18); color: #60A5FA; border: 1px solid rgba(96,165,250,0.35); }}
  .tbl-head {{
    display: grid; grid-template-columns: 230px 255px 128px 128px 128px 92px;
    gap: 12px; padding: 0 12px 6px;
    font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #64748B;
    border-bottom: 1px solid rgba(255,255,255,0.06);
  }}
  .chart2 {{ position: relative; display: flex; flex-direction: column; gap: 5px; padding: 4px 0; }}
  .row2 {{
    display: grid; grid-template-columns: 230px 255px 128px 128px 128px 92px;
    align-items: center; gap: 12px; padding: 9px 12px; border-radius: 10px;
  }}
  .m-info {{ display: flex; align-items: center; gap: 8px; }}
  .pill {{ font-size: 9px; font-weight: 800; padding: 2px 6px; border-radius: 999px; flex-shrink: 0; }}
  .m-name {{ font-size: 13.5px; font-weight: 650; color: #F1F5F9; white-space: nowrap; }}
  .ram-wrap {{ display: grid; grid-template-columns: 1fr 84px; align-items: center; gap: 8px; }}
  .ram-track {{ position: relative; height: 10px; border-radius: 999px; background: rgba(255,255,255,0.06); overflow: hidden; }}
  .ram-128 {{ position: absolute; left: 0; top: 0; bottom: 0; border-radius: 999px; background: rgba(96,165,250,0.48); }}
  .ram-1 {{ position: absolute; left: 0; top: 0; bottom: 0; border-radius: 999px; background: linear-gradient(90deg,#059669,#34D399); }}
  .ram-lbl {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 11px; font-weight: 700; color: #CBD5E1; }}
  .ram-cloud {{ font-size: 11.5px; color: #60A5FA; font-weight: 600; }}
  .sc-cell {{ display: grid; grid-template-columns: 1fr 44px; align-items: center; gap: 6px; }}
  .sc-track {{ height: 8px; border-radius: 999px; background: rgba(255,255,255,0.06); overflow: hidden; }}
  .sc-fill {{ height: 100%; border-radius: 999px; }}
  .sc-val {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 11.5px; font-weight: 800; text-align: right; }}
  .tg-val {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 11.5px; font-weight: 700; text-align: right; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>LLM-Chronicles #2 · 16 GB &amp; 32 GB RAM</div>
        <h1>Was lokale LLMs auf normaler Hardware leisten</h1>
        <p class="sub">Getrennte Dimensionen (Skala 0–100 %): Wissen (MMLU-Pro), Algorithmik (LCB) &amp; definierte Tasks (0 Tools)</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">≤ 16 GB Coding</div><div class="kpi-val" style="color:#34D399;">91.5%</div><div class="kpi-sub">Gemma 4 12B (LCB)</div></div>
        <div class="kpi"><div class="kpi-lbl">≤ 32 GB Speed</div><div class="kpi-val" style="color:#A78BFA;">111.3</div><div class="kpi-sub">tok/s @ 128k (Qwen 3.6)</div></div>
      </div>
    </div>
    <div>
      <div class="tbl-head">
        <span>Modell</span>
        <span>RAM (1k → 128k)</span>
        <span>MMLU-Pro</span>
        <span>LiveCodeBench</span>
        <span>Praxis (0 Tools)</span>
        <span style="text-align:right;">Decode 128k</span>
      </div>
      <div class="chart2">{''.join(rows_html)}</div>
    </div>
    <div class="footer">
      <span><strong>Ehrlicher Scope:</strong> Isolierte Tasks ohne Tool-Loops · RAM: Basis (Grün) bis 128k KV-Cache (Blau)</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_03_lift_and_shift() -> str:
    rows = [
        (
            "Architektur",
            "Monolith auf VM (stateful & gekoppelt)",
            "Agents auf eng gekoppelter Codebase",
            "Modulgrenzen & Bounded Contexts",
        ),
        (
            "Delivery & Ops",
            "Ticket-Ops & manuelle Release-Trains",
            "Manuelle PR-Queues & fragile CI/CD",
            "Deterministische Guardrails & Ephemeral Envs",
        ),
        (
            "Security",
            "Perimeter-Denken ohne granulares IAM",
            "Unbegrenzte Agent-Rechte & Blast-Radius",
            "Least-Privilege, Observability & Evals",
        ),
        (
            "Ökonomie",
            "24/7-Idle-VMs statt Elastizität",
            "Ungesteuerter Token-Burn & Code-Churn",
            "Rework-Kontrolle & Unit Economics",
        ),
    ]

    rows_html = []
    for idx, (dim, cloud_trap, ai_trap, target) in enumerate(rows):
        bg = "rgba(255,255,255,0.028)" if idx % 2 == 0 else "rgba(255,255,255,0.014)"
        rows_html.append(f"""
        <div class="ls-row" style="background:{bg};">
          <div class="ls-dim">{escape(dim)}</div>
          <div class="ls-cell trap-cloud">{escape(cloud_trap)}</div>
          <div class="ls-cell trap-ai">{escape(ai_trap)}</div>
          <div class="ls-cell target-ai">{escape(target)}</div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .ls-head {{
    display: grid;
    grid-template-columns: 155px 1fr 1fr 1.08fr;
    gap: 14px;
    padding: 0 14px 10px;
    border-bottom: 1px solid rgba(255,255,255,0.08);
  }}
  .lh {{
    font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em;
    display: flex; align-items: center; gap: 7px;
  }}
  .lh-dot {{ width: 8px; height: 8px; border-radius: 50%; }}
  .ls-body {{
    display: flex; flex-direction: column; gap: 11px; padding: 6px 0;
  }}
  .ls-row {{
    display: grid;
    grid-template-columns: 155px 1fr 1fr 1.08fr;
    gap: 14px;
    align-items: center;
    padding: 15px 14px;
    border-radius: 13px;
    border: 1px solid rgba(255,255,255,0.07);
  }}
  .ls-dim {{
    font-size: 14.5px; font-weight: 750; color: #F8FAFC;
  }}
  .ls-cell {{
    font-size: 13px; line-height: 1.38; padding: 9px 12px; border-radius: 9px;
  }}
  .trap-cloud {{
    color: #CBD5E1;
    background: rgba(148,163,184,0.08);
    border-left: 3px solid #64748B;
  }}
  .trap-ai {{
    color: #FECACA;
    background: rgba(248,113,113,0.09);
    border-left: 3px solid #F87171;
  }}
  .target-ai {{
    color: #A7F3D0;
    font-weight: 600;
    background: rgba(52,211,153,0.10);
    border-left: 3px solid #34D399;
  }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>LLM-Chronicles #3 · AI-First Engineering</div>
        <h1>Cloud Lift-and-Shift vs. AI Lift-and-Shift</h1>
        <p class="sub">Warum angeflanschte Agents ohne System-Redesign denselben Engpass erzeugen wie unoptimierte Cloud-Migrationen</p>
      </div>
    </div>

    <div>
      <div class="ls-head">
        <span class="lh" style="color:#94A3B8;">Dimension</span>
        <span class="lh" style="color:#94A3B8;"><span class="lh-dot" style="background:#64748B;"></span>Die Cloud-Falle (damals)</span>
        <span class="lh" style="color:#FCA5A5;"><span class="lh-dot" style="background:#F87171;"></span>Die AI-Falle (heute)</span>
        <span class="lh" style="color:#34D399;"><span class="lh-dot" style="background:#34D399;"></span>AI-Native Zielbild</span>
      </div>
      <div class="ls-body">{''.join(rows_html)}</div>
    </div>

    <div class="footer">
      <span><strong>Autoren:</strong> Peter-Paul Binnewerg &amp; Mustafa Bozdemir · <em>Ohne System-Redesign entsteht Acceleration Whiplash statt Tempo.</em></span>
      <span><strong>AI-First Engineering · Teil 1/5</strong></span>
    </div>
  </div>
</body></html>"""


def build_chart_03_tuning_cascade() -> str:
    steps = [
        (
            "Stufe 1",
            "4-Bit-Quantisierung (statt FP16)",
            "RAM & Speicherbandbreite",
            "~60–70 GB (FP16)",
            "~21.6 GB (4-Bit)",
            "~3.5–4×",
            "#60A5FA",
            "Viertelt den Gewichts-RAM (~70–75 % weniger) und vervielfacht die nutzbare Bandbreite."
        ),
        (
            "Stufe 2",
            "MoE statt Dense (Qwen 3.6 vs. Qwen 3.8 27B)",
            "128k Decode · 3B vs. 27B aktiv",
            "46.7 tok/s (27B)",
            "111.3 tok/s (35B)",
            "2.38×",
            "#34D399",
            "Trotz 35B Gesamtgröße nur 3B aktive Parameter: über 2.3× schnellerer 128k-Decode (+4.5 GB KV)."
        ),
        (
            "Stufe 3",
            "Thinking-Budget deckeln (Qwen 3.8 Flash Next)",
            "Praxis-Suite · Default vs. effort=low",
            "18.4 Min (6/11)",
            "4.1 Min (11/11)",
            "4.49×",
            "#FBBF24",
            "Stoppt Endlos-<think>-Loops bei Qwen 3.8 Flash Next: 4.5× schneller bei 100 % Trefferquote."
        ),
        (
            "Stufe 4",
            "Continuous Batching 8x (Qwen 3.6 35B-A3B)",
            "Aggregierter Durchsatz · 1x vs. 8x",
            "179.6 tok/s (1x)",
            "374.0 tok/s (8x)",
            "2.08×",
            "#A78BFA",
            "Nutzt freien Compute-Headroom bei Qwen 3.6 für parallele Subtasks (bei 27B Dense bis 2.99×)."
        ),
    ]

    cards_html = []
    for stg, title, scope, before, after, mult, col, desc in steps:
        cards_html.append(f"""
        <div class="step-card" style="border-left:4px solid {col};">
          <div class="step-left">
            <div class="step-meta">
              <span class="step-pill" style="color:{col};background:{col}1A;border:1px solid {col}44;">{escape(stg)}</span>
              <span class="step-scope">{escape(scope)}</span>
            </div>
            <div class="step-title">{escape(title)}</div>
            <div class="step-desc">{escape(desc)}</div>
          </div>
          <div class="step-mid">
            <div class="ba-box">
              <span class="ba-lbl">Vorher</span>
              <span class="ba-val bad">{escape(before)}</span>
            </div>
            <div class="arrow" style="color:{col};">→</div>
            <div class="ba-box">
              <span class="ba-lbl">Nachher</span>
              <span class="ba-val good" style="color:{col};">{escape(after)}</span>
            </div>
          </div>
          <div class="step-mult" style="color:{col};background:{col}16;border:1px solid {col}40;">
            {escape(mult)}
          </div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .cascade {{
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 4px 0;
  }}
  .step-card {{
    display: grid;
    grid-template-columns: 1.35fr 1.0fr 96px;
    align-items: center;
    gap: 16px;
    padding: 13px 16px;
    border-radius: 13px;
    background: rgba(255,255,255,0.032);
    border: 1px solid rgba(255,255,255,0.08);
  }}
  .step-left {{ display: flex; flex-direction: column; gap: 3px; min-width: 0; }}
  .step-meta {{ display: flex; align-items: center; gap: 8px; }}
  .step-pill {{ font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; padding: 2px 8px; border-radius: 999px; }}
  .step-scope {{ font-size: 11px; color: #64748B; font-weight: 600; }}
  .step-title {{ font-size: 15.5px; font-weight: 750; color: #F8FAFC; }}
  .step-desc {{ font-size: 12px; color: #94A3B8; line-height: 1.32; }}
  .step-mid {{
    display: grid;
    grid-template-columns: 1fr 20px 1fr;
    align-items: center;
    gap: 6px;
    background: rgba(0,0,0,0.22);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 10px;
    padding: 8px 12px;
  }}
  .ba-box {{ display: flex; flex-direction: column; gap: 2px; }}
  .ba-lbl {{ font-size: 9.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #64748B; }}
  .ba-val {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 12px; font-weight: 750; white-space: nowrap; }}
  .ba-val.bad {{ color: #94A3B8; }}
  .arrow {{ font-size: 16px; font-weight: 800; text-align: center; }}
  .step-mult {{
    font-family: "SF Mono", ui-monospace, monospace;
    font-size: 18px; font-weight: 850;
    text-align: center;
    padding: 10px 6px;
    border-radius: 11px;
    white-space: nowrap;
  }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>LLM-Chronicles #3 · Performance &amp; Tuning</div>
        <h1>Wie sich lokale LLM-Performance stufenweise vervielfacht</h1>
        <p class="sub">Gemessene Speedups durch 4-Bit-Quantisierung, MoE + MTP, Thinking-Budget &amp; Continuous Batching</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">128k MoE-Sprung</div><div class="kpi-val" style="color:#34D399;">2.38×</div><div class="kpi-sub">46.7 → 111.3 tok/s</div></div>
        <div class="kpi"><div class="kpi-lbl">Effort-Tuning</div><div class="kpi-val" style="color:#FBBF24;">4.49×</div><div class="kpi-sub">18.4 → 4.1 Min (11/11)</div></div>
      </div>
    </div>

    <div class="cascade">{''.join(cards_html)}</div>

    <div class="footer">
      <span><strong>Effekt auf derselben Hardware:</strong> Jede Stufe multipliziert Durchsatz oder verkürzt Task-Laufzeiten ohne Hardware-Upgrade.</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_05b_mitigation() -> str:
    cols = [
        (
            "Ebene 1 · Prompting",
            "Systemprompt & Few-Shots",
            "Formatfehler & Halluzination",
            "#34D399",
            [
                ("Problem im Test", "Diff-Syntax verfehlt, fehlende Infos erraten (TC-11, TC-12)"),
                ("Mitigation", "1–2 exakte Few-Shot-Beispiele für SEARCH/REPLACE & JSON im Systemprompt"),
                ("Schutzregel", "Explizites „Wenn Information fehlt, antworte mit UNBEKANNT – nicht raten“"),
            ],
            "Senkt vermeidbare Format- und Halluzinations-Abbrüche sofort."
        ),
        (
            "Ebene 2 · Harness",
            "Toleranter Parser + Retry",
            "Starre Diff- & JSON-Abbrüche",
            "#A78BFA",
            [
                ("Problem im Test", "Unicode-Bindestriche, >>> statt >>>REPLACE, fehlende # file:-Marker"),
                ("Mitigation", "Toleranter Patch-Parser (Whitespace-/Unicode-Normalisierung, Fuzzy-Match)"),
                ("Auto-Retry", "Schema-Validator (Pydantic/JSON-Repair) gibt Fehler direkt ans LLM zurück"),
            ],
            "Fängt formale Ausrutscher ab, ohne das teurere Modell zu rufen."
        ),
        (
            "Ebene 3 · Architektur",
            "Eskalation & Routing",
            "Tiefe Logik & Over-Refusal",
            "#60A5FA",
            [
                ("Problem im Test", "Subtile Race-Conditions (TC-01: 69 %), 48k-Drift oder Over-Refusal"),
                ("Mitigation", "Klare Routing-Regeln statt Zwang: bei Refusal oder Retry-Limit umschalten"),
                ("Ziel-Modell", "Komplexe Multi-File-/Concurrency-Tasks gezielt an Frontier-Anker routen"),
            ],
            "Spart Kosten bei Routine-Tasks und sichert Qualität bei harten Fällen."
        ),
    ]

    cards_html = []
    for tag, title, target_prob, col, blocks, takeaway in cols:
        b_html = "".join(f"""
          <div class="m-blk">
            <div class="m-lbl" style="color:{col};">{escape(lbl)}</div>
            <div class="m-txt">{escape(txt)}</div>
          </div>""" for lbl, txt in blocks)
        cards_html.append(f"""
        <div class="mit-card" style="border-top:3px solid {col};">
          <div class="mit-top">
            <span class="mit-tag" style="color:{col};">{escape(tag)}</span>
            <span class="mit-prob" style="color:{col};background:{col}16;border:1px solid {col}38;">{escape(target_prob)}</span>
          </div>
          <div class="mit-title">{escape(title)}</div>
          <div class="mit-blocks">{b_html}</div>
          <div class="mit-take" style="color:{col};">→ {escape(takeaway)}</div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .cols3 {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    padding: 4px 0;
  }}
  .mit-card {{
    border-radius: 16px;
    padding: 18px 18px 16px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .mit-top {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; }}
  .mit-tag {{ font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; }}
  .mit-prob {{ font-size: 10px; font-weight: 700; padding: 2px 8px; border-radius: 999px; white-space: nowrap; }}
  .mit-title {{ font-size: 17.5px; font-weight: 750; color: #F8FAFC; letter-spacing: -0.01em; }}
  .mit-blocks {{
    display: flex; flex-direction: column; gap: 9px;
    padding: 10px 0;
    border-top: 1px solid rgba(255,255,255,0.07);
    border-bottom: 1px solid rgba(255,255,255,0.07);
  }}
  .m-blk {{ display: flex; flex-direction: column; gap: 2px; }}
  .m-lbl {{ font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; }}
  .m-txt {{ font-size: 12px; color: #CBD5E1; line-height: 1.35; }}
  .mit-take {{ font-size: 12px; font-weight: 650; line-height: 1.35; margin-top: auto; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>LLM-Chronicles #5 · Praxis-Mitigation</div>
        <h1>Wie man Praxis-Lücken im Setup abfängt</h1>
        <p class="sub">Drei konkrete Verteidigungslinien gegen Format-Abbrüche, Halluzinationen, Over-Refusal &amp; Logik-Grenzen</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">1. Linie</div><div class="kpi-val" style="color:#34D399;">Prompt</div><div class="kpi-sub">Few-Shots &amp; Grenzen</div></div>
        <div class="kpi"><div class="kpi-lbl">2. Linie</div><div class="kpi-val" style="color:#A78BFA;">Harness</div><div class="kpi-sub">Fuzzy-Patch &amp; Retry</div></div>
        <div class="kpi"><div class="kpi-lbl">3. Linie</div><div class="kpi-val" style="color:#60A5FA;">Router</div><div class="kpi-sub">Gezielte Eskalation</div></div>
      </div>
    </div>

    <div class="cols3">{''.join(cards_html)}</div>

    <div class="footer">
      <span><strong>Prinzip:</strong> Erst Prompt und Harness härten – und nur echte Komplexitätsgrenzen an teurere Modelle eskalieren.</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_05_contrast() -> str:
    contrast_cards = [
        ("CLOUD · KONSISTENT", "Claude Opus 5.5", 94.2, 100.0, "27/27 · 0 Cutoffs · Stabil in allen Disziplinen", "#34D399", False),
        ("LOKAL · KONSISTENT", "Qwen 3.8 Flash Next", 93.3, 100.0, "27/27 · effort=low · 0 Cutoffs bis 128k", "#34D399", False),
        ("LOKAL · EINBRUCH", "Gemma 4 26B-A4B", 92.9, 77.8, "21/27 · TC-08 (0/1), TC-11 (0/2), TC-12 Halluzination", "#F87171", True),
        ("CLOUD · EINBRUCH", "GPT-5.6 Terra", 90.8, 70.4, "19/27 · TC-13 Over-Refusal, TC-09 (1/5), TC-11 (1/2)", "#F87171", True),
    ]
    cards_html = []
    for tag, name, b_avg, p_pct, note, col, is_drop in cards_html if False else contrast_cards:
        p_col = "#F87171" if is_drop else "#34D399"
        cards_html.append(f"""
        <div class="ccard" style="border-left:4px solid {col};">
          <div class="c-top">
            <span class="c-tag" style="color:{col};">{escape(tag)}</span>
            <span class="c-gap" style="color:{p_col};">{p_pct - b_avg:+.1f}%p</span>
          </div>
          <div class="c-name">{escape(name)}</div>
          <div class="c-bars">
            <div class="cb-row"><span class="cb-lbl">Bench Ø</span><div class="track"><div class="fill" style="width:{b_avg:.1f}%;background:#60A5FA;"></div></div><span class="cb-v" style="color:#60A5FA;">{b_avg:.1f}%</span></div>
            <div class="cb-row"><span class="cb-lbl">Praxis</span><div class="track"><div class="fill" style="width:{p_pct:.1f}%;background:{p_col};"></div></div><span class="cb-v" style="color:{p_col};">{p_pct:.1f}%</span></div>
          </div>
          <div class="c-note">{escape(note)}</div>
        </div>""")

    ceiling_rows = [
        ("GSM8K (Mathe)", 95.6, "Alle 28 LLMs 91–98 %", "#64748B"),
        ("ARC-Challenge", 94.9, "Stark gesättigt", "#64748B"),
        ("MBPP / HumanEval", 91.5, "Isolierte Snippets", "#64748B"),
        ("TC-12 Halluzination", 78.6, "22/28 raten nicht", "#FBBF24"),
        ("TC-08 Multi-File", 71.4, "20/28 fehlerfrei", "#FBBF24"),
        ("TC-01 Concurrency", 69.0, "Nur 10/28 mit 100 %", "#F87171"),
        ("TC-11 SEARCH/REPLACE", 42.9, "Nur 11/28 bestehen!", "#F87171"),
    ]
    ceil_html = []
    for lbl, val, sub, col in ceiling_rows:
        ceil_html.append(f"""
        <div class="ce-row">
          <div class="ce-top"><span class="ce-lbl">{escape(lbl)}</span><span class="ce-val" style="color:{col};">{val:.1f}% Ø</span></div>
          <div class="track"><div class="fill" style="width:{val:.1f}%;background:{col};"></div></div>
          <div class="ce-sub">{escape(sub)}</div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .grid5 {{
    display: grid;
    grid-template-columns: 1.32fr 0.88fr;
    gap: 20px;
    align-items: stretch;
    padding: 4px 0;
  }}
  .left5 {{ display: flex; flex-direction: column; gap: 9px; justify-content: space-between; }}
  .ccard {{
    border-radius: 12px; padding: 10px 14px;
    background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08);
    display: flex; flex-direction: column; gap: 4px;
  }}
  .c-top {{ display: flex; justify-content: space-between; align-items: center; }}
  .c-tag {{ font-size: 9.5px; font-weight: 800; letter-spacing: 0.08em; }}
  .c-gap {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 11.5px; font-weight: 800; }}
  .c-name {{ font-size: 15px; font-weight: 750; color: #F8FAFC; }}
  .c-bars {{ display: flex; flex-direction: column; gap: 3px; margin: 2px 0; }}
  .cb-row {{ display: grid; grid-template-columns: 56px 1fr 48px; align-items: center; gap: 8px; }}
  .cb-lbl {{ font-size: 10.5px; color: #94A3B8; font-weight: 600; }}
  .cb-v {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 11px; font-weight: 800; text-align: right; }}
  .track {{ height: 7px; border-radius: 999px; background: rgba(255,255,255,0.06); overflow: hidden; }}
  .fill {{ height: 100%; border-radius: 999px; }}
  .c-note {{ font-size: 11px; color: #94A3B8; }}
  .right5 {{
    border-radius: 15px; padding: 14px 16px;
    background: rgba(255,255,255,0.028); border: 1px solid rgba(255,255,255,0.08);
    display: flex; flex-direction: column; justify-content: flex-start; gap: 9px;
  }}
  .r-hdr {{ font-size: 11px; font-weight: 800; letter-spacing: 0.07em; text-transform: uppercase; color: #94A3B8; border-bottom: 1px solid rgba(255,255,255,0.06); padding-bottom: 6px; }}
  .ce-row {{ display: flex; flex-direction: column; gap: 2px; }}
  .ce-top {{ display: flex; justify-content: space-between; font-size: 11.5px; font-weight: 650; color: #E2E8F0; }}
  .ce-val {{ font-family: "SF Mono", ui-monospace, monospace; font-weight: 800; }}
  .ce-sub {{ font-size: 10px; color: #64748B; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>LLM-Chronicles #5 · Benchmarks vs. Engineering-Praxis</div>
        <h1>2×2-Kontrast: Wenn 90-%-Modelle in der Praxis fallen</h1>
        <p class="sub">Skala 0–100 %: Konsistente Spitze vs. Praxis-Einbruch (links) &amp; Sättigung vs. echte Hürden über 28 LLMs (rechts)</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">GSM8K Schnitt</div><div class="kpi-val" style="color:#94A3B8;">95.6%</div><div class="kpi-sub">gesättigt (91–98%)</div></div>
        <div class="kpi"><div class="kpi-lbl">TC-11 Editing</div><div class="kpi-val" style="color:#F87171;">42.9%</div><div class="kpi-sub">nur 11/28 bestehen</div></div>
      </div>
    </div>

    <div class="grid5">
      <div class="left5">{''.join(cards_html)}</div>
      <div class="right5">
        <div class="r-hdr">Flotten-Ø (n=28): Ceiling vs. Praxis-Hürden</div>
        {''.join(ceil_html)}
      </div>
    </div>

    <div class="footer">
      <span><strong>11 Praxis-Tasks:</strong> Concurrency, JSON, Refactoring, Technikdeutsch, Multi-File, UX, 48k-Chat, SEARCH/REPLACE, Safety, Budget</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_04a_cloud() -> str:
    rows = [
        ("Claude Haiku 5.5", "EFFIZIENZ", 6.9, 91.4, 92.6, "#34D399"),
        ("Claude Sonnet 5.5", "BALANCED", 92.8, 92.4, 97.1, "#60A5FA"),
        ("MiniMax M2.5", "MID", 112.4, 83.0, 88.2, "#60A5FA"),
        ("DeepSeek V3.2", "LOW-COST", 116.0, 78.8, 63.6, "#60A5FA"),
        ("GPT-5.6 Luna", "COMPACT", 127.4, 89.4, 70.6, "#60A5FA"),
        ("Claude Opus 5.5", "ANCHOR", 137.4, 94.2, 100.0, "#60A5FA"),
        ("GLM-5", "TEUER", 221.3, 81.5, 81.8, "#F87171"),
        ("GPT-5.6 Terra", "TEUER", 446.9, 90.8, 70.4, "#F87171"),
        ("Kimi K3 (high)", "PREMIUM", 622.7, 92.1, 96.3, "#F87171"),
    ]
    rows_html = []
    for idx, (name, tier, cred, avg, prax, col) in enumerate(rows):
        bg = "rgba(255,255,255,0.025)" if idx % 2 == 0 else "transparent"
        w = max(1.8, (cred / 650.0) * 100.0)
        p_col = "#34D399" if prax >= 92 else ("#FBBF24" if prax >= 80 else "#F87171")
        rows_html.append(f"""
        <div class="row4a" style="background:{bg};">
          <div class="m-info">
            <span class="pill" style="color:{col};background:{col}1A;border:1px solid {col}40;">{tier}</span>
            <span class="m-name">{escape(name)}</span>
          </div>
          <div class="track"><div class="fill" style="width:{w:.1f}%;background:{col};"></div></div>
          <div class="cred" style="color:{col};">{cred:.1f} Cr</div>
          <div class="sc">{avg:.1f}% Ø</div>
          <div class="sc" style="color:{p_col};">{prax:.1f}% Praxis</div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .tbl-h4a {{
    display: grid; grid-template-columns: 245px 1fr 88px 82px 104px;
    gap: 12px; padding: 0 12px 6px;
    font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #64748B;
    border-bottom: 1px solid rgba(255,255,255,0.06);
  }}
  .list4a {{ display: flex; flex-direction: column; gap: 4px; padding-top: 4px; }}
  .row4a {{
    display: grid; grid-template-columns: 245px 1fr 88px 82px 104px;
    align-items: center; gap: 12px; padding: 7.5px 12px; border-radius: 9px;
  }}
  .m-info {{ display: flex; align-items: center; gap: 9px; }}
  .pill {{ font-size: 9px; font-weight: 800; padding: 2px 7px; border-radius: 999px; min-width: 68px; text-align: center; }}
  .m-name {{ font-size: 13.5px; font-weight: 650; color: #F1F5F9; white-space: nowrap; }}
  .track {{ height: 12px; border-radius: 999px; background: rgba(255,255,255,0.05); overflow: hidden; }}
  .fill {{ height: 100%; border-radius: 999px; }}
  .cred {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 12.5px; font-weight: 800; text-align: right; }}
  .sc {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 12px; font-weight: 750; color: #CBD5E1; text-align: right; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>LLM-Chronicles #4 · Cloud-Ökonomie</div>
        <h1>Cloud-KI: Faktor 20×–90× Preisunterschied</h1>
        <p class="sub">Verbrauchte API-Credits für 1.564 Standard-Aufgaben vs. Benchmark-Ø und Praxis-Suite (0 Tools)</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">Preis-Sieger</div><div class="kpi-val" style="color:#34D399;">6.9 Cr</div><div class="kpi-sub">Haiku 5.5 (91.4% Ø)</div></div>
        <div class="kpi"><div class="kpi-lbl">100% Praxis</div><div class="kpi-val" style="color:#60A5FA;">137.4 Cr</div><div class="kpi-sub">Claude Opus 5.5</div></div>
        <div class="kpi"><div class="kpi-lbl">Maximal-Preis</div><div class="kpi-val" style="color:#F87171;">622.7 Cr</div><div class="kpi-sub">Kimi K3 (high)</div></div>
      </div>
    </div>
    <div>
      <div class="tbl-h4a">
        <span>Cloud-Modell</span><span>Relative Credit-Kosten</span><span style="text-align:right;">Credits</span><span style="text-align:right;">Bench Ø</span><span style="text-align:right;">Praxis</span>
      </div>
      <div class="list4a">{''.join(rows_html)}</div>
    </div>
    <div class="footer">
      <span><strong>Erkenntnis:</strong> Teurer ≠ zuverlässiger (GPT-5.6 Terra kostet 3.25× mehr als Opus 5.5 bei 70.4 % Praxis).</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_04b_local_tco() -> str:
    cols = [
        (
            "Option 1 · Geringes Volumen",
            "Cloud Pay-per-Token",
            "0 € Hardware-Invest",
            "#60A5FA",
            [
                ("Fixkosten / Monat", "0 €"),
                ("Token-Kosten", "ab wenigen €/Mon."),
                ("Strom & Wartung", "0 €"),
            ],
            "Ideal bei sporadischer Nutzung, kleinen Teams oder maximalem Frontier-Bedarf (z. B. Haiku + gezielt Opus)."
        ),
        (
            "Option 2 · Vorhandene Hardware",
            "32-GB-Arbeitsrechner",
            "~61 € / Mon. (36M AfA)",
            "#34D399",
            [
                ("Basis (~2.200 € / 36M)", "~61 € / Mon."),
                ("Grenzkosten KI", "≈ 0 € (eh vorhanden)"),
                ("Strom (~60–100 W)", "~3 Cent / Std."),
            ],
            "Der Sweetspot im Alltag: Wenn der Dev-Rechner ohnehin da ist, kostet jedes weitere lokale Token praktisch nur Strom."
        ),
        (
            "Option 3 · Dediziertes Heavyweight",
            "128-GB-Workstation",
            "~139 € / Mon. (36M AfA)",
            "#FBBF24",
            [
                ("Basis (~5.000 € / 36M)", "~139 € / Mon."),
                ("Strom (~60–100 W)", "~3 Cent / Std."),
                ("Break-Even", "ab ~140+ €/Mon. API"),
            ],
            "Lohnt rein finanziell erst bei hohem Dauer-Volumen (Batching/Agenten) – oder zwingend bei strengem Datenschutz."
        ),
    ]

    cards_html = []
    for tag, title, badge, col, metrics, note in cols:
        m_rows = "".join(
            f'<div class="m-row"><span>{escape(k)}</span><strong style="color:{col};">{escape(v)}</strong></div>'
            for k, v in metrics
        )
        cards_html.append(f"""
        <div class="tco-col" style="border-top:3px solid {col};">
          <div class="tc-tag" style="color:{col};">{escape(tag)}</div>
          <div class="tc-title">{escape(title)}</div>
          <div class="tc-badge" style="color:{col};background:{col}18;border:1px solid {col}40;">{escape(badge)}</div>
          <div class="m-list">{m_rows}</div>
          <p class="tc-note">{escape(note)}</p>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .cols3 {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    padding: 4px 0;
  }}
  .tco-col {{
    border-radius: 16px;
    padding: 20px 20px 18px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .tc-tag {{ font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; }}
  .tc-title {{ font-size: 19px; font-weight: 750; color: #F8FAFC; letter-spacing: -0.01em; }}
  .tc-badge {{
    align-self: flex-start;
    font-family: "SF Mono", ui-monospace, monospace;
    font-size: 12px; font-weight: 800;
    padding: 4px 10px; border-radius: 8px;
  }}
  .m-list {{
    display: flex; flex-direction: column; gap: 7px;
    padding: 10px 0;
    border-top: 1px solid rgba(255,255,255,0.07);
    border-bottom: 1px solid rgba(255,255,255,0.07);
  }}
  .m-row {{ display: flex; justify-content: space-between; font-size: 12.5px; color: #94A3B8; }}
  .m-row strong {{ font-family: "SF Mono", ui-monospace, monospace; font-weight: 750; }}
  .tc-note {{ font-size: 12.5px; color: #CBD5E1; line-height: 1.42; margin-top: auto; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>LLM-Chronicles #4 · Ehrliche TCO-Rechnung</div>
        <h1>Was lokale Hardware + Strom wirklich kosten</h1>
        <p class="sub">Rechenbeispiel: Lineare 36-Monats-Abschreibung + ~3 Cent/Std. Strom (0,35 €/kWh) vs. Cloud-API</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">Strom-Anteil</div><div class="kpi-val" style="color:#34D399;">~3 Cent</div><div class="kpi-sub">pro Stunde Volllast</div></div>
        <div class="kpi"><div class="kpi-lbl">Sweetspot</div><div class="kpi-val" style="color:#A78BFA;">Hybrid</div><div class="kpi-sub">Lokal + Cloud-Eskalation</div></div>
      </div>
    </div>

    <div class="cols3">{''.join(cards_html)}</div>

    <div class="footer">
      <span><strong>Fazit:</strong> Strom ist vernachlässigbar – über die Wirtschaftlichkeit entscheidet allein die Hardware-Auslastung.</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_04_tco() -> str:
    cloud_rows = [
        ("Claude Haiku 5.5", 6.9, "91.4% Ø · 92.6% Praxis", "#34D399"),
        ("Claude Sonnet 5.5", 92.8, "92.4% Ø · 97.1% Praxis", "#60A5FA"),
        ("MiniMax M2.5", 112.4, "83.0% Ø · 88.2% Praxis", "#60A5FA"),
        ("DeepSeek V3.2", 116.0, "78.8% Ø · 63.6% Praxis", "#60A5FA"),
        ("GPT-5.6 Luna", 127.4, "89.4% Ø · 70.6% Praxis", "#60A5FA"),
        ("Claude Opus 5.5", 137.4, "94.2% Ø · 100% Praxis", "#60A5FA"),
        ("GLM-5", 221.3, "81.5% Ø · 81.8% Praxis", "#F87171"),
        ("GPT-5.6 Terra", 446.9, "90.8% Ø · 70.4% Praxis", "#F87171"),
        ("Kimi K3 (high)", 622.7, "92.1% Ø · 96.3% Praxis", "#F87171"),
    ]
    rows_html = []
    for idx, (name, cred, meta, col) in enumerate(cloud_rows):
        w = max(2.0, (cred / 640.0) * 100.0)
        bg = "rgba(255,255,255,0.025)" if idx % 2 == 0 else "transparent"
        rows_html.append(f"""
        <div class="c-row" style="background:{bg};">
          <span class="c-name">{escape(name)}</span>
          <div class="c-track"><div class="c-fill" style="width:{w:.1f}%;background:{col};"></div></div>
          <span class="c-val" style="color:{col};">{cred:.1f} Cr</span>
          <span class="c-meta">{escape(meta)}</span>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .tco-grid {{
    display: grid;
    grid-template-columns: 1.32fr 0.88fr;
    gap: 20px;
    align-items: stretch;
    padding: 4px 0;
  }}
  .panel {{
    border-radius: 15px;
    padding: 15px 18px;
    background: rgba(255,255,255,0.028);
    border: 1px solid rgba(255,255,255,0.08);
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    gap: 10px;
  }}
  .panel-hdr {{
    font-size: 11px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase;
    color: #94A3B8; margin-bottom: 8px;
    border-bottom: 1px solid rgba(255,255,255,0.06); padding-bottom: 7px;
  }}
  .c-list {{ display: flex; flex-direction: column; gap: 4px; }}
  .c-row {{
    display: grid; grid-template-columns: 126px 1fr 64px 156px;
    align-items: center; gap: 9px; padding: 6px 8px; border-radius: 7px;
  }}
  .c-name {{ font-size: 12.5px; font-weight: 650; color: #F1F5F9; white-space: nowrap; }}
  .c-track {{ height: 9px; border-radius: 999px; background: rgba(255,255,255,0.05); overflow: hidden; }}
  .c-fill {{ height: 100%; border-radius: 999px; }}
  .c-val {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 11.5px; font-weight: 800; text-align: right; }}
  .c-meta {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 10.5px; color: #94A3B8; text-align: right; white-space: nowrap; }}
  .tco-cards {{ display: flex; flex-direction: column; gap: 10px; }}
  .tco-item {{
    padding: 11px 13px; border-radius: 11px;
    background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);
  }}
  .tco-top {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 3px; }}
  .tco-title {{ font-size: 13.5px; font-weight: 700; color: #F8FAFC; }}
  .tco-num {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 13px; font-weight: 800; }}
  .tco-desc {{ font-size: 11.5px; color: #94A3B8; line-height: 1.35; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>LLM-Chronicles #4 · Cloud-Credits &amp; Lokale TCO</div>
        <h1>Cloud-Preise (20×–90×) vs. Hardware + Strom</h1>
        <p class="sub">Gemessene API-Credits über 8 Benchmarks (1.564 Tasks) &amp; realistische Vollkosten-Rechnung lokal</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">Cloud-Spanne</div><div class="kpi-val" style="color:#F87171;">~90×</div><div class="kpi-sub">6.9 Cr vs. 622.7 Cr</div></div>
        <div class="kpi"><div class="kpi-lbl">Strom lokal</div><div class="kpi-val" style="color:#34D399;">~3 Cent</div><div class="kpi-sub">pro Stunde Volllast</div></div>
      </div>
    </div>

    <div class="tco-grid">
      <div class="panel">
        <div class="panel-hdr">Cloud: API-Credits für 1.564 Standard-Tasks</div>
        <div class="c-list">{''.join(rows_html)}</div>
      </div>

      <div class="panel">
        <div class="panel-hdr">Lokal: Hardware-Abschreibung (36M) + Strom</div>
        <div class="tco-cards">
          <div class="tco-item" style="border-left:3px solid #34D399;">
            <div class="tco-top"><span class="tco-title">Strom unter Inferenzlast</span><span class="tco-num" style="color:#34D399;">~3 Cent / Std.</span></div>
            <div class="tco-desc">~60–100 W bei 0,35 €/kWh: Reine Token-Grenzkosten liegen bei Bruchteilen eines Cents pro Task.</div>
          </div>
          <div class="tco-item" style="border-left:3px solid #60A5FA;">
            <div class="tco-top"><span class="tco-title">32-GB-Arbeitsrechner (~2.200 €)</span><span class="tco-num" style="color:#60A5FA;">~61 € / Mon.</span></div>
            <div class="tco-desc">Ohnehin als Dev-Rechner vorhanden → effektive Zusatzkosten für lokale KI nahezu 0 €.</div>
          </div>
          <div class="tco-item" style="border-left:3px solid #FBBF24;">
            <div class="tco-top"><span class="tco-title">128-GB-Workstation (~5.000 €)</span><span class="tco-num" style="color:#FBBF24;">~139 € / Mon.</span></div>
            <div class="tco-desc">Lohnt rein wirtschaftlich erst bei hohem Dauer-Volumen oder strenger Offline-Datensouveränität.</div>
          </div>
          <div class="tco-item" style="border-left:3px solid #A78BFA;background:rgba(167,139,250,0.06);">
            <div class="tco-top"><span class="tco-title">Sweetspot: Hybrid-Router</span><span class="tco-num" style="color:#A78BFA;">Best of Both</span></div>
            <div class="tco-desc">Datenschutz &amp; hohe Frequenz lokal; sporadische harte Architektur-Fälle gezielt in die Cloud.</div>
          </div>
        </div>
      </div>
    </div>

    <div class="footer">
      <span><strong>TCO-Modell:</strong> Lineare 36-Monats-Abschreibung + 0,35 €/kWh · Cloud-Credits gemessen bei identischen Prompts (0 Tools)</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_03() -> str:
    rows = [
        ("Claude Haiku 5.5", "EFFIZIENZ", 6.92, 91.4, "94.1% Praxis"),
        ("Claude Sonnet 5.5", "BALANCED", 92.82, 92.4, "97.1% Praxis"),
        ("MiniMax M2.5", "MID", 112.36, 83.0, "88.2% Praxis"),
        ("DeepSeek V3.2", "LOW-COST", 116.00, 78.8, "63.6% Praxis"),
        ("GPT-5.6 Luna", "COMPACT", 127.35, 89.4, "70.6% Praxis"),
        ("Claude Opus 5.5", "ANCHOR", 137.39, 94.2, "100% Praxis"),
        ("GLM-5", "TEUER", 221.31, 81.5, "81.8% Praxis"),
        ("GPT-5.6 Terra", "TEUER", 446.94, 90.8, "76.5% Praxis"),
        ("Kimi K3 (high)", "PREMIUM", 622.66, 92.1, "96.3% Praxis"),
    ]
    rows_html = []
    for idx, (name, tier, cred, avg, prax) in enumerate(rows):
        bg_row = "rgba(255,255,255,0.025)" if idx % 2 == 0 else "transparent"
        col = "#34D399" if cred < 20 else ("#60A5FA" if cred < 150 else "#F87171")
        grad = "linear-gradient(90deg,#059669,#34D399)" if cred < 20 else ("linear-gradient(90deg,#2563EB,#60A5FA)" if cred < 150 else "linear-gradient(90deg,#DC2626,#F87171)")
        w = max(1.5, (cred / 650.0) * 100.0)
        rows_html.append(f"""
        <div class="row3" style="background:{bg_row};">
          <div class="m-name">{escape(name)}</div>
          <div class="track"><div class="fill" style="width:{w:.1f}%;background:{grad};"></div></div>
          <div class="cred" style="color:{col};">{cred:.1f} Cr</div>
          <div class="meta">{avg:.1f}% Ø · <span style="color:#FBBF24;">{escape(prax)}</span></div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .chart3 {{ display: flex; flex-direction: column; gap: 5px; padding: 6px 0; }}
  .row3 {{ display: grid; grid-template-columns: 185px 1fr 92px 215px; align-items: center; gap: 14px; padding: 8px 12px; border-radius: 10px; }}
  .m-name {{ font-size: 13.5px; font-weight: 650; color: #F1F5F9; }}
  .track {{ height: 13px; border-radius: 999px; background: rgba(255,255,255,0.05); overflow: hidden; }}
  .fill {{ height: 100%; border-radius: 999px; }}
  .cred {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 13px; font-weight: 800; text-align: right; }}
  .meta {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 12px; font-weight: 650; color: #CBD5E1; text-align: right; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>Teil 3 · Cloud-KI Preis vs. Leistung</div>
        <h1>Faktor 20×–90× Unterschied bei Cloud-Credits</h1>
        <p class="sub">Verbrauchte Kiro-Credits über alle 8 Standard-Benchmarks im Vergleich zur Praxis-Zuverlässigkeit</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">Preis-Sieger</div><div class="kpi-val" style="color:#34D399;">6.9 Cr</div><div class="kpi-sub">Haiku 5.5 (91.4% Ø)</div></div>
        <div class="kpi"><div class="kpi-lbl">Qualitäts-Anker</div><div class="kpi-val" style="color:#60A5FA;">137.4 Cr</div><div class="kpi-sub">Opus 5.5 (100% Praxis)</div></div>
        <div class="kpi"><div class="kpi-lbl">Teuerstes Setup</div><div class="kpi-val" style="color:#F87171;">622.7 Cr</div><div class="kpi-sub">Kimi K3 (high)</div></div>
      </div>
    </div>
    <div class="chart3">{''.join(rows_html)}</div>
    <div class="footer">
      <span><strong>Hinweis:</strong> Gemessen via kiro-cli (offline_no_tools=true, identische Prompts)</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_04() -> str:
    cases = [
        ("Qwen 3.8 Flash Next", "125B MoE · Praxis-Suite", "Default Think", "6/11 (54.5%)", "18.4 Min · 4 Cutoffs", 54.5, "effort=low", "11/11 (100%)", "4.1 Min · 0 Cutoffs", 100.0),
        ("Inkling 2 Mini", "26.4B Loop-MoE · Praxis-Suite", "Default Think", "Loop-Overhead", "Pool-Spikes vor v0.8.4", 72.0, "No-Think (v0.8.4)", "11/11 (100%)", "3.7 Min · 101.2 tok/s", 100.0),
        ("Qwen 3.8 27B", "27B Dense · Praxis-Suite", "Default Think", "7/11 (63.6%)", "24.3 Min · 3× 16k Cutoff", 63.6, "effort=low", "9/11 (81.8%)", "10.1 Min · 0 Cutoffs", 81.8),
        ("Qwen 3.8 27B", "27B Dense · 8 Benchmarks", "Full Think", "91.6% Ø", "785.8 Min (~13 Std.)", 91.6, "No-Think", "80.5% Ø", "57.8 Min (13.6× schneller)", 80.5),
    ]
    cards = []
    for title, sub, l1, v1, n1, p1, l2, v2, n2, p2 in cases:
        cards.append(f"""
        <div class="tax-card">
          <div class="tc-head">
            <span class="tc-title">{escape(title)}</span>
            <span class="tc-sub">{escape(sub)}</span>
          </div>
          <div class="cmp-row">
            <div class="mode-lbl bad">{escape(l1)}</div>
            <div class="track"><div class="fill-bad" style="width:{p1:.1f}%;"></div></div>
            <div class="res-txt bad">{escape(v1)}</div>
            <div class="note-sm">{escape(n1)}</div>
          </div>
          <div class="cmp-row">
            <div class="mode-lbl good">{escape(l2)}</div>
            <div class="track"><div class="fill-good" style="width:{p2:.1f}%;"></div></div>
            <div class="res-txt good">{escape(v2)}</div>
            <div class="note-sm">{escape(n2)}</div>
          </div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .grid4 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; padding: 6px 0; }}
  .tax-card {{ background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); border-radius: 14px; padding: 16px 18px; display: flex; flex-direction: column; gap: 12px; }}
  .tc-head {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .tc-title {{ font-size: 16px; font-weight: 750; color: #F8FAFC; }}
  .tc-sub {{ font-size: 11.5px; color: #64748B; }}
  .cmp-row {{ display: grid; grid-template-columns: 128px 1fr 98px; align-items: center; gap: 10px; }}
  .cmp-row .note-sm {{ grid-column: 2 / 4; font-size: 11.5px; color: #94A3B8; margin-top: -6px; }}
  .mode-lbl {{ font-size: 12px; font-weight: 700; }}
  .bad {{ color: #F87171; }}
  .good {{ color: #34D399; }}
  .track {{ height: 11px; border-radius: 999px; background: rgba(255,255,255,0.06); overflow: hidden; }}
  .fill-bad {{ height: 100%; border-radius: 999px; background: linear-gradient(90deg,#DC2626,#F87171); }}
  .fill-good {{ height: 100%; border-radius: 999px; background: linear-gradient(90deg,#059669,#34D399); }}
  .res-txt {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 12.5px; font-weight: 800; text-align: right; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>Teil 4 · Die Thinking-Tax-Falle</div>
        <h1>Warum weniger „Thinking“ oft besser ist</h1>
        <p class="sub">Unbegrenztes Default-Reasoning führt zu Endlos-Loops &amp; Cutoffs — Budgetierung löst das Problem</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">Flash-Next</div><div class="kpi-val" style="color:#34D399;">11/11</div><div class="kpi-sub">in 4.1m (effort=low)</div></div>
        <div class="kpi"><div class="kpi-lbl">Inkling 2 Mini</div><div class="kpi-val" style="color:#34D399;">3.7 Min</div><div class="kpi-sub">100% im No-Think</div></div>
        <div class="kpi"><div class="kpi-lbl">Speedup 27B</div><div class="kpi-val" style="color:#FBBF24;">13.6×</div><div class="kpi-sub">57.8m statt 785.8m</div></div>
      </div>
    </div>
    <div class="grid4">{''.join(cards)}</div>
    <div class="footer">
      <span><strong>Regel:</strong> Für Agenten-Pipelines immer reasoning_effort deckeln (low/none)</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_05() -> str:
    rows = [
        ("Qwen 3.6 35B-A3B", "MOE", 181.2, 104.1, "+4.5 GB KV", True),
        ("Groot 19B-A3B", "MOE", 191.5, 99.4, "+3.5 GB KV", True),
        ("Inkling 2 Mini", "LOOP-MOE", 134.8, 89.5, "+5.5 GB KV", True),
        ("Qwen 3.8 Flash Next", "MOE", 91.8, 67.5, "+6.2 GB KV", True),
        ("Nemotron 3.5 Bolt", "MAMBA-MOE", 67.2, 49.4, "+3.9 GB KV · 3.81× Batch", True),
        ("Gemma 4 31B", "DENSE", 43.2, 13.3, "+18.7 GB KV!", False),
        ("Llama 3.3 70B", "DENSE", 11.0, 5.4, "+40.0 GB KV!", False),
    ]
    rows_html = []
    for idx, (name, arch, t1, t128, kv, is_moe) in enumerate(rows):
        bg_row = "rgba(255,255,255,0.025)" if idx % 2 == 0 else "transparent"
        pill_cls = "pill-local" if is_moe else "pill-bad"
        bar128_grad = "linear-gradient(90deg,#059669,#34D399)" if is_moe else "linear-gradient(90deg,#DC2626,#F87171)"
        col128 = "#34D399" if is_moe else "#F87171"
        w1 = (t1 / 200.0) * 100.0
        w128 = max(2.0, (t128 / 200.0) * 100.0)
        rows_html.append(f"""
        <div class="row5" style="background:{bg_row};">
          <div class="m-info"><span class="pill {pill_cls}">{arch}</span><span class="m-name">{escape(name)}</span></div>
          <div class="bars">
            <div class="bline"><div class="track"><div class="fill" style="width:{w1:.1f}%;background:linear-gradient(90deg,#2563EB,#60A5FA);"></div></div><span class="v" style="color:#60A5FA;">{t1:.1f} @ 1k</span></div>
            <div class="bline"><div class="track"><div class="fill" style="width:{w128:.1f}%;background:{bar128_grad};"></div></div><span class="v" style="color:{col128};">{t128:.1f} @ 128k</span></div>
          </div>
          <div class="kv" style="color:{'#94A3B8' if is_moe else '#F87171'};">{escape(kv)}</div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .pill-local {{ background: rgba(16,185,129,0.16); color: #34D399; border: 1px solid rgba(52,211,153,0.3); }}
  .pill-bad {{ background: rgba(248,113,113,0.16); color: #F87171; border: 1px solid rgba(248,113,113,0.3); }}
  .chart5 {{ display: flex; flex-direction: column; gap: 6px; padding: 6px 0; }}
  .row5 {{ display: grid; grid-template-columns: 270px 1fr 185px; align-items: center; gap: 14px; padding: 7px 12px; border-radius: 10px; }}
  .m-info {{ display: flex; align-items: center; gap: 8px; }}
  .pill {{ font-size: 9.5px; font-weight: 800; padding: 2px 7px; border-radius: 999px; flex-shrink: 0; }}
  .m-name {{ font-size: 13.5px; font-weight: 650; color: #F1F5F9; }}
  .bars {{ display: flex; flex-direction: column; gap: 4px; }}
  .bline {{ display: grid; grid-template-columns: 1fr 98px; align-items: center; gap: 10px; }}
  .track {{ height: 9px; border-radius: 999px; background: rgba(255,255,255,0.05); overflow: hidden; }}
  .fill {{ height: 100%; border-radius: 999px; }}
  .v {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 11.5px; font-weight: 750; }}
  .kv {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 12px; font-weight: 700; text-align: right; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>Teil 5 · Langkontext &amp; Architektur</div>
        <h1>128k Kontext: MoE &amp; Mamba schlagen Dense</h1>
        <p class="sub">Decode-Durchsatz (tok/s) bei 1k vs. 128k Kontext &amp; KV-Cache-Wachstum auf Apple Silicon</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">128k Leader</div><div class="kpi-val" style="color:#34D399;">104.1</div><div class="kpi-sub">tok/s (Qwen 3.6 MoE)</div></div>
        <div class="kpi"><div class="kpi-lbl">Batch-Sieger</div><div class="kpi-val" style="color:#60A5FA;">3.81×</div><div class="kpi-sub">Nemotron (230.6 tok/s)</div></div>
        <div class="kpi"><div class="kpi-lbl">Dense-Einbruch</div><div class="kpi-val" style="color:#F87171;">13.3</div><div class="kpi-sub">tok/s (Gemma 31B @ 128k)</div></div>
      </div>
    </div>
    <div class="chart5">{''.join(rows_html)}</div>
    <div class="footer">
      <span><strong>Blau:</strong> Decode @ 1k · <strong>Grün/Rot:</strong> Decode @ 128k (oMLX code_mixed)</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


def build_chart_06() -> str:
    rows = [
        ("Claude Opus 5.5", "CLOUD", 94.2, 100.0, "0 Cutoffs · Referenz"),
        ("Qwen 3.8 Flash Next", "EFFORT=LOW", 93.3, 100.0, "27/27 Praxis"),
        ("Inkling 2 Mini", "NO-THINK", 90.8, 100.0, "27/27 Praxis-Überraschung"),
        ("GPT-5.6 Terra", "CLOUD", 90.8, 76.5, "Over-Refusal & Formatfehler"),
        ("Groot 19B-A3B", "LOKAL", 86.1, 58.8, "93% LCB, aber Agenten-Lücken"),
        ("Mistral Small 3.2 24B", "LOKAL", 71.5, 45.5, "Nur 5/11 Praxis-Cases"),
    ]
    min_s, max_s = 40.0, 100.0
    pw = lambda v: max(3.0, ((v - min_s) / (max_s - min_s)) * 100.0)
    rows_html = []
    for idx, (name, tag, b_avg, p_pct, note) in enumerate(rows):
        bg_row = "rgba(255,255,255,0.025)" if idx % 2 == 0 else "transparent"
        is_drop = (b_avg - p_pct) > 10
        p_grad = "linear-gradient(90deg,#DC2626,#F87171)" if is_drop else "linear-gradient(90deg,#059669,#34D399)"
        p_col = "#F87171" if is_drop else "#34D399"
        rows_html.append(f"""
        <div class="row6" style="background:{bg_row};">
          <div class="m-info"><span class="m-name">{escape(name)}</span><span class="m-tag">{escape(tag)}</span></div>
          <div class="bars">
            <div class="bline"><div class="track"><div class="fill" style="width:{pw(b_avg):.1f}%;background:linear-gradient(90deg,#2563EB,#60A5FA);"></div></div><span class="v" style="color:#60A5FA;">{b_avg:.1f}% Benches</span></div>
            <div class="bline"><div class="track"><div class="fill" style="width:{pw(p_pct):.1f}%;background:{p_grad};"></div></div><span class="v" style="color:{p_col};">{p_pct:.1f}% Praxis</span></div>
          </div>
          <div class="note-r" style="color:{p_col};">{escape(note)}</div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
{BASE_CSS}
  .chart6 {{ display: flex; flex-direction: column; gap: 8px; padding: 8px 0; }}
  .row6 {{ display: grid; grid-template-columns: 235px 1fr 220px; align-items: center; gap: 14px; padding: 10px 14px; border-radius: 12px; }}
  .m-info {{ display: flex; flex-direction: column; gap: 2px; }}
  .m-name {{ font-size: 14px; font-weight: 700; color: #F1F5F9; }}
  .m-tag {{ font-size: 10.5px; font-weight: 700; color: #64748B; letter-spacing: 0.05em; }}
  .bars {{ display: flex; flex-direction: column; gap: 5px; }}
  .bline {{ display: grid; grid-template-columns: 1fr 112px; align-items: center; gap: 10px; }}
  .track {{ height: 10px; border-radius: 999px; background: rgba(255,255,255,0.05); overflow: hidden; }}
  .fill {{ height: 100%; border-radius: 999px; }}
  .v {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 12px; font-weight: 750; }}
  .note-r {{ font-size: 12.5px; font-weight: 650; text-align: right; }}
</style></head>
<body>
  <div class="bg-glow-1"></div><div class="bg-glow-2"></div>
  <div class="frame">
    <div class="header">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span>Teil 6 · Benchmarks vs. Realität</div>
        <h1>Warum Standard-Benchmarks allein täuschen</h1>
        <p class="sub">8 Standard-Benchmarks (Ø %) vs. 11 deterministische Engineering- &amp; Agenten-Tasks (Skala 40%–100%)</p>
      </div>
      <div class="kpis">
        <div class="kpi"><div class="kpi-lbl">100% Praxis</div><div class="kpi-val" style="color:#34D399;">3 Setups</div><div class="kpi-sub">Opus · Flash · Inkling</div></div>
        <div class="kpi"><div class="kpi-lbl">Größter Gap</div><div class="kpi-val" style="color:#F87171;">-27.3%p</div><div class="kpi-sub">Groot 19B-A3B</div></div>
        <div class="kpi"><div class="kpi-lbl">Praxis-Tasks</div><div class="kpi-val" style="color:#FBBF24;">27 Pkt.</div><div class="kpi-sub">ohne LLM-Judge</div></div>
      </div>
    </div>
    <div class="chart6">{''.join(rows_html)}</div>
    <div class="footer">
      <span><strong>Blau:</strong> 8-Benchmark-Ø · <strong>Grün/Rot:</strong> Praxis-Suite (JSON, SEARCH/REPLACE, 48k Memory, Safety)</span>
      <span><strong>Open Source:</strong> github.com/pepebe86/LLM-research</span>
    </div>
  </div>
</body></html>"""


if __name__ == "__main__":
    builders = {
        "00_llm_chronicles_cover": build_cover_llm_chronicles,
        "01_lokal_vs_cloud": build_chart_01,
        "02_ram_tiers": build_chart_02,
        "02a_local_llm_stack": build_chart_02a_stack,
        "02b_llm_categories": build_chart_02b_categories,
        "03_cloud_vs_ai_lift_and_shift": build_chart_03_lift_and_shift,
        "03_perf_tuning_cascade": build_chart_03_tuning_cascade,
        "04a_cloud_credits_vs_quality": build_chart_04a_cloud,
        "04b_local_tco_breakeven": build_chart_04b_local_tco,
        "04_cloud_vs_local_tco": build_chart_04_tco,
        "05_contrast_bench_vs_praxis": build_chart_05_contrast,
        "05b_praxis_mitigation": build_chart_05b_mitigation,
        "03_cloud_economics": build_chart_03,
        "04_thinking_tax": build_chart_04,
        "05_long_context_arch": build_chart_05,
        "06_bench_vs_praxis": build_chart_06,
    }
    for name, fn in builders.items():
        p = render_html_to_png(fn(), name)
        print("Built", p)
