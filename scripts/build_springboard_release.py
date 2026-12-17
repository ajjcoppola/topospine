#!/usr/bin/env python3
"""Assemble the self-contained TopoSpine v0.1-horn-springboard launch release.

Design guarantees:
  1. Upfront Open-Source GitHub framing ("community of one -> more than one",
     inviting co-authors, contributors, and datasets).
  2. Clean two-part separation:
       - PART I:  Releasing Today (v0.1-horn-springboard: Announcement, Ep 01 Horn Blog,
                  Breakthrough Paper A + Paper E, Seminar 1 + Paper A Talk, Whiteboards)
       - PART II: Future Releases (Next 12 Months — Waves 1, 2, 3 roadmap)
  3. Every clickable link on index.html targets a rendered HTML page (including
     embedded PDF & video viewer pages + rendered Markdown docs) inside the release
     directory, plus a zero-dependency local HTTP server (`serve.py`) so every link
     works cleanly in Cursor's browser, Safari, Chrome, and static hosting.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import re
import shutil
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "series"))
from build_portal import CSS, KATEX, md_to_html  # noqa: E402

RELEASE_TAG = "v0.1-horn-springboard"
RELEASE_DIR = ROOT / "releases" / RELEASE_TAG
TRACK1 = ROOT / "series" / "track1-million-point"
GITHUB_URL = "https://github.com/ajjcoppola/topospine"
GITHUB_ISSUES = f"{GITHUB_URL}/issues"

ASSET_MAP: list[tuple[str, Path, str]] = [
    # Announcement
    ("announcement/ep00_announcing_topospine.md", TRACK1 / "blogs" / "ep00_announcing_topospine.md", "Announcement blog (Markdown)"),
    ("announcement/ep00_youtube_script.md", TRACK1 / "youtube" / "ep00_script.md", "Announcement video script (Markdown)"),
    ("announcement/ep00_announcing_topospine.mp4", TRACK1 / "manim" / "rendered" / "ep00_announcing_topospine.mp4", "Announcement Manim preview (MP4)"),
    # Initial Horn breakthrough blog
    ("blog/ep01_original_horn_idea.md", TRACK1 / "blogs" / "ep01_original_horn_idea.md", "Initial Horn theory blog — Ep 01 (Markdown)"),
    ("blog/ep01_youtube_script.md", TRACK1 / "youtube" / "ep01_script.md", "Episode 01 video script (Markdown)"),
    ("blog/ep01_horn_retraction.mp4", TRACK1 / "manim" / "rendered" / "ep01_horn_retraction.mp4", "Episode 01 Manim animation (MP4)"),
    # Horn theory breakthrough paper (+ Wave-1 companion)
    ("paper/PaperA_Horn_Retraction_Espresso_Horn.pdf", ROOT / "papers" / "A-cyclic-core" / "main.pdf", "Paper A — Horn Retraction, Roth Extremals, and Espresso-Horn (Primary)"),
    ("paper/PaperA_intuition_examples.pdf", ROOT / "papers" / "A-cyclic-core" / "intuition_examples.pdf", "Paper A ancillary — 2D grid intuition examples"),
    ("paper/PaperE_TDA_Horn_Programs_Companion.pdf", ROOT / "papers" / "E-tda-horn-programs" / "main.pdf", "Paper E — Wave-1 TDA Horn programs companion"),
    # Seminars
    ("seminar/Seminar1_Horn_Retraction_and_Lean4.pdf", TRACK1 / "seminars" / "seminar1_horn_and_lean4.pdf", "Track-1 Seminar 1 — Horn Retraction & Zero-Axiom Lean 4 (16:9 Beamer PDF)"),
    ("seminar/PaperA_Graduate_Seminar_Horn_Theory.pdf", ROOT / "papers" / "A-cyclic-core" / "talk" / "main.pdf", "Paper A Graduate Seminar — Horn Retraction, Roth Extremals & Espresso-Horn"),
    ("seminar/seminar_speaker_guide.md", TRACK1 / "seminars" / "million_point_seminar_guide.md", "Speaker guide, timings & tough Q&A prep (Markdown)"),
    # Whiteboards
    ("whiteboards/wb00_announcing_topospine.jpg", TRACK1 / "whiteboards" / "wb00_announcing_topospine.jpg", "WB 00 — Announcing TopoSpine & 1-Year Plan"),
    ("whiteboards/wb01_horn_to_million_point.jpg", TRACK1 / "whiteboards" / "wb01_horn_to_million_point.jpg", "WB 01 — From Horn Retraction to Million-Point Optimization"),
    ("whiteboards/wb02_cover_noninvariance_q4.jpg", TRACK1 / "whiteboards" / "wb02_cover_noninvariance_q4.jpg", "WB 02 — Zero-Axiom Lean 4 Cover Non-Invariance"),
    ("whiteboards/wb05_three_pillar_cad.jpg", TRACK1 / "whiteboards" / "wb05_three_pillar_cad.jpg", "WB 05 — Three-Pillar CAD Future Wave Preview (C67)"),
]

# Collateral summary documents (`*-summary.md`):
# (dst_rel_md, src_path, label, primary_viewer_rel, subtitle)
SUMMARY_MAP: list[tuple[str, Path, str, str, str]] = [
    (
        "announcement/ep00_announcing_topospine-summary.md",
        TRACK1 / "blogs" / "ep00_announcing_topospine-summary.md",
        "Ep 00: Announcing TopoSpine (Open Source on GitHub)",
        "announcement/ep00_announcing_topospine.html",
        "Launch announcement, community-of-one call, Today vs. Future split",
    ),
    (
        "blog/ep01_original_horn_idea-summary.md",
        TRACK1 / "blogs" / "ep01_original_horn_idea-summary.md",
        "Ep 01: The Original Horn Idea (Initial Technical Blog)",
        "blog/ep01_original_horn_idea.html",
        "Active Horn retraction R_f, covering non-vacuity, Paper A map",
    ),
    (
        "paper/PaperA_Horn_Retraction_Espresso_Horn-summary.md",
        ROOT / "papers" / "A-cyclic-core" / "paper-a-horn-retraction-summary.md",
        "Paper A: Horn Retraction, Roth Extremals & Espresso-Horn",
        "paper/paper_a.html",
        "Primary breakthrough paper — Layer-0 cyclic cores, H1–H4, E1, Lean 4",
    ),
    (
        "paper/PaperA_intuition_examples-summary.md",
        ROOT / "papers" / "A-cyclic-core" / "intuition_examples-summary.md",
        "Paper A Ancillary: 2D Grid Intuition Examples",
        "paper/paper_a_intuition.html",
        "Layer-1 2D grid surrogates, far-side audits, star/link visuals",
    ),
    (
        "paper/PaperE_TDA_Horn_Programs_Companion-summary.md",
        ROOT / "papers" / "E-tda-horn-programs" / "paper-e-tda-horn-programs-summary.md",
        "Paper E: Horn Retraction & Controlled Chains for Certified TDA Spines",
        "paper/paper_e.html",
        "Wave-1 program companion — covering_horn, SpineTower (L, U), Espresso/ABC",
    ),
    (
        "seminar/Seminar1_Horn_Retraction_and_Lean4-summary.md",
        TRACK1 / "seminars" / "seminar1_horn_and_lean4-summary.md",
        "Seminar 1: From Horn Retraction to Zero-Axiom Lean 4",
        "seminar/seminar1.html",
        "45-min Track-1 launch seminar deck (16:9 Beamer PDF)",
    ),
    (
        "seminar/PaperA_Graduate_Seminar_Horn_Theory-summary.md",
        ROOT / "papers" / "A-cyclic-core" / "talk" / "paper-a-graduate-seminar-summary.md",
        "Paper A Graduate Seminar: Horn Retraction & Espresso-Horn",
        "seminar/paper_a_talk.html",
        "1-hour theorem-first math & EDA graduate seminar deck",
    ),
    (
        "whiteboards/whiteboards-pack-summary.md",
        TRACK1 / "whiteboards" / "whiteboards-pack-summary.md",
        "Studio Whiteboard Pack (WB 00, 01, 02, 05)",
        "whiteboards/gallery.html",
        "Four 16:9 studio diagrams anchoring today's launch and future waves",
    ),
    (
        "blog/video-collateral-summary.md",
        TRACK1 / "manim" / "video-collateral-summary.md",
        "Manim & Video Collateral (Ep 00 + Ep 01)",
        "blog/ep01_video.html",
        "Rendered Manim CE animations + word-for-word YouTube scripts",
    ),
]

EXTRA_CSS = """
.banner{background:#0e7c7b;color:#fff;padding:.35rem .8rem;border-radius:999px;font-size:.82rem;font-weight:700;display:inline-block;margin-bottom:.6rem}
.banner.oss{background:#1E293B;border:1px solid #38BDF8;color:#E0F2FE;margin-left:.45rem}
.hero-actions{margin-top:1rem;display:flex;flex-wrap:wrap;gap:.55rem;align-items:center}
.btn.gh{background:#24292F;border:1px solid #64748B}
.btn.gh:hover{background:#334155}
.btn:hover{filter:brightness(1.08)}
.callout-oss{background:linear-gradient(135deg,#F0FDFA 0%,#EFF6FF 100%);border:2px solid #0E7C7B;border-radius:12px;padding:1.25rem 1.4rem;margin:0 0 1.8rem 0}
.callout-oss h2{margin:0 0 .45rem 0;font-size:1.22rem;color:#0F172A}
.callout-oss p{margin:.35rem 0;color:#1E293B;font-size:.96rem}
.section-pill{display:inline-block;font-size:.78rem;font-weight:800;letter-spacing:.04em;text-transform:uppercase;padding:.22rem .7rem;border-radius:999px;margin-bottom:.35rem}
.pill-today{background:#DCFCE7;color:#166534}
.pill-future{background:#FEF3C7;color:#92400E}
.part-head{border-bottom:2px solid #CBD5E1;padding-bottom:.5rem;margin:2.1rem 0 1.1rem 0}
.part-head h2{margin:.15rem 0 .25rem 0;font-size:1.45rem;color:#0F172A}
.part-head p{margin:0;color:#475569;font-size:.95rem}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:1.1rem;margin:.9rem 0 1.6rem 0}
.pdf-frame{width:100%;height:78vh;min-height:620px;border:1px solid #CBD5E1;border-radius:10px;background:#fff}
.wb-thumb{width:100%;border-radius:8px;border:1px solid #CBD5E1;margin:.6rem 0;display:block}
.wave-card{border-top:4px solid #D97706;background:#FFFBEB}
.wave-card h3{color:#78350F}
.oss-strip{display:flex;flex-wrap:wrap;gap:.6rem;margin-top:.75rem}
"""


def _open_external_links_new_tab(body_html: str) -> str:
    return re.sub(
        r'<a href="(https?://[^"]+)">',
        r'<a href="\1" target="_blank" rel="noopener">',
        body_html,
    )


def _rewrite_release_links(body_html: str) -> str:
    replacements = {
        'href="ep00_announcing_topospine.md"': 'href="../announcement/ep00_announcing_topospine.html"',
        'href="../../../releases/v0.1-horn-springboard/index.html"': 'href="../index.html"',
        'href="../../../docs/claim-ledger.md"': 'href="../release_notes.html"',
    }
    for old, new in replacements.items():
        body_html = body_html.replace(old, new)
    return _open_external_links_new_tab(body_html)


def _top_nav(home_href: str, extra_links: list[tuple[str, str]] | None = None) -> str:
    items = [f'<a href="{home_href}">&larr; Back to Springboard Launch Page ({RELEASE_TAG})</a>']
    for label, href in (extra_links or []):
        attrs = ' target="_blank" rel="noopener"' if href.startswith(("http://", "https://")) else ""
        items.append(f'<a href="{href}"{attrs}>{html.escape(label)}</a>')
    items.append(f'<a href="{GITHUB_URL}" target="_blank" rel="noopener">GitHub Repo (Open Source) &nearr;</a>')
    return '<nav class="top">' + " ".join(items) + "</nav>"


def render_standalone_blog(
    *,
    md_path: Path,
    out_html: Path,
    title: str,
    subtitle: str,
    hero_rel: str,
    video_rel: str,
    raw_md_rel: str,
    yt_html_rel: str,
) -> None:
    body_html = _rewrite_release_links(md_to_html(md_path.read_text()))
    media_block = (
        f'<img class="hero" src="{hero_rel}" alt="{html.escape(title)}"/>'
        f'<h3>Manim Animation Preview</h3>'
        f'<video controls preload="metadata" src="{video_rel}"></video>'
    )
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} — TopoSpine Open Source ({RELEASE_TAG})</title><style>{CSS}{EXTRA_CSS}</style>{KATEX}</head>
<body>
<header><div class="wrap">
  <span class="banner">OPEN SOURCE ON GITHUB</span>
  <h1>{html.escape(title)}</h1>
  <p>{html.escape(subtitle)}</p>
</div></header>
<main>
{_top_nav("../index.html", [("YouTube Script (HTML)", yt_html_rel), ("Download Raw Markdown", raw_md_rel)])}
<article>{media_block}{body_html}</article>
</main></body></html>"""
    out_html.write_text(page)


def render_markdown_doc(
    *,
    md_path: Path,
    out_html: Path,
    title: str,
    subtitle: str,
    home_href: str,
    raw_md_rel: str,
) -> None:
    body_html = _rewrite_release_links(md_to_html(md_path.read_text()))
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} — TopoSpine ({RELEASE_TAG})</title><style>{CSS}{EXTRA_CSS}</style>{KATEX}</head>
<body>
<header><div class="wrap">
  <span class="banner">{RELEASE_TAG}</span>
  <h1>{html.escape(title)}</h1>
  <p>{html.escape(subtitle)}</p>
</div></header>
<main>
{_top_nav(home_href, [("Download Raw Markdown", raw_md_rel)])}
<article>{body_html}</article>
</main></body></html>"""
    out_html.write_text(page)


def render_pdf_viewer(
    *,
    out_html: Path,
    title: str,
    subtitle: str,
    pdf_rel: str,
    home_href: str,
    summary_bullets: list[str],
    github_pdf_url: str,
) -> None:
    bullets = "".join(f"<li>{b}</li>" for b in summary_bullets)
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} — TopoSpine ({RELEASE_TAG})</title><style>{CSS}{EXTRA_CSS}</style></head>
<body>
<header><div class="wrap">
  <span class="banner">PDF DOCUMENT · {RELEASE_TAG}</span>
  <h1>{html.escape(title)}</h1>
  <p>{html.escape(subtitle)}</p>
</div></header>
<main>
{_top_nav(home_href, [("Open / Download PDF Directly", pdf_rel), ("View on GitHub", github_pdf_url)])}
<div class="card" style="margin-bottom:1rem">
  <ul>{bullets}</ul>
  <a class="btn" href="{pdf_rel}" target="_blank" rel="noopener">Open Raw PDF in New Tab</a>
  <a class="btn sec" href="{pdf_rel}" download>Download PDF</a>
  <a class="btn gh" href="{github_pdf_url}" target="_blank" rel="noopener">Source on GitHub &nearr;</a>
</div>
<iframe class="pdf-frame" src="{pdf_rel}" title="{html.escape(title)}">
  <p>Your browser does not embed PDFs inline. <a href="{pdf_rel}">Click here to open or download the PDF.</a></p>
</iframe>
</main></body></html>"""
    out_html.write_text(page)


def render_video_viewer(
    *,
    out_html: Path,
    title: str,
    subtitle: str,
    video_rel: str,
    poster_rel: str,
    blog_rel: str,
    script_html_rel: str,
    home_href: str,
) -> None:
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} — TopoSpine ({RELEASE_TAG})</title><style>{CSS}{EXTRA_CSS}</style></head>
<body>
<header><div class="wrap">
  <span class="banner">MANIM VIDEO · {RELEASE_TAG}</span>
  <h1>{html.escape(title)}</h1>
  <p>{html.escape(subtitle)}</p>
</div></header>
<main>
{_top_nav(home_href, [("Read Companion Blog", blog_rel), ("Read YouTube Script", script_html_rel), ("Download MP4", video_rel)])}
<article>
  <video controls preload="metadata" poster="{poster_rel}" src="{video_rel}"></video>
  <p><a class="btn" href="{blog_rel}">Read Companion Blog</a>
     <a class="btn sec" href="{script_html_rel}">Read Teleprompter Script</a>
     <a class="btn amber" href="{video_rel}" download>Download MP4</a></p>
</article>
</main></body></html>"""
    out_html.write_text(page)


def render_whiteboard_gallery(out_html: Path) -> None:
    boards = [
        ("wb00_announcing_topospine.jpg", "WB 00 — Announcing TopoSpine & 1-Year Push", "Today's launch overview: Horn retraction, claim-ledger contracts, what ships today, and the Q1–Q4 rollout calendar."),
        ("wb01_horn_to_million_point.jpg", "WB 01 — From Horn Retraction to Million-Point Optimization", "Visual bridge from a single free-face cubical horn R_f to parallel million-point skeletons across CAD, Bio, and Quantum."),
        ("wb02_cover_noninvariance_q4.jpg", "WB 02 — Zero-Axiom Lean 4 Cover Non-Invariance (Future Wave 1 Preview)", "Why topology-blind prime covers in Q_4 silently alter beta_0 and beta_1 — motivating certified synthesis."),
        ("wb05_three_pillar_cad.jpg", "WB 05 — Three-Pillar CAD Expansion (Future Wave 2 Preview)", "Physical CAD (3-manifolds + STL), VLSI CAD (1M-gcell M1–M16 + ISPD .gr), and Functional CAD (Verilog -> Yosys -> ABC)."),
    ]
    cards = []
    for fname, title, desc in boards:
        cards.append(
            f'<div class="card"><h3>{html.escape(title)}</h3><p>{html.escape(desc)}</p>'
            f'<a href="{fname}" target="_blank" rel="noopener"><img class="hero" src="{fname}" alt="{html.escape(title)}"/></a>'
            f'<a class="btn" href="{fname}" target="_blank" rel="noopener">Open Full Resolution</a> '
            f'<a class="btn sec" href="{fname}" download>Download JPG</a></div>'
        )
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Studio Whiteboard Gallery — TopoSpine ({RELEASE_TAG})</title><style>{CSS}{EXTRA_CSS}</style></head>
<body>
<header><div class="wrap">
  <span class="banner">WHITEBOARD GALLERY · {RELEASE_TAG}</span>
  <h1>TopoSpine Studio Whiteboards (16:9 High-Res)</h1>
  <p>Click any board to open or download the full-resolution image for talks, blogs, or video thumbnails.</p>
</div></header>
<main>
{_top_nav("../index.html")}
<div class="grid2">{"".join(cards)}</div>
</main></body></html>"""
    out_html.write_text(page)


def render_checksums_html(sums_path: Path, out_html: Path) -> None:
    content = html.escape(sums_path.read_text())
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SHA-256 Checksums — TopoSpine ({RELEASE_TAG})</title><style>{CSS}{EXTRA_CSS}</style></head>
<body>
<header><div class="wrap">
  <span class="banner">VERIFICATION · {RELEASE_TAG}</span>
  <h1>SHA-256 Release Verification Manifest</h1>
  <p>Verify locally with: <code>shasum -a 256 -c SHA256SUMS.txt</code></p>
</div></header>
<main>
{_top_nav("index.html", [("Release Notes", "release_notes.html"), ("Download Raw SHA256SUMS.txt", "SHA256SUMS.txt")])}
<article><pre><code>{content}</code></pre></article>
</main></body></html>"""
    out_html.write_text(page)


def write_serve_script(out_path: Path) -> None:
    out_path.write_text(
        """#!/usr/bin/env python3
\"\"\"Serve the TopoSpine v0.1-horn-springboard release over local HTTP so every link, PDF, and video works cleanly.\"\"\"
import http.server
import os
import socketserver
import sys
from pathlib import Path

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
os.chdir(Path(__file__).resolve().parent)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".md": "text/plain; charset=utf-8",
        ".pdf": "application/pdf",
        ".mp4": "video/mp4",
    }

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("127.0.0.1", PORT), QuietHandler) as httpd:
    print(f"Serving TopoSpine v0.1-horn-springboard at http://127.0.0.1:{PORT}/", flush=True)
    httpd.serve_forever()
"""
    )


def write_release_notes(out_path: Path) -> None:
    rows = "\n".join(f"| `{rel}` | {desc} |" for rel, _, desc in ASSET_MAP)
    text = f"""# TopoSpine Springboard Release — `{RELEASE_TAG}` (Open Source on GitHub)

**Open-Source Repository:** [{GITHUB_URL}]({GITHUB_URL}) (MIT License)  
**Release Date:** December 2026  
**Community Status:** Active working project — currently a **community of one**, actively inviting **co-authors, contributors, and real-world datasets** to become a **community of more than one**.  
**Contact:** Alan J. Coppola (`ajjcoppola@gmail.com`) · [GitHub Issues]({GITHUB_ISSUES})

---

## Viewing Locally (So Every Link, PDF & Video Works)

Because embedded IDE previews and `file://` sandboxes often restrict local navigation, serve this folder over local HTTP with one command:

```bash
python releases/{RELEASE_TAG}/serve.py
# Then open: http://127.0.0.1:8765/
```

---

## Part I — What We Are Releasing Today (`{RELEASE_TAG}`)

1. **Announcement Blog + Whiteboards** (`announcement/ep00_announcing_topospine.html`, `whiteboards/gallery.html`) — What TopoSpine is, our open-source invitation, what ships today, and the 12-month springboard plan.
2. **Initial Breakthrough Paper — Horn Theory** (`paper/paper_a.html`, `paper/paper_a_intuition.html`, `paper/paper_e.html`) — **Paper A** (*Horn Retraction, Roth Extremals, and Espresso-Horn for Certified Cyclic-Core Covering*, Theorems **H1–H4** & **E1**) + Wave-1 TDA companion **Paper E**.
3. **Initial Seminars** (`seminar/seminar1.html`, `seminar/paper_a_talk.html`, `seminar/speaker_guide.html`) — Track-1 Seminar 1 + Paper A Graduate Seminar (16:9 Beamer PDFs) + speaker cue sheet.
4. **Initial Technical Blog Article (Episode 01)** (`blog/ep01_original_horn_idea.html`, `blog/ep01_video.html`) — Accessible deep dive into active Horn retraction $R_f$, Paper A’s H1–H4 & E1, Manim animation, and runnable 10-second demo.

---

## Part II — What Future Releases Look Like (Next 12 Months)

| Future Wave | Target Window | Focus | How Collaborators Can Plug In |
|---|---|---|---|
| **Wave 1** | Q1–Q2 | Zero-Axiom Lean 4 Cover Non-Invariance (Ep 02) + Thread-Safe C11 Espresso-Horn & Patched Berkeley ABC `horn_sop` (Ep 03, Paper F, Seminar 2) | Formal methods co-authors, EDA / ABC benchmarking, hard PLA & AIG suites |
| **Wave 2** | Q2–Q3 | Million-Point $\\varepsilon$-Persistence + Mayer–Vietoris `horn_geo` (Ep 04–05, Paper H, Seminar 3) + Three-Pillar CAD (Physical / VLSI / Functional) + CompBio + Quantum | Real CAD `.stl` meshes, ISPD `.gr` / Verilog RTL blocks, cryo-EM / vascular volumes, QEC lattices |
| **Wave 3** | Q3–Q4 | Co-selected factoring, native `&horn_cut` on `Gia_Man_t` (Conjecture E1, Ep 06), $10^8$-voxel streaming, DRAT + Lean 4 export, and **Track-2 Weighted Hodge Laplacians** (Paper G) | Million-gate EPFL/IWLS netlists, spectral graph / Hodge co-authors, C11/SIMD engineering |

---

## Reproduce the Core Horn Breakthrough Locally

```bash
git clone {GITHUB_URL}.git
cd topospine
cd python && pip install -e ".[dev]" && cd ..

# 1. Run the live non-vacuous Horn covering demo (Coppola-Weiss 2007 cyclic core)
PYTHONPATH=.:python python -c "
from applications.medical.pipeline import reduce_2007_horn
print(reduce_2007_horn())
"

# 2. Run Horn theory & Espresso-Horn unit tests
pytest tests/test_horn_chains.py tests/test_espresso_variants.py -q

# 3. Verify SHA-256 checksums for this release
shasum -a 256 -c releases/{RELEASE_TAG}/SHA256SUMS.txt
```

---

## Artifact Manifest

| Path | Description |
|---|---|
{rows}
"""
    out_path.write_text(text)


def write_landing_html(out_path: Path) -> None:
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TopoSpine (Open Source on GitHub) — {RELEASE_TAG} Launch &amp; Roadmap</title>
<style>{CSS}{EXTRA_CSS}</style></head>
<body>
<header><div class="wrap">
  <span class="banner">RELEASE {RELEASE_TAG} · WAVE 0 LAUNCH</span>
  <span class="banner oss">OPEN SOURCE ON GITHUB · MIT LICENSE</span>
  <h1>TopoSpine (Open Source on GitHub) — Certified Topology Launch Release</h1>
  <p>A working open-source project for certified Horn retraction in CAD, EDA, CompBio &amp; Quantum — starting today with our Horn-theory breakthrough release and springboarding into the next 12 months.</p>
  <div class="hero-actions">
    <a class="btn gh" href="{GITHUB_URL}" target="_blank" rel="noopener">Open GitHub Repository (ajjcoppola/topospine) &nearr;</a>
    <a class="btn" href="announcement/ep00_announcing_topospine.html">Read the Full Announcement Blog</a>
    <a class="btn sec" href="rollup_summary.html">Roll-Up Summary Index (9 Items)</a>
    <a class="btn amber" href="#future-releases">Jump to Future Releases (Next Year) &darr;</a>
  </div>
</div></header>

<main>
  <section class="callout-oss">
    <h2>An Active Open-Source Project — Community of One, Looking for More Than One</h2>
    <p><strong>TopoSpine is live, working open-source software on GitHub:</strong> <a href="{GITHUB_URL}" target="_blank" rel="noopener"><code>{GITHUB_URL}</code></a>. Right now it is built by a <strong>community of one</strong> — and we are launching publicly to invite <strong>co-authors</strong>, <strong>code &amp; formal-proof contributors</strong>, and <strong>real-world dataset partners</strong> (CAD <code>.stl</code> parts, VLSI <code>.gr</code> / Verilog RTL, cryo-EM &amp; vascular volumes, quantum surface-code syndromes).</p>
    <p>Every claim is audited in our Claim Ledger under a strict <code>EXACT</code> vs. <code>APPROX-EPS</code> honesty contract. Start with what we are releasing today below, then see what comes next over the coming year.</p>
    <div class="oss-strip">
      <a class="btn gh" href="{GITHUB_URL}" target="_blank" rel="noopener">Browse Code on GitHub &nearr;</a>
      <a class="btn" href="{GITHUB_ISSUES}" target="_blank" rel="noopener">Propose a Dataset / Collaboration (GitHub Issues) &nearr;</a>
      <a class="btn sec" href="mailto:ajjcoppola@gmail.com?subject=TopoSpine%20Collaboration%20%2F%20Co-Authorship%20%2F%20Dataset">Email Alan (ajjcoppola@gmail.com)</a>
    </div>
  </section>

  <!-- ==================== PART I: RELEASING TODAY ==================== -->
  <div class="part-head" id="releasing-today">
    <span class="section-pill pill-today">Part I · Releasing Today ({RELEASE_TAG})</span>
    <h2>What We Are Releasing Right Now</h2>
    <p>Our focused Wave-0 launch bundle: the announcement, the foundational Horn-theory breakthrough paper, the initial seminar decks, and the initial technical blog article. Every link below opens a rendered page inside this release.</p>
  </div>

  <div class="grid2">
    <div class="card">
      <span class="tag">1. ANNOUNCEMENT · EP 00</span>
      <h3>Announcing TopoSpine (Open Source on GitHub)</h3>
      <p>What TopoSpine is, why certified topology matters, what ships today, our call for co-authors/datasets, and the 12-month springboard plan.</p>
      <a href="announcement/ep00_announcing_topospine.html"><img class="wb-thumb" src="whiteboards/wb00_announcing_topospine.jpg" alt="WB 00 Announcing TopoSpine"/></a>
      <a class="btn" href="announcement/ep00_announcing_topospine.html">Read Announcement Blog</a>
      <a class="btn sec" href="announcement/ep00_announcing_topospine-summary.html">Summary</a>
      <a class="btn amber" href="announcement/ep00_video.html">Watch Manim Clip</a>
      <a class="btn sec" href="announcement/ep00_youtube_script.html">Video Script</a>
    </div>

    <div class="card">
      <span class="tag">2. INITIAL TECHNICAL BLOG · EP 01</span>
      <h3>The Original Horn Idea: How Squeezing a Cube Preserves Every Hole</h3>
      <p>Technical walkthrough of active Horn retraction <code>R_f = &#123;f, f_top&#125;</code>, Paper A’s Theorems H1–H4 &amp; E1, and a runnable 10-second demo.</p>
      <a href="blog/ep01_original_horn_idea.html"><img class="wb-thumb" src="whiteboards/wb01_horn_to_million_point.jpg" alt="WB 01 Horn to Million-Point"/></a>
      <a class="btn" href="blog/ep01_original_horn_idea.html">Read Episode 01 Blog</a>
      <a class="btn sec" href="blog/ep01_original_horn_idea-summary.html">Summary</a>
      <a class="btn amber" href="blog/ep01_video.html">Watch Manim Animation</a>
      <a class="btn sec" href="blog/ep01_youtube_script.html">Video Script</a>
    </div>
  </div>

  <div class="card-grid">
    <div class="card">
      <span class="tag">3. BREAKTHROUGH PAPER · PAPER A</span>
      <h3>Horn Retraction, Roth Extremals, and Espresso-Horn</h3>
      <p>Primary Wave-1 breakthrough paper: Layer-0 cyclic cores as cubical complexes, Theorems H1–H4, Espresso <code>sccc</code>-stall escape (E1), LP/MIS windows, and zero-<code>sorry</code> Lean 4 modules.</p>
      <a class="btn" href="paper/paper_a.html">Read Paper A (PDF Viewer)</a>
      <a class="btn sec" href="paper/PaperA_Horn_Retraction_Espresso_Horn-summary.html">Paper A Summary</a>
      <a class="btn sec" href="paper/paper_a_intuition.html">2D Intuition Ancillary</a>
      <a class="btn amber" href="paper/PaperA_intuition_examples-summary.html">Intuition Summary</a>
    </div>

    <div class="card">
      <span class="tag">WAVE-1 COMPANION · PAPER E</span>
      <h3>Horn Retraction &amp; Controlled Chains for Certified TDA Spines</h3>
      <p>Program-level TDA companion wiring H1–H4 into TopoSpine’s non-vacuous <code>PassManager.covering_horn()</code>, SpineTower windows, and Espresso/ABC SOP refinement.</p>
      <a class="btn" href="paper/paper_e.html">Read Paper E (PDF Viewer)</a>
      <a class="btn sec" href="paper/PaperE_TDA_Horn_Programs_Companion-summary.html">Paper E Summary</a>
    </div>

    <div class="card">
      <span class="tag">4. INITIAL SEMINARS · 16:9 BEAMER</span>
      <h3>Seminar 1 &amp; Paper A Graduate Seminar</h3>
      <p>Two ready-to-present slide decks introducing the announcement, Horn retraction geometry, Paper A theorems (H1–H4, E1), and Lean 4 Cover Non-Invariance.</p>
      <a class="btn" href="seminar/seminar1.html">Open Seminar 1 Slides</a>
      <a class="btn sec" href="seminar/Seminar1_Horn_Retraction_and_Lean4-summary.html">Seminar 1 Summary</a>
      <a class="btn sec" href="seminar/paper_a_talk.html">Paper A Grad Talk</a>
      <a class="btn sec" href="seminar/PaperA_Graduate_Seminar_Horn_Theory-summary.html">Grad Talk Summary</a>
      <a class="btn amber" href="seminar/speaker_guide.html">Speaker Guide</a>
    </div>
  </div>

  <div class="card">
    <span class="tag">ROLL-UP INDEX · VISUALS · VERIFICATION</span>
    <h3>Roll-Up Summary Index, Whiteboards, Release Notes &amp; SHA-256 Checksums</h3>
    <p>Scan all 9 released collateral summaries in one place, browse high-resolution 16:9 whiteboards, read the full reproduction guide, or audit the deterministic SHA-256 manifest.</p>
    <a class="btn" href="rollup_summary.html">Open Roll-Up Summary Index (All 9 Summaries)</a>
    <a class="btn sec" href="whiteboards/gallery.html">Whiteboard Gallery</a>
    <a class="btn sec" href="whiteboards/whiteboards-pack-summary.html">Whiteboards Summary</a>
    <a class="btn sec" href="blog/video-collateral-summary.html">Video Summary</a>
    <a class="btn sec" href="release_notes.html">Release Notes</a>
    <a class="btn amber" href="checksums.html">SHA-256 Checksums</a>
  </div>

  <!-- ==================== PART II: FUTURE RELEASES ==================== -->
  <div class="part-head" id="future-releases">
    <span class="section-pill pill-future">Part II · Future Releases (Next 12 Months)</span>
    <h2>What Future Releases Look Like — Springboarding From Here</h2>
    <p>Today’s release establishes the Horn-theory foundation. Over the next year, TopoSpine rolls out in three planned waves (early working prototypes are already open on <a href="{GITHUB_URL}" target="_blank" rel="noopener">GitHub</a> for collaborators who want to help shape them).</p>
  </div>

  <div class="card-grid">
    <div class="card wave-card">
      <span class="tag deferred">FUTURE WAVE 1 · Q1–Q2</span>
      <h3>Formal Cover Non-Invariance &amp; Native C11 Espresso / ABC</h3>
      <p><strong>Coming releases:</strong> Episode 02 (zero-axiom Lean 4 Q_4 counterexamples), Episode 03 + Seminar 2 + Paper F (thread-safe C11 <code>ESP_TLS</code> Espresso-Horn across 369 PLAs &amp; patched Berkeley ABC <code>horn_sop</code> with 100% SAT <code>cec</code> and co-selected factoring).</p>
      <p><strong>Seeking:</strong> Lean 4 / formal-methods co-authors &amp; EDA logic-synthesis benchmarks.</p>
      <a class="btn sec" href="{GITHUB_URL}" target="_blank" rel="noopener">Follow Progress on GitHub &nearr;</a>
    </div>

    <div class="card wave-card">
      <span class="tag deferred">FUTURE WAVE 2 · Q2–Q3</span>
      <h3>Million-Point Geometry, Three-Pillar CAD, CompBio &amp; Quantum</h3>
      <p><strong>Coming releases:</strong> Episodes 04–05 + Seminar 3 + Paper H (<code>horn_geo</code> Mayer–Vietoris tiling at 1M–2.1M voxels in milliseconds), Three-Pillar CAD (Physical <code>.stl</code>, VLSI 1M-gcell / ISPD <code>.gr</code>, Functional Verilog&rarr;Yosys&rarr;ABC), cryo-EM / vascular trees, and QEC spacetime lattices.</p>
      <p><strong>Seeking:</strong> Real-world CAD meshes, ISPD/RTL designs, cryo-EM/vascular scans, and QEC datasets.</p>
      <a class="btn sec" href="{GITHUB_ISSUES}" target="_blank" rel="noopener">Share a Dataset or Pilot Idea &nearr;</a>
    </div>

    <div class="card wave-card">
      <span class="tag deferred">FUTURE WAVE 3 · Q3–Q4</span>
      <h3>Million-Gate ABC (Conjecture E1) &amp; Track-2 Weighted Hodge</h3>
      <p><strong>Coming releases:</strong> Episode 06 — native AIG <em>k</em>-cut Horn rewriting (<code>&amp;horn_cut</code> on <code>Gia_Man_t</code>), out-of-core 100M-voxel streaming, DRAT + Lean 4 proof export, and activating deferred <strong>Track 2: Metric-Weighted Sparse Hodge Laplacians</strong> (Paper G) for spectral seam/cut selection.</p>
      <p><strong>Seeking:</strong> Spectral TDA / Hodge co-authors, ABC internals hackers, and C11/SIMD contributors.</p>
      <a class="btn sec" href="announcement/ep00_announcing_topospine.html">Read Full 1-Year Roadmap</a>
    </div>
  </div>
</main></body></html>"""
    out_path.write_text(page)


def write_rollup_summary(release_dir: Path) -> None:
    """Build both the Markdown roll-up index (`v0.1-horn-springboard-rollup-summary.md`)
    and rendered HTML roll-up page (`rollup_summary.html`) from all collateral `-summary.md` files."""
    table_rows: list[str] = []
    sections_md: list[str] = []
    cards_html: list[str] = []

    for idx, (dst_rel_md, _, label, viewer_rel, subtitle) in enumerate(SUMMARY_MAP, start=1):
        dst_md_path = release_dir / dst_rel_md
        dst_html_rel = dst_rel_md[:-3] + ".html"
        md_text = dst_md_path.read_text().strip()
        # Extract the 30-Second Summary paragraph if present
        m = re.search(r"## 30-Second Summary\s+(.+?)(?:\n## |\Z)", md_text, flags=re.S)
        short_blurb = re.sub(r"\s+", " ", m.group(1).strip()) if m else subtitle

        table_rows.append(f"| {idx} | **{label}** | `{dst_rel_md}` | `{viewer_rel}` |")
        sections_md.append(f"---\n\n{md_text}\n")
        cards_html.append(
            f'<div class="card">'
            f'<span class="tag">ITEM {idx} OF {len(SUMMARY_MAP)} · SUMMARY</span>'
            f'<h3>{html.escape(label)}</h3>'
            f'<p>{html.escape(short_blurb)}</p>'
            f'<a class="btn" href="{dst_html_rel}">Read Summary</a> '
            f'<a class="btn sec" href="{viewer_rel}">Open Full Artifact</a> '
            f'<a class="btn amber" href="{dst_rel_md}" download>Raw -summary.md</a>'
            f'</div>'
        )

    rollup_md = (
        f"# TopoSpine `{RELEASE_TAG}` — Roll-Up Collateral Summary Index\n\n"
        f"**Open-Source Repository:** [{GITHUB_URL}]({GITHUB_URL}) (MIT License)  \n"
        f"**Contact:** Alan J. Coppola (`ajjcoppola@gmail.com`)  \n"
        f"**Scope:** Executive roll-up of all {len(SUMMARY_MAP)} released collateral `-summary.md` documents for `{RELEASE_TAG}`.\n\n"
        f"## Quick Index\n\n"
        f"| # | Released Collateral | Summary File (`-summary.md`) | Viewer Page |\n"
        f"|---:|---|---|---|\n"
        + "\n".join(table_rows)
        + "\n\n"
        + "\n".join(sections_md)
    )
    rollup_md_path = release_dir / f"{RELEASE_TAG}-rollup-summary.md"
    rollup_md_path.write_text(rollup_md)

    rollup_html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Roll-Up Collateral Summary Index — TopoSpine ({RELEASE_TAG})</title>
<style>{CSS}{EXTRA_CSS}</style>{KATEX}</head>
<body>
<header><div class="wrap">
  <span class="banner">ROLL-UP SUMMARY INDEX · {RELEASE_TAG}</span>
  <h1>TopoSpine {RELEASE_TAG} — Released Collateral Summary Index</h1>
  <p>Executive roll-up of all {len(SUMMARY_MAP)} collateral <code>-summary.md</code> briefs — read any summary in 30 seconds or jump straight to the full blog, paper PDF, seminar deck, whiteboard, or video.</p>
</div></header>
<main>
{_top_nav("index.html", [("Download Full Roll-Up Markdown (-summary.md)", f"{RELEASE_TAG}-rollup-summary.md"), ("Release Notes", "release_notes.html")])}
<div class="card-grid">{"".join(cards_html)}</div>
</main></body></html>"""
    (release_dir / "rollup_summary.html").write_text(rollup_html)


def write_checksums(release_dir: Path) -> int:
    files = sorted(
        p for p in release_dir.rglob("*")
        if p.is_file() and p.name not in ("SHA256SUMS.txt", "checksums.html")
    )
    lines: list[str] = []
    for path in files:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        rel = path.relative_to(release_dir).as_posix()
        lines.append(f"{digest}  {rel}")
    (release_dir / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n")
    return len(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=f"Build TopoSpine {RELEASE_TAG} bundle.")
    parser.add_argument("--archive", action="store_true", help="Also emit a .tar.gz archive beside the release directory.")
    args = parser.parse_args()

    if RELEASE_DIR.exists():
        shutil.rmtree(RELEASE_DIR)
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)

    for rel_dst, src, _ in ASSET_MAP:
        if not src.exists():
            raise FileNotFoundError(f"Missing required springboard asset: {src}")
        dst = RELEASE_DIR / rel_dst
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    # 1. Standalone rendered HTML blogs
    render_standalone_blog(
        md_path=RELEASE_DIR / "announcement" / "ep00_announcing_topospine.md",
        out_html=RELEASE_DIR / "announcement" / "ep00_announcing_topospine.html",
        title="Ep 00: Announcing TopoSpine (Open Source on GitHub)",
        subtitle="Part I: Today's Horn-Theory Launch · Part II: 12-Month Springboard Roadmap · Open Call for Co-Authors & Datasets",
        hero_rel="../whiteboards/wb00_announcing_topospine.jpg",
        video_rel="ep00_announcing_topospine.mp4",
        raw_md_rel="ep00_announcing_topospine.md",
        yt_html_rel="ep00_youtube_script.html",
    )
    render_standalone_blog(
        md_path=RELEASE_DIR / "blog" / "ep01_original_horn_idea.md",
        out_html=RELEASE_DIR / "blog" / "ep01_original_horn_idea.html",
        title="Ep 01: The Original Horn Idea",
        subtitle="Initial Breakthrough Technical Blog — How Squeezing a Cube Preserves Every Hole (Paper A: H1–H4 & E1)",
        hero_rel="../whiteboards/wb01_horn_to_million_point.jpg",
        video_rel="ep01_horn_retraction.mp4",
        raw_md_rel="ep01_original_horn_idea.md",
        yt_html_rel="ep01_youtube_script.html",
    )

    # 2. Rendered HTML scripts & speaker guide
    render_markdown_doc(
        md_path=RELEASE_DIR / "announcement" / "ep00_youtube_script.md",
        out_html=RELEASE_DIR / "announcement" / "ep00_youtube_script.html",
        title="Episode 00 Video Script — Announcing TopoSpine",
        subtitle="Word-for-word teleprompter script & chapter cues for the open-source launch video",
        home_href="../index.html",
        raw_md_rel="ep00_youtube_script.md",
    )
    render_markdown_doc(
        md_path=RELEASE_DIR / "blog" / "ep01_youtube_script.md",
        out_html=RELEASE_DIR / "blog" / "ep01_youtube_script.html",
        title="Episode 01 Video Script — The Original Horn Idea",
        subtitle="Word-for-word teleprompter script & visual cues for the initial Horn theory episode",
        home_href="../index.html",
        raw_md_rel="ep01_youtube_script.md",
    )
    render_markdown_doc(
        md_path=RELEASE_DIR / "seminar" / "seminar_speaker_guide.md",
        out_html=RELEASE_DIR / "seminar" / "speaker_guide.html",
        title="TopoSpine Seminar Speaker Guide & Q&A Prep",
        subtitle="Minute-by-minute timings, live demo cues, and honest answers to tough audience questions",
        home_href="../index.html",
        raw_md_rel="seminar_speaker_guide.md",
    )

    # 3. Video viewer pages
    render_video_viewer(
        out_html=RELEASE_DIR / "announcement" / "ep00_video.html",
        title="Announcement Manim Preview — TopoSpine Launch",
        subtitle="Short visual overview of TopoSpine, Three-Pillar CAD, and the 1-Year Push",
        video_rel="ep00_announcing_topospine.mp4",
        poster_rel="../whiteboards/wb00_announcing_topospine.jpg",
        blog_rel="ep00_announcing_topospine.html",
        script_html_rel="ep00_youtube_script.html",
        home_href="../index.html",
    )
    render_video_viewer(
        out_html=RELEASE_DIR / "blog" / "ep01_video.html",
        title="Episode 01 Manim Animation — Cubical Horn Retraction",
        subtitle="Visualizing free-face retraction onto the active horn shell without losing coverage or homology",
        video_rel="ep01_horn_retraction.mp4",
        poster_rel="../whiteboards/wb01_horn_to_million_point.jpg",
        blog_rel="ep01_original_horn_idea.html",
        script_html_rel="ep01_youtube_script.html",
        home_href="../index.html",
    )

    # 4. Embedded PDF viewer pages for Papers & Seminars
    render_pdf_viewer(
        out_html=RELEASE_DIR / "paper" / "paper_a.html",
        title="Paper A: Horn Retraction, Roth Extremals, and Espresso-Horn",
        subtitle="Primary Wave-1 Breakthrough Paper — Layer-0 Cyclic-Core Covering, H1–H4, E1 & Lean 4",
        pdf_rel="PaperA_Horn_Retraction_Espresso_Horn.pdf",
        home_href="../index.html",
        summary_bullets=[
            "<strong>Core insight:</strong> Free faces are higher-dimensional Roth extremals surviving in &gt;95% of nontrivial <em>n</em>=5 cyclic cores.",
            "<strong>Theorems H1–H4 &amp; E1:</strong> Active Horn retraction preserves 100% coverage and exact <em>H*</em>, escapes Espresso <code>sccc</code> stalls, and tightens LP/MIS bounds.",
            "<strong>Formal kernel:</strong> Lean 4 modules <code>HornChains</code> and <code>RothEspressoHorn</code> build with zero <code>sorry</code>.",
        ],
        github_pdf_url=f"{GITHUB_URL}/tree/cursor/paper-a-mvp/papers/A-cyclic-core",
    )
    render_pdf_viewer(
        out_html=RELEASE_DIR / "paper" / "paper_a_intuition.html",
        title="Paper A Ancillary: 2D Grid Intuition Examples",
        subtitle="Visual companion illustrating far-side conditions, star/link bounds, and free-face mechanics on 2D grids",
        pdf_rel="PaperA_intuition_examples.pdf",
        home_href="../index.html",
        summary_bullets=[
            "Clean 2D grid surrogates separated from Paper A’s Layer-0 hypercube definitions.",
            "Helpful visual warmup before reading Theorems H1–H4 in general cubical complexes.",
        ],
        github_pdf_url=f"{GITHUB_URL}/tree/cursor/paper-a-mvp/papers/A-cyclic-core",
    )
    render_pdf_viewer(
        out_html=RELEASE_DIR / "paper" / "paper_e.html",
        title="Paper E: Horn Retraction & Controlled Chains for Certified TDA Spines",
        subtitle="Wave-1 Program-Level Companion — Non-Vacuous Horn Covering, SpineTower Windows & Espresso/ABC",
        pdf_rel="PaperE_TDA_Horn_Programs_Companion.pdf",
        home_href="../index.html",
        summary_bullets=[
            "Closes single-face covering vacuity (C21) via non-vacuous <code>HornRetractionCollapsePass</code> (C56).",
            "Attaches certified <code>(L, U)</code> cost windows to TDA SpineTowers (C57) and wraps classic Espresso / ABC SOP refinement (C58).",
        ],
        github_pdf_url=f"{GITHUB_URL}/tree/cursor/paper-a-mvp/papers/E-tda-horn-programs",
    )
    render_pdf_viewer(
        out_html=RELEASE_DIR / "seminar" / "seminar1.html",
        title="Seminar 1: From Horn Retraction to Zero-Axiom Lean 4",
        subtitle="Track-1 Launch Seminar Deck (16:9 Beamer PDF) — Announcement, Paper A H1–H4 & E1, Lean 4 Cover Non-Invariance",
        pdf_rel="Seminar1_Horn_Retraction_and_Lean4.pdf",
        home_href="../index.html",
        summary_bullets=[
            "45-minute modular lecture for applied topology, formal methods, and EDA audiences.",
            "Includes Episode 00 launch overview, Horn geometry, Paper A breakthrough summary, and live demo commands.",
        ],
        github_pdf_url=f"{GITHUB_URL}",
    )
    render_pdf_viewer(
        out_html=RELEASE_DIR / "seminar" / "paper_a_talk.html",
        title="Paper A Graduate Seminar: Horn Retraction, Roth Extremals & Espresso-Horn",
        subtitle="Dedicated 1-Hour Math / EDA Seminar Deck Directly Accompanying Paper A",
        pdf_rel="PaperA_Graduate_Seminar_Horn_Theory.pdf",
        home_href="../index.html",
        summary_bullets=[
            "Focuses directly on Layer-0 cube arrays, Roth extremal hierarchy, H1–H4, and Espresso-Horn.",
        ],
        github_pdf_url=f"{GITHUB_URL}/tree/cursor/paper-a-mvp/papers/A-cyclic-core/talk",
    )

    # 5. Collateral -summary.md files (copy + rendered HTML + combined roll-up index)
    for dst_rel_md, src_md, label, viewer_rel, subtitle in SUMMARY_MAP:
        if not src_md.exists():
            raise FileNotFoundError(f"Missing summary document: {src_md}")
        dst_md = RELEASE_DIR / dst_rel_md
        dst_md.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_md, dst_md)
        dst_html = dst_md.with_suffix(".html")
        depth = len(Path(dst_rel_md).parents) - 1
        prefix = "../" * depth
        viewer_href = prefix + viewer_rel
        rollup_href = prefix + "rollup_summary.html"
        home_href = prefix + "index.html"
        body_html = _rewrite_release_links(md_to_html(dst_md.read_text()))
        page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Summary: {html.escape(label)} — TopoSpine ({RELEASE_TAG})</title><style>{CSS}{EXTRA_CSS}</style>{KATEX}</head>
<body>
<header><div class="wrap">
  <span class="banner">COLLATERAL SUMMARY · {RELEASE_TAG}</span>
  <h1>{html.escape(label)}</h1>
  <p>{html.escape(subtitle)}</p>
</div></header>
<main>
{_top_nav(home_href, [("All Summaries (Roll-Up Index)", rollup_href), ("Open Full Artifact", viewer_href), ("Download Raw -summary.md", dst_md.name)])}
<article>{body_html}
<p style="margin-top:1.2rem"><a class="btn" href="{viewer_href}">Open Full Artifact</a> <a class="btn sec" href="{rollup_href}">Back to Roll-Up Summary Index</a></p>
</article>
</main></body></html>"""
        dst_html.write_text(page)
    write_rollup_summary(RELEASE_DIR)

    # 6. Whiteboard gallery, Release Notes, Landing page, local HTTP server, Checksums
    render_whiteboard_gallery(RELEASE_DIR / "whiteboards" / "gallery.html")
    write_release_notes(RELEASE_DIR / "RELEASE_NOTES.md")
    render_markdown_doc(
        md_path=RELEASE_DIR / "RELEASE_NOTES.md",
        out_html=RELEASE_DIR / "release_notes.html",
        title=f"Release Notes & Reproduction Guide — {RELEASE_TAG}",
        subtitle="Part I (Today's Release), Part II (12-Month Future Waves), Artifact Manifest & Verification Commands",
        home_href="index.html",
        raw_md_rel="RELEASE_NOTES.md",
    )
    write_serve_script(RELEASE_DIR / "serve.py")
    write_landing_html(RELEASE_DIR / "index.html")
    n_files = write_checksums(RELEASE_DIR)
    render_checksums_html(RELEASE_DIR / "SHA256SUMS.txt", RELEASE_DIR / "checksums.html")
    print(f"Built {RELEASE_DIR} ({n_files} hashed artifacts + checksums.html)")

    if args.archive:
        archive_path = RELEASE_DIR.parent / f"topospine-{RELEASE_TAG}.tar.gz"
        with tarfile.open(archive_path, "w:gz") as tf:
            tf.add(RELEASE_DIR, arcname=RELEASE_TAG)
        print(f"Created archive: {archive_path} ({archive_path.stat().st_size / (1024 * 1024):.2f} MiB)")


if __name__ == "__main__":
    main()
