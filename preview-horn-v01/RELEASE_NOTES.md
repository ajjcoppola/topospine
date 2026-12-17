# TopoSpine Springboard Release — `v0.1-horn-springboard` (Open Source on GitHub)

**Open-Source Repository:** [https://github.com/ajjcoppola/topospine](https://github.com/ajjcoppola/topospine) (MIT License)  
**Release Date:** December 2026  
**Community Status:** Active working project — currently a **community of one**, actively inviting **co-authors, contributors, and real-world datasets** to become a **community of more than one**.  
**Contact:** Alan J. Coppola (`ajjcoppola@gmail.com`) · [GitHub Issues](https://github.com/ajjcoppola/topospine/issues)

---

## Viewing Locally (So Every Link, PDF & Video Works)

Because embedded IDE previews and `file://` sandboxes often restrict local navigation, serve this folder over local HTTP with one command:

```bash
python releases/v0.1-horn-springboard/serve.py
# Then open: http://127.0.0.1:8765/
```

---

## Part I — What We Are Releasing Today (`v0.1-horn-springboard`)

1. **Announcement Blog + Whiteboards** (`announcement/ep00_announcing_topospine.html`, `whiteboards/gallery.html`) — What TopoSpine is, our open-source invitation, what ships today, and the 12-month springboard plan.
2. **Initial Breakthrough Paper — Horn Theory** (`paper/paper_a.html`, `paper/paper_a_intuition.html`, `paper/paper_e.html`) — **Paper A** (*Horn Retraction, Roth Extremals, and Espresso-Horn for Certified Cyclic-Core Covering*, Theorems **H1–H4** & **E1**) + Wave-1 TDA companion **Paper E**.
3. **Initial Seminars** (`seminar/seminar1.html`, `seminar/paper_a_talk.html`, `seminar/speaker_guide.html`) — Track-1 Seminar 1 + Paper A Graduate Seminar (16:9 Beamer PDFs) + speaker cue sheet.
4. **Initial Technical Blog Article (Episode 01)** (`blog/ep01_original_horn_idea.html`, `blog/ep01_video.html`) — Accessible deep dive into active Horn retraction $R_f$, Paper A’s H1–H4 & E1, Manim animation, and runnable 10-second demo.

---

## Part II — What Future Releases Look Like (Next 12 Months)

| Future Wave | Target Window | Focus | How Collaborators Can Plug In |
|---|---|---|---|
| **Wave 1** | Q1–Q2 | Zero-Axiom Lean 4 Cover Non-Invariance (Ep 02) + Thread-Safe C11 Espresso-Horn & Patched Berkeley ABC `horn_sop` (Ep 03, Paper F, Seminar 2) | Formal methods co-authors, EDA / ABC benchmarking, hard PLA & AIG suites |
| **Wave 2** | Q2–Q3 | Million-Point $\varepsilon$-Persistence + Mayer–Vietoris `horn_geo` (Ep 04–05, Paper H, Seminar 3) + Three-Pillar CAD (Physical / VLSI / Functional) + CompBio + Quantum | Real CAD `.stl` meshes, ISPD `.gr` / Verilog RTL blocks, cryo-EM / vascular volumes, QEC lattices |
| **Wave 3** | Q3–Q4 | Co-selected factoring, native `&horn_cut` on `Gia_Man_t` (Conjecture E1, Ep 06), $10^8$-voxel streaming, DRAT + Lean 4 export, and **Track-2 Weighted Hodge Laplacians** (Paper G) | Million-gate EPFL/IWLS netlists, spectral graph / Hodge co-authors, C11/SIMD engineering |

---

## Reproduce the Core Horn Breakthrough Locally

```bash
git clone https://github.com/ajjcoppola/topospine.git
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
shasum -a 256 -c releases/v0.1-horn-springboard/SHA256SUMS.txt
```

---

## Artifact Manifest

| Path | Description |
|---|---|
| `announcement/ep00_announcing_topospine.md` | Announcement blog (Markdown) |
| `announcement/ep00_youtube_script.md` | Announcement video script (Markdown) |
| `announcement/ep00_announcing_topospine.mp4` | Announcement Manim preview (MP4) |
| `blog/ep01_original_horn_idea.md` | Initial Horn theory blog — Ep 01 (Markdown) |
| `blog/ep01_youtube_script.md` | Episode 01 video script (Markdown) |
| `blog/ep01_horn_retraction.mp4` | Episode 01 Manim animation (MP4) |
| `paper/PaperA_Horn_Retraction_Espresso_Horn.pdf` | Paper A — Horn Retraction, Roth Extremals, and Espresso-Horn (Primary) |
| `paper/PaperA_intuition_examples.pdf` | Paper A ancillary — 2D grid intuition examples |
| `paper/PaperE_TDA_Horn_Programs_Companion.pdf` | Paper E — Wave-1 TDA Horn programs companion |
| `seminar/Seminar1_Horn_Retraction_and_Lean4.pdf` | Track-1 Seminar 1 — Horn Retraction & Zero-Axiom Lean 4 (16:9 Beamer PDF) |
| `seminar/PaperA_Graduate_Seminar_Horn_Theory.pdf` | Paper A Graduate Seminar — Horn Retraction, Roth Extremals & Espresso-Horn |
| `seminar/seminar_speaker_guide.md` | Speaker guide, timings & tough Q&A prep (Markdown) |
| `whiteboards/wb00_announcing_topospine.jpg` | WB 00 — Announcing TopoSpine & 1-Year Plan |
| `whiteboards/wb01_horn_to_million_point.jpg` | WB 01 — From Horn Retraction to Million-Point Optimization |
| `whiteboards/wb02_cover_noninvariance_q4.jpg` | WB 02 — Zero-Axiom Lean 4 Cover Non-Invariance |
| `whiteboards/wb05_three_pillar_cad.jpg` | WB 05 — Three-Pillar CAD Future Wave Preview (C67) |
