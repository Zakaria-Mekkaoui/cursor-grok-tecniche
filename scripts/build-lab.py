#!/usr/bin/env python3
"""Generate interactive HTML lab from techniques JSON."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      min-height: 100vh;
      background: #0a0e14;
      color: #e6edf3;
      font-family: 'DM Sans', system-ui, sans-serif;
      line-height: 1.6;
    }}
    a {{ color: #58a6ff; }}
    .hero {{
      max-width: 800px;
      margin: 0 auto;
      padding: 64px 24px 40px;
      border-bottom: 1px solid #21262d;
    }}
    .label {{
      font-family: 'JetBrains Mono', monospace;
      font-size: 10px;
      letter-spacing: 0.2em;
      text-transform: uppercase;
      color: #8b949e;
      margin-bottom: 16px;
    }}
    h1 {{ font-size: clamp(32px, 8vw, 52px); font-weight: 700; line-height: 1.1; }}
    h1 span {{ color: #3fb950; }}
    .lead {{ margin-top: 20px; color: #8b949e; max-width: 560px; font-size: 15px; }}
    .meta {{
      margin-top: 28px;
      display: flex; gap: 24px; flex-wrap: wrap;
      font-size: 13px; color: #8b949e;
    }}
    .meta strong {{ color: #e6edf3; display: block; font-size: 22px; }}
    .disclaimer {{
      margin-top: 24px;
      padding: 14px 16px;
      background: #161b22;
      border: 1px solid #30363d;
      border-radius: 8px;
      font-size: 12px;
      color: #8b949e;
    }}
    nav {{
      position: sticky; top: 0; z-index: 10;
      background: rgba(10, 14, 20, 0.92);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid #21262d;
      padding: 12px 24px;
      display: flex; flex-wrap: wrap; gap: 8px;
      max-width: 800px; margin: 0 auto;
    }}
    .pill {{
      padding: 6px 12px; border-radius: 20px;
      border: 1px solid #30363d; background: transparent;
      color: #8b949e; font-size: 11px; cursor: pointer;
      font-family: 'JetBrains Mono', monospace;
    }}
    .pill:hover, .pill.active {{ border-color: #3fb950; color: #3fb950; }}
    main {{ max-width: 800px; margin: 0 auto; padding: 40px 24px 80px; }}
    .section {{ margin-bottom: 48px; scroll-margin-top: 72px; }}
    .section h2 {{
      font-size: 20px; margin-bottom: 16px; padding-bottom: 12px;
      border-bottom: 1px solid #21262d; color: #e6edf3;
    }}
    .card {{
      background: #161b22; border: 1px solid #21262d;
      border-radius: 10px; margin-bottom: 10px; overflow: hidden;
      cursor: pointer; transition: border-color 0.15s;
    }}
    .card:hover {{ border-color: #30363d; }}
    .card.open {{ border-color: #388bfd44; }}
    .card-head {{
      display: flex; align-items: center; gap: 12px;
      padding: 14px 18px; user-select: none;
    }}
    .num {{
      font-family: 'JetBrains Mono', monospace;
      font-size: 11px; color: #484f58; min-width: 26px;
    }}
    .card-title {{ flex: 1; font-weight: 600; font-size: 14px; }}
    .tag {{
      font-family: 'JetBrains Mono', monospace;
      font-size: 9px; padding: 3px 8px; border-radius: 4px;
      text-transform: uppercase; letter-spacing: 0.05em;
    }}
    .tag-cursor {{ background: #388bfd22; color: #58a6ff; }}
    .tag-grok {{ background: #3fb95022; color: #3fb950; }}
    .tag-both {{ background: #d2992222; color: #e3b341; }}
    .arrow {{ color: #484f58; font-size: 11px; transition: transform 0.2s; }}
    .card.open .arrow {{ transform: rotate(180deg); }}
    .card-body {{
      display: none; padding: 0 18px 16px 56px;
      font-size: 13.5px; color: #8b949e; line-height: 1.75;
    }}
    .card.open .card-body {{ display: block; }}
    .source {{
      margin-top: 10px; font-size: 11px;
      font-family: 'JetBrains Mono', monospace; color: #484f58;
    }}
    footer {{
      text-align: center; padding: 32px 24px;
      font-size: 12px; color: #484f58; border-top: 1px solid #21262d;
    }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="label">{hero_label}</div>
    <h1>{hero_title} <span>{hero_highlight}</span></h1>
    <p class="lead">{hero_lead}</p>
    <div class="meta">
      <div><strong>{count}</strong>{meta_techniques}</div>
      <div><strong>{modules}</strong>{meta_modules}</div>
      <div><strong>2026</strong>{meta_verified}</div>
    </div>
    <div class="disclaimer">{disclaimer}</div>
  </header>
  <nav id="nav">{nav_pills}</nav>
  <main>{sections}</main>
  <footer>
    <p>{footer_author}</p>
    <p style="margin-top:8px"><a href="../SOURCES.md">{footer_sources}</a></p>
  </footer>
  <script>
    function toggleCard(el) {{ el.classList.toggle('open'); }}
    function scrollTo(id, btn) {{
      document.getElementById(id)?.scrollIntoView({{ behavior: 'smooth' }});
      document.querySelectorAll('.pill').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
    }}
  </script>
</body>
</html>
"""


def tag_class(tool: str) -> str:
    t = tool.lower()
    if t == "cursor":
        return "tag-cursor"
    if t == "grok":
        return "tag-grok"
    return "tag-both"


def render(lang: str, data: dict) -> str:
    nav_pills = []
    sections = []
    num = 0
    for sec in data["sections"]:
        sid = sec["id"]
        nav_pills.append(
            f'<button class="pill" onclick="scrollTo(\'{sid}\', this)">{sec["nav"]}</button>'
        )
        cards = []
        for t in sec["techniques"]:
            num += 1
            cards.append(
                f"""<div class="card" onclick="toggleCard(this)">
  <div class="card-head">
    <span class="num">{num:02d}</span>
    <span class="card-title">{t['title']}</span>
    <span class="tag {tag_class(t['tool'])}">{t['tool']}</span>
    <span class="arrow">▼</span>
  </div>
  <div class="card-body">
    {t['body']}
    <div class="source">↳ {t['source']}</div>
  </div>
</div>"""
            )
        sections.append(
            f'<section class="section" id="{sid}"><h2>{sec["title"]}</h2>{"".join(cards)}</section>'
        )

    meta = data["meta"]
    return HTML_TEMPLATE.format(
        lang=lang,
        title=meta["title"],
        hero_label=meta["hero_label"],
        hero_title=meta["hero_title"],
        hero_highlight=meta["hero_highlight"],
        hero_lead=meta["hero_lead"],
        count=len([t for s in data["sections"] for t in s["techniques"]]),
        meta_techniques=meta["meta_techniques"],
        modules=len(data["sections"]),
        meta_modules=meta["meta_modules"],
        meta_verified=meta["meta_verified"],
        disclaimer=meta["disclaimer"],
        nav_pills="".join(nav_pills),
        sections="".join(sections),
        footer_author=meta["footer_author"],
        footer_sources=meta["footer_sources"],
    )


def main() -> None:
    lang = sys.argv[1] if len(sys.argv) > 1 else "it"
    folder = ROOT / lang
    json_path = folder / ("tecniche.json" if lang == "it" else "techniques.json")
    out_name = "cursor-grok-tecniche.html" if lang == "it" else "cursor-grok-techniques.html"
    data = json.loads(json_path.read_text(encoding="utf-8"))
    html = render(lang, data)
    out_path = folder / out_name
    out_path.write_text(html, encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()