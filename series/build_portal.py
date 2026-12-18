#!/usr/bin/env python3
"""Build a self-contained browsable HTML portal for TopoSpine Track 1 (Blogs, Papers, Seminars, YouTube, Manim & Whiteboards)."""

from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACK1 = ROOT / "series" / "track1-million-point"
BLOGS_MD = TRACK1 / "blogs"
BLOGS_HTML = TRACK1 / "blogs" / "html"
BLOGS_HTML.mkdir(parents=True, exist_ok=True)


def md_to_html(md_text: str) -> str:
    """Clean lightweight Markdown -> HTML converter preserving KaTeX math, tables, code blocks, and lists."""
    lines = md_text.splitlines()
    out: list[str] = []
    in_code = False
    in_ul = False
    in_ol = False
    in_table = False
    code_buf: list[str] = []
    table_rows: list[list[str]] = []

    def inline_fmt(s: str) -> str:
        s = html.escape(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
        return s

    def flush_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    def flush_table() -> None:
        nonlocal in_table, table_rows
        if not in_table:
            return
        out.append("<table>")
        for idx, row in enumerate(table_rows):
            if idx == 1 and all(re.fullmatch(r"[:\-\s]+", c) for c in row):
                continue
            tag = "th" if idx == 0 else "td"
            cells = "".join(f"<{tag}>{inline_fmt(c.strip())}</{tag}>" for c in row)
            out.append(f"<tr>{cells}</tr>")
        out.append("</table>")
        table_rows = []
        in_table = False

    for line in lines:
        if line.strip().startswith("```"):
            flush_lists()
            flush_table()
            if not in_code:
                in_code = True
                code_buf = []
            else:
                out.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
                in_code = False
            continue
        if in_code:
            code_buf.append(line)
            continue

        if line.strip().startswith("|") and line.strip().endswith("|"):
            flush_lists()
            in_table = True
            table_rows.append([c for c in line.strip().strip("|").split("|")])
            continue
        else:
            flush_table()

        stripped = line.strip()
        if not stripped:
            flush_lists()
            continue
        if stripped == "---":
            flush_lists()
            out.append("<hr/>")
            continue
        if stripped.startswith("# "):
            flush_lists()
            out.append(f"<h1>{inline_fmt(stripped[2:])}</h1>")
        elif stripped.startswith("## "):
            flush_lists()
            out.append(f"<h2>{inline_fmt(stripped[3:])}</h2>")
        elif stripped.startswith("### "):
            flush_lists()
            out.append(f"<h3>{inline_fmt(stripped[4:])}</h3>")
        elif stripped.startswith("> "):
            flush_lists()
            out.append(f"<blockquote>{inline_fmt(stripped[2:])}</blockquote>")
        elif stripped.startswith("- ") or stripped.startswith("* "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_fmt(stripped[2:])}</li>")
        elif re.match(r"^\d+\.\s+", stripped):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_fmt(re.sub(r'^\d+\.\s+', '', stripped))}</li>")
        else:
            flush_lists()
            out.append(f"<p>{inline_fmt(stripped)}</p>")

    flush_lists()
    flush_table()
    return "\n".join(out)


CSS = """
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: #102A43; background: #F8FAFC; margin: 0; line-height: 1.65; }
header { background: linear-gradient(135deg, #0B192C 0%, #102A43 100%); color: #fff; padding: 2.2rem 1.5rem; border-bottom: 4px solid #0E7C7B; }
header .wrap { max-width: 1080px; margin: 0 auto; }
header h1 { margin: 0 0 0.4rem 0; font-size: 1.95rem; }
header p { margin: 0; color: #CBD5E1; font-size: 1.02rem; }
main { max-width: 1080px; margin: 2rem auto; padding: 0 1.5rem 3rem 1.5rem; }
.card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1.15rem; margin: 1.2rem 0 2rem 0; }
.card { background: #fff; border: 1px solid #E2E8F0; border-radius: 12px; padding: 1.15rem 1.25rem; box-shadow: 0 2px 8px rgba(16,42,67,0.05); }
.card h3 { margin: 0 0 0.4rem 0; font-size: 1.08rem; color: #102A43; }
.card p { margin: 0.3rem 0 0.7rem 0; font-size: 0.92rem; color: #334E68; }
.tag { display: inline-block; font-size: 0.75rem; font-weight: 700; padding: 0.15rem 0.5rem; border-radius: 999px; background: #E6FFFA; color: #0E7C7B; margin-bottom: 0.45rem; }
.tag.deferred { background: #FEF3C7; color: #B45309; }
.btn { display: inline-block; font-size: 0.85rem; font-weight: 600; color: #fff; background: #0E7C7B; padding: 0.36rem 0.72rem; border-radius: 7px; text-decoration: none; margin: 0.2rem 0.3rem 0.2rem 0; }
.btn.sec { background: #102A43; }
.btn.amber { background: #D97706; }
article { background: #fff; border: 1px solid #E2E8F0; border-radius: 12px; padding: 2rem 2.2rem; box-shadow: 0 2px 10px rgba(16,42,67,0.05); }
img.hero { width: 100%; border-radius: 10px; border: 1px solid #CBD5E1; margin: 1rem 0; }
video { width: 100%; border-radius: 10px; border: 1px solid #1E293B; background: #0B192C; margin: 0.8rem 0; }
table { width: 100%; border-collapse: collapse; margin: 1.1rem 0; font-size: 0.92rem; }
th, td { border: 1px solid #CBD5E1; padding: 0.5rem 0.65rem; text-align: left; }
th { background: #102A43; color: #fff; }
tr:nth-child(even) { background: #F8FAFC; }
pre { background: #0F172A; color: #E2E8F0; padding: 1rem; border-radius: 8px; overflow-x: auto; font-size: 0.88rem; }
code { background: #EEF2F6; color: #0F172A; padding: 0.1rem 0.32rem; border-radius: 4px; font-size: 0.88em; }
pre code { background: transparent; color: inherit; padding: 0; }
blockquote { border-left: 4px solid #0E7C7B; background: #F0FDFA; margin: 1rem 0; padding: 0.65rem 1rem; color: #134E4A; border-radius: 0 8px 8px 0; }
nav.top { margin-bottom: 1.2rem; font-size: 0.92rem; }
nav.top a { color: #0E7C7B; font-weight: 600; text-decoration: none; margin-right: 1rem; }
"""

KATEX = """
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
  onload="renderMathInElement(document.body,{delimiters:[{left:'\\\\[',right:'\\\\]',display:true},{left:'$',right:'$',display:false}]});"></script>
"""

EPISODES = [
    ("ep00", "ep00_announcing_topospine.md", "Ep 00: Announcing TopoSpine", "../../whiteboards/wb00_announcing_topospine.jpg", "../../manim/rendered/ep00_announcing_topospine.mp4", "../../youtube/ep00_script.md"),
    ("ep01", "ep01_original_horn_idea.md", "Ep 01: The Original Horn Idea", "../../whiteboards/wb01_horn_to_million_point.jpg", "../../manim/rendered/ep01_horn_retraction.mp4", "../../youtube/ep01_script.md"),
    ("ep02", "ep02_cover_noninvariance_lean4.md", "Ep 02: Zero-Axiom Lean 4 Cover Non-Invariance", "../../whiteboards/wb02_cover_noninvariance_q4.jpg", "../../manim/rendered/ep02_cover_noninvariance_q4.mp4", "../../youtube/ep02_script.md"),
    ("ep03", "ep03_cad_abc_h3_duality.md", "Ep 03: CAD, Espresso & Berkeley ABC (H3 Duality)", "../../whiteboards/wb03_cad_abc_h3_duality.jpg", None, "../../youtube/ep03_script.md"),
    ("ep04", "ep04_million_point_mayer_vietoris.md", "Ep 04: Breaking the Million-Point Barrier (<19 ms)", "../../../../papers/H-million-point-abc-horn/fig_million_point_scaling.png", "../../manim/rendered/ep04_million_point_mayer_vietoris.mp4", "../../youtube/ep04_script.md"),
    ("ep05", "ep05_industrial_cad_compbio_quantum.md", "Ep 05: CAD, CompBio & Quantum at 10^6 Points", "../../whiteboards/wb05_three_pillar_cad.jpg", None, "../../youtube/ep05_script.md"),
    ("ep06", "ep06_million_gate_abc_roadmap.md", "Ep 06: Million-Gate ABC Roadmap & Track-2 Handoff", "../../whiteboards/wb00_announcing_topospine.jpg", None, "../../youtube/ep06_script.md"),
]


def main() -> None:
    # 1. Build 6 standalone blog HTML pages with embedded whiteboards & playable Manim videos
    for slug, md_file, title, hero_img, video_rel, yt_rel in EPISODES:
        body_html = md_to_html((BLOGS_MD / md_file).read_text())
        media_block = f'<img class="hero" src="{hero_img}" alt="{html.escape(title)}"/>'
        if video_rel:
            media_block += f'<h3>Manim Animation Preview</h3><video controls preload="metadata" src="{video_rel}"></video>'
        page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} — TopoSpine Track 1</title><style>{CSS}</style>{KATEX}</head>
<body>
<header><div class="wrap"><h1>{html.escape(title)}</h1><p>TopoSpine Track 1: The Million-Point &amp; Million-Cube Trace</p></div></header>
<main>
<nav class="top"><a href="../../index.html">&larr; Back to Media &amp; Series Portal</a> <a href="{yt_rel}">YouTube Teleprompter Script (.md)</a> <a href="../{md_file}">Raw Markdown (.md)</a></nav>
<article>{media_block}{body_html}</article>
</main></body></html>"""
        (BLOGS_HTML / f"{slug}.html").write_text(page)

    # 2. Build Master Track-1 Portal HTML
    ep_cards = []
    for slug, md_file, title, hero_img, video_rel, yt_rel in EPISODES:
        wb_link = hero_img.replace("../../../../", "../../").replace("../../../", "../").replace("../../", "")
        vid_btn = f'<a class="btn amber" href="{video_rel.replace("../../", "")}">Watch Manim MP4</a>' if video_rel else ""
        ep_cards.append(
            f'<div class="card"><span class="tag">TRACK 1 · {slug.upper()}</span>'
            f'<h3>{html.escape(title)}</h3>'
            f'<a class="btn" href="blogs/html/{slug}.html">Read HTML Blog</a>'
            f'<a class="btn sec" href="youtube/{slug}_script.md">YouTube Script</a>'
            f'{vid_btn}</div>'
        )

    portal = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TopoSpine Media Portal — Track 1 (Million-Point &amp; Million-Cube)</title><style>{CSS}</style></head>
<body>
<header><div class="wrap">
  <h1>TopoSpine: Blogs, arXiv Papers, Seminars, YouTube Scripts, Manim &amp; Whiteboards</h1>
  <p><strong>Track 1 (ACTIVE):</strong> Announcing TopoSpine → Horn → Million-Point CAD / CompBio / Quantum (C45–C67) &nbsp;|&nbsp; <strong>Track 2 (DEFERRED):</strong> Weighted Hodge Laplacians</p>
</div></header>
<main>
  <div class="card" style="margin-bottom:1.2rem">
    <span class="tag">FIELD STUDIES · THREE INTERACTIVE EPISODES</span>
    <h3>Watch the barcode form</h3>
    <p>Grow disks around San Francisco stops, compare two noisy shapes by cup product, and rotate a shell of SDSS galaxies.</p>
    <a class="btn" href="../../applications/homological/barcode-lab/index.html#transit">01 · Transit gaps</a>
    <a class="btn" href="../../applications/homological/barcode-lab/index.html#shapes">02 · Two shapes</a>
    <a class="btn" href="../../applications/homological/barcode-lab/index.html#cosmos">03 · Cosmic voids</a>
  </div>
  <div class="card" style="border-left:4px solid var(--teal);margin-bottom:1.2rem">
    <span class="tag">SPRINGBOARD RELEASE · v0.1-horn-springboard</span>
    <h3>Launch Bundle: Announcement + Horn Theory Paper A/E + Seminar 1 + Episode 01</h3>
    <p>Self-contained press &amp; research kit from which the rest of TopoSpine springboards (with SHA-256 manifest).</p>
    <a class="btn" href="../../releases/v0.1-horn-springboard/index.html">Open Springboard Release</a>
    <a class="btn sec" href="../../releases/v0.1-horn-springboard/RELEASE_NOTES.md">Release Notes</a>
  </div>
  <h2>1. Track-1 Blog Articles &amp; YouTube Teleprompter Scripts (Episode 00 + Episodes 01–06)</h2>
  <div class="card-grid">{"".join(ep_cards)}</div>

  <h2>2. Compiled 16:9 Beamer PDF Seminar Decks (3 Modular 45-Min Lectures)</h2>
  <div class="card-grid">
    <div class="card"><span class="tag">SEMINAR 1 · PDF</span><h3>From Horn Retraction to Zero-Axiom Lean 4</h3><p>Free-face pairs, radial retraction, active horn R_f, Q4 Cover Non-Invariance theorems.</p><a class="btn" href="seminars/seminar1_horn_and_lean4.pdf">Open Seminar 1 PDF</a></div>
    <div class="card"><span class="tag">SEMINAR 2 · PDF</span><h3>CAD &amp; Berkeley ABC: H3 Complement Duality</h3><p>Thread-safe C11 Espresso, 369/369 PLAs, patched ABC horn_sop, Conjecture E1.</p><a class="btn" href="seminars/seminar2_cad_espresso_abc.pdf">Open Seminar 2 PDF</a></div>
    <div class="card"><span class="tag">SEMINAR 3 · PDF</span><h3>Breaking 1M Points: CAD, CompBio &amp; Quantum</h3><p>eps-persistence, 2-pass Mayer-Vietoris tiling, live 100^3 &amp; 128^3 certified results.</p><a class="btn" href="seminars/seminar3_million_point_industries.pdf">Open Seminar 3 PDF</a></div>
  </div>

  <h2>3. Compiled arXiv Papers (Papers A–H)</h2>
  <div class="card-grid">
    <div class="card"><span class="tag">PAPER H · TRACK 1</span><h3>Breaking the Million-Point Barrier with ABC &amp; Horn</h3><p>8 pages — Lean 4 Cover Non-Invariance, C11 Espresso/ABC, live 1M &amp; 2.1M point scaling, Conjecture E1.</p><a class="btn" href="../../papers/H-million-point-abc-horn/main.pdf">Open Paper H PDF</a></div>
    <div class="card"><span class="tag deferred">PAPER G · TRACK 2 DEFERRED</span><h3>Metric-Weighted Sparse Hodge Laplacians</h3><p>10 pages — 961x CSC compression, W_k self-adjointness, 3-way Hodge decomposition, off-grid embeddings.</p><a class="btn sec" href="../../papers/G-weighted-hodge-laplacians/main.pdf">Open Paper G PDF</a> <a class="btn amber" href="../track2-hodge-deferred/README.md">Track-2 Status</a></div>
    <div class="card"><span class="tag">FOUNDATIONS · PAPERS A–F</span><h3>TopoSpine Core &amp; Native C Preprints</h3><p>Paper A (Cyclic Core), B (Certified Synthesis), C (Bio/ABC), D (Operators), E (TDA Horn), F (Native C/ABC).</p>
      <a class="btn sec" href="../../papers/A-cyclic-core/main.pdf">Paper A</a>
      <a class="btn sec" href="../../papers/E-tda-horn-programs/main.pdf">Paper E</a>
      <a class="btn sec" href="../../papers/F-native-c-horn-espresso-abc/main.pdf">Paper F</a>
    </div>
  </div>

  <h2>4. Rendered Manim CE v0.22.1 Animations (720p30 MP4)</h2>
  <div class="card-grid">
    <div class="card"><h3>Ep 01: Cubical Horn Retraction</h3><video controls preload="metadata" src="manim/rendered/ep01_horn_retraction.mp4"></video></div>
    <div class="card"><h3>Ep 02: Lean 4 Cover Non-Invariance</h3><video controls preload="metadata" src="manim/rendered/ep02_cover_noninvariance_q4.mp4"></video></div>
    <div class="card"><h3>Ep 04: Million-Point Mayer-Vietoris</h3><video controls preload="metadata" src="manim/rendered/ep04_million_point_mayer_vietoris.mp4"></video></div>
  </div>

  <h2>5. Studio Whiteboard Gallery (16:9 High-Res)</h2>
  <div class="card-grid">
    <div class="card"><h3>WB 00: Announcing TopoSpine</h3><img class="hero" src="whiteboards/wb00_announcing_topospine.jpg" alt="WB00"/></div>
    <div class="card"><h3>WB 01: Horn to Million-Point</h3><img class="hero" src="whiteboards/wb01_horn_to_million_point.jpg" alt="WB01"/></div>
    <div class="card"><h3>WB 02: Lean 4 Cover Non-Invariance</h3><img class="hero" src="whiteboards/wb02_cover_noninvariance_q4.jpg" alt="WB02"/></div>
    <div class="card"><h3>WB 03: CAD &amp; ABC H3 Duality</h3><img class="hero" src="whiteboards/wb03_cad_abc_h3_duality.jpg" alt="WB03"/></div>
    <div class="card"><h3>WB 04: 3-Industry 1M Workflow</h3><img class="hero" src="whiteboards/wb04_industrial_1M_workflow.jpg" alt="WB04"/></div>
    <div class="card"><h3>WB 05: Three-Pillar CAD (C67)</h3><img class="hero" src="whiteboards/wb05_three_pillar_cad.jpg" alt="WB05"/></div>
  </div>

  <h2>6. Three-Pillar CAD Expansion (Claim C67)</h2>
  <div class="card-grid">
    <div class="card"><span class="tag">PHYSICAL · VLSI · FUNCTIONAL</span>
      <h3>Dedicated CAD Package + Live Runner</h3>
      <p>Physical 3-manifolds + STL voxelizer; 1M-gcell M1–M16 VLSI + ISPD .gr (12/12, 56×); Verilog→Yosys→ABC horn_sop with 100% SAT cec.</p>
      <a class="btn" href="../examples/fig_cad_three_pillars.png">Open Summary Figure</a>
      <a class="btn sec" href="../examples/cad_three_pillars_results.json">Results JSON</a>
      <a class="btn amber" href="../../docs/sherlock/SHERLOCK_THREE_PILLAR_CAD_2026-12-15.md">Sherlock Log</a>
    </div>
    <div class="card"><span class="tag">LAUNCH · EP 00</span>
      <h3>Announcement + 1-Year Push Plan</h3>
      <p>What TopoSpine is, what ships today (C45–C67), and the Q1–Q4 calendar through Track-2 activation.</p>
      <a class="btn" href="blogs/html/ep00.html">Read Launch Blog</a>
      <a class="btn sec" href="youtube/ep00_script.md">YouTube Script</a>
      <a class="btn amber" href="whiteboards/wb00_announcing_topospine.jpg">Whiteboard</a>
    </div>
  </div>
</main></body></html>"""
    (TRACK1 / "index.html").write_text(portal)
    print("Built HTML portal:", TRACK1 / "index.html", "and", len(EPISODES), "episode HTML pages in", BLOGS_HTML)


if __name__ == "__main__":
    main()
