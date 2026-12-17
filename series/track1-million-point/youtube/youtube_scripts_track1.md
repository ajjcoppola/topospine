# TopoSpine YouTube Video Script & Visual Cue Book — Track 1 (Episode 00 + 6-Episode Series)

**Channel Arc:** *Announcing TopoSpine → From One Geometric Idea to Breaking the Million-Point Barrier*  
**Target Length:** 10–14 minutes per episode (tight pacing, studio whiteboard + Manim + live terminal B-roll)  
**Visual Assets:**
- Whiteboards: `series/track1-million-point/whiteboards/wb00..wb05`
- Manim Clips: `series/track1-million-point/manim/`
- Live CLI Demos: `series/examples/run_industrial_million_point.py`, `run_cad_three_pillars.py`

---

## Episode 0 (11 min): "Announcing TopoSpine — Certified Topology for Industry"
* **Thumbnail:** `wb00_announcing_topospine.jpg` (text: **"CERTIFIED TOPOLOGY · 1-YEAR PLAN"**).
* **0:00–1:00 (Hook):** Pose the hole-preservation question across CAD / CompBio / Quantum.
* **1:00–3:30 (What it is):** Horn retraction + `EXACT` / `APPROX-EPS` claim-ledger contract (`wb00` left).
* **3:30–7:00 (What ships):** Espresso / ABC / `horn_geo` + three-pillar CAD (`wb05`) + live `run_cad_three_pillars.py`.
* **7:00–10:30 (1-year push):** Q1 publish → Q2 engines → Q3 field proofs → Q4 Track-2 + million-gate (`wb00` right).
* **10:30–11:30 (CTA):** Point to Episode 01 and the HTML portal.
* **Full script:** `ep00_script.md`

---

## Episode 1 (11 min): "Squeezing a Cube Without Breaking Its Holes"
* **Thumbnail:** `wb01_horn_to_million_point.jpg` (left panel crop: glowing coral free face + teal retraction arrow, text: **"99% GONE, 0 HOLES BROKEN"**).
* **0:00–1:15 (Hook):** Show a noisy 1,000,000-voxel 3D heat-exchanger collapsing to 974 voxels in 17 milliseconds on screen (`fig_industrial_million_point.png`). Ask: *how do you delete 99.6% of an object and mathematically prove you didn't poke a single new hole or close a single cooling tunnel?*
* **1:15–4:30 (Whiteboard `wb01`):** Draw a 3D cube $p$ with one open free face $f$. Define the cubical horn $\Lambda_f(p) = \partial p \setminus \{f\}$. Explain Whitehead's elementary collapse.
* **4:30–8:00 (Manim `ep01_horn_retraction.mp4`):** Animate radial $\ell_\infty$ retraction pushing the interior onto the 5-face horn shell, then contrast **homotopy mode** vs. **covering mode** (Coppola–Weiss 2007 → active horn $R_f=\{f, f_{\mathrm{top}}\}$ covering 100% of vertices!).
* **8:00–10:15 (Live Terminal B-Roll):** Run `reduce_2007_horn()` and show `max_dim: 2 -> 1`, exact Betti numbers unchanged.
* **10:15–11:00 (Cliffhanger):** *"Wait—do we even need Horn retraction for logic synthesis? Doesn't ANY minimum prime cover keep the same topology? Next episode, Lean 4 proves the answer will blow your mind."*
* **Full script:** `ep01_script.md`

---

## Episode 2 (10 min): "This 4-Variable Circuit Broke My Intuition (Proved in Lean 4)"
* **Thumbnail:** `wb02_cover_noninvariance_q4.jpg` (side-by-side $\mathcal{M}_A$ connected vs $\mathcal{M}_B$ split, badge: **"0 AXIOMS · LEAN 4"**).
* **Full script:** `ep02_script.md`

---

## Episode 3 (13 min): "Teaching 1988 Berkeley Espresso & ABC a New Topological Trick"
* **Thumbnail:** `wb03_cad_abc_h3_duality.jpg` (chip diagram + `-10 cubes` / `100% SAT cec` stamps).
* **Tease:** Functional CAD / three-pillar package (`wb05`) for Verilog→Yosys→ABC with mandatory `cec`.
* **Full script:** `ep03_script.md`

---

## Episode 4 (12 min): "Breaking the Million-Point Barrier in 18 Milliseconds"
* **Thumbnail:** `fig_million_point_scaling.png` / `wb01` center tile graphic, text: **"2.1 MILLION POINTS · 33 ms"**.
* **Full script:** `ep04_script.md`

---

## Episode 5 (14 min): "One Million Points, Three Industries: CAD, Cryo-EM Biology & Quantum Codes"
* **Thumbnail:** `wb04_industrial_1M_workflow.jpg` (3-panel CAD / Cryo-EM / Quantum split, text: **"CAD · BIO · QUANTUM"**).
* **CAD block:** Cut to `wb05_three_pillar_cad.jpg` for Physical / VLSI / Functional C67 metrics (ISPD 12/12, 56×, 100% `cec`).
* **Full script:** `ep05_script.md`

---

## Episode 6 (10 min): "Next Stop: Million-Gate Industrial ABC Netlists (and Why We're Waiting on Hodge)"
* **Thumbnail:** `wb00_announcing_topospine.jpg` + Paper H cover, text: **"THE MILLION-GATE ROADMAP"**.
* **Close:** Align Conjecture E1 steps with Episode 00 Q1–Q4 calendar; Track-2 Hodge deferred until Track 1 ships.
* **Full script:** `ep06_script.md`
