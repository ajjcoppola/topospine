"""Render narrated-by-caption 720p clips showcasing color-coded Horn reductions."""
import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FPS = 20
STYLE = """
header, nav, #intro, .controls, #legend, .notes, details, footer {display:none}
#stopOption, #pairOption, #spinOption, #zoomOption, #moment {display:none!important}
main.wrap {width:1216px;padding-top:14px}
h1 {font-size:32px;margin:4px 0 10px}
.lab {height:552px}
.panel {height:466px}
.stage canvas {height:372px}
.dual .stage canvas {height:178px}
.dual .readout {display:grid;grid-template-columns:1fr 1.25fr;gap:8px;padding:10px 14px}
.dual .chart {grid-column:2;grid-row:1 / span 2}
.dual .status {min-height:0;padding-top:5px;font-size:.79rem;line-height:1.32}
.dual .cup-box {margin-top:4px;padding:4px 7px;font-size:.72rem;gap:7px}
.dual .bar {height:29px}
.chart .eyebrow {font-size:0}
.chart .eyebrow:before {content:'Selected intervals';font-size:12px}
.tools {padding:8px 16px 6px;gap:10px;border-top:1px solid var(--rule)}
.horn-stats {margin-left:auto;font-size:.77rem;padding:5px 10px}
#colorKey {display:flex!important;padding:0 16px 8px;font-size:.75rem;gap:16px}
#subtitle {margin-top:11px;font-size:20px;font-weight:500;line-height:1.3}
#scale {font:600 16px monospace;float:right;color:#00685e}
"""

# (output stem, episode id, list of (seconds, ending radius, caption, display options))
# Pauses hold the scale fixed, so changing the sample is never depicted as a filtration step.
CLIPS = [
    ("00-grid", "grid", [
        (4, 1.32, "15 sites on a 13×10 cubical grid. Squares enter as disks reach grid centers.", {"mode": "full", "peel": 0}),
        (4, 1.60, "Three staggered H₁ gaps (A, B, C) open while 13 H₀ components merge.", {"mode": "full", "peel": 0}),
        (5, 1.60, "Click Horn moves: 362 removed cells (−63.8%) glow rose around the 205-cell emerald spine.", {"mode": "diff", "peel": 0}),
        (7, 1.60, "Peel all 181 equal-grade Horn pairs live—not a single H₀ or H₁ bar moves!", {"mode": "diff", "peel_from": 0, "peel_to": 181}),
        (6, 2.25, "Click Horn spine: sweep through gaps A, C and B using only 205 emerald cells (36.2%).", {"mode": "spine", "peel": 0}),
        (6, 2.80, "567 → 205 cells processed (−63.8%, 181 Horn pairs) with all 16 intervals exact.", {"mode": "diff", "peel": 0}),
    ]),
    ("01-transit", "transit", [
        (5, 210, "513 San Francisco Muni stops. Each disk grows by straight-line distance in metres.", {"mode": "full"}),
        (5, 350, "At 248 m disks surround Golden Gate Park; at 350 m one enclosed H₁ gap remains.", {"mode": "full"}),
        (5, 350, "Add one hypothetical stop in coral—changing the data destroys the loop.", {"mode": "full", "extra": True}),
        (5, 350, "Remove the extra stop & click Horn moves: 80 rose pairs collapse, yet the loop survives!", {"mode": "diff", "extra": False}),
        (6, 470, "Click Horn spine: 2,975 → 2,815 cells (−5.4%), same 598 intervals; gap closes at 459 m.", {"mode": "spine", "extra": False}),
        (6, 500, "Data edits change homology; equal-grade Horn reductions preserve every bar identically.", {"mode": "diff", "extra": False}),
    ]),
    ("02-shapes", "shapes", [
        (5, .45, "Torus vs. Sphere + two rings (240 points each in ℝ³). Watch two long H₁ loops form.", {"mode": "full", "index": 0}),
        (5, .70, "Amber triangles close an H₂ cavity in both clouds: identical β = (1, 2, 1) on 0.60–0.80.", {"mode": "full", "index": 2}),
        (5, .75, "𝔽₂ cup product separates them: Torus has a ∪ b ≠ 0; Sphere + rings is all zero.", {"mode": "full", "index": 1}),
        (6, .90, "Click Horn moves: rose removed pairs surge across Sphere + rings (−35.6%) and Torus (−12.7%).", {"mode": "diff", "index": 0}),
        (7, 1.15, "Click Horn spine: emerald skeletons preserve every loop, cavity and cup-product window.", {"mode": "spine", "index": 2}),
        (6, 1.25, "Sphere + rings drops 4,531 → 2,919 cells (−35.6%); Torus 4,453 → 3,887 (−12.7%).", {"mode": "diff", "index": 0}),
    ]),
    ("03-cosmos", "cosmos", [
        (5, 6.8, "909 SDSS DR18 galaxy spectra in comoving megaparsecs.", {"mode": "full"}),
        (5, 7.97, "Isolate shell A: at 7.565 Mpc, 24 amber triangles enclose a pocket of empty space.", {"mode": "full", "zoom": True}),
        (5, 8.50, "At 8.378 Mpc a coral tetrahedron completes the filling and ends the H₂ bar.", {"mode": "full", "zoom": True}),
        (6, 11.2, "Zoom out & click Horn moves: rose Horn-removed faces light up across the sky cutout.", {"mode": "diff", "zoom": False}),
        (7, 14.5, "Click Horn spine: 4,122 equal-grade Horn pairs (8,244 simplices!) vanish in emerald.", {"mode": "spine", "zoom": False}),
        (6, 16.0, "22,569 → 14,325 cells processed (−36.5%) with all 2,547 intervals matching GUDHI.", {"mode": "diff", "zoom": False}),
    ]),
    ("04-selfcup", "selfcup", [
        (5, .65, "Klein bottle (ℝ⁴) vs. Torus (ℝ³). Virtually identical 𝔽₂ barcodes and β = (1, 2, 1).", {"mode": "full", "pair": False}),
        (5, .75, "Both have a ∪ b ≠ 0—only the Klein bottle has diagonal self-cup b ∪ b ≠ 0!", {"mode": "full", "pair": False}),
        (6, 1.05, "Click Horn moves: 4,297 rose pairs peel off the Klein bottle (12,637 → 4,043, −68.0%).", {"mode": "diff", "pair": False}),
        (5, 1.25, "Click Horn spine: only 32% of the Klein bottle’s cells remain in emerald; bars exact.", {"mode": "spine", "pair": False}),
        (5, .65, "Switch to ℝP² (ℝ⁴) vs. S² ∨ S¹ (ℝ³): same β = (1, 1, 1), cup matrix [1] vs. [0].", {"mode": "diff", "pair": True, "r_from": .56}),
        (5, .80, "Rose Horn pairs strip 2,667 pairs (−62.0%) off ℝP² and 345 pairs (−22.7%) off S² ∨ S¹.", {"mode": "diff", "pair": True}),
        (5, .90, "Click Horn spine: ℝP² reduces 8,603 → 3,269 cells (−62.0%) with zero barcode error.", {"mode": "spine", "pair": True}),
    ]),
    ("05-chairs", "chairs", [
        (5, .35, "Paired 3D chair clouds: open backrest (left) vs. single center backrest slat (right).", {"mode": "full"}),
        (5, .45, "Open chair holds one big H₁ loop; the center slat splits it into two half-width loops.", {"mode": "full"}),
        (6, .65, "Click Horn moves: rose triangles flood the solid seat and legs as cells collapse away.", {"mode": "diff"}),
        (6, .95, "Click Horn spine: the open backrest loop survives to 0.984 on an emerald wireframe.", {"mode": "spine"}),
        (5, 1.15, "Huge rose reduction: 647 pairs (−66.3%) on open chair, 742 pairs (−67.2%) on bridged.", {"mode": "diff"}),
        (5, 1.25, "1,951 → 657 (−66.3%) and 2,209 → 725 (−67.2%) cells processed—all 420 intervals exact.", {"mode": "spine"}),
    ]),
    ("06-glass", "glass", [
        (5, .55, "102 atoms in a disordered Si–O tetrahedral network (bright Si, teal O).", {"mode": "full", "index": 0}),
        (5, .74, "Six medium-range atomic H₁ rings emerge around r = 0.42–0.50. Ring A glows amber.", {"mode": "full", "index": 0}),
        (5, .74, "Select row H₁ C to isolate a different 6-membered atomic ring in the same glass.", {"mode": "full", "index": 2}),
        (6, 1.05, "Click Horn moves: rose tetrahedral pairs light up across local clusters while rings survive.", {"mode": "diff", "index": 0}),
        (6, 1.65, "Click Horn spine: 412 equal-grade Horn pairs vanish, leaving 1,527 emerald cells.", {"mode": "spine", "index": 0}),
        (5, 2.20, "2,351 → 1,527 cells processed (−35.1%) across the full sweep—all 257 intervals exact.", {"mode": "diff", "index": 0}),
    ]),
]


def movie(page, stem, episode_id, sections):
    output = HERE / f"{stem}.mp4"
    with TemporaryDirectory(dir=HERE) as tmp:
        pending = Path(tmp) / output.name
        encode(page, episode_id, sections, pending)
        expected = FPS * sum(section[0] for section in sections)
        if imageio_ffmpeg.count_frames_and_secs(str(pending))[0] != expected:
            raise ValueError(f"Incomplete movie: {stem}")
        pending.replace(output)
    print(f"Saved {output.name} ({output.stat().st_size:,} bytes)", flush=True)


def encode(page, episode_id, sections, output):
    page.goto(HERE.joinpath("index.html").as_uri() + "#" + episode_id)
    page.wait_for_function("id => episode === episodes[id]", arg=episode_id)
    page.add_style_tag(content=STYLE)
    page.evaluate("""() => {
      document.querySelector("article").insertAdjacentHTML("afterbegin",'<div id="scale"></div>');
      document.querySelector(".lab").insertAdjacentHTML("afterend",'<div id="subtitle"></div>');
    }""")
    command = [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "image2pipe",
               "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "-", "-an", "-c:v",
               "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(output)]
    start = elapsed = 0
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for seconds, target, line, opts in sections:
            if "r_from" in opts:
                start = opts["r_from"]
            page.evaluate("""([line,opts]) => {
              if ($("stop").checked !== !!opts.extra) {
                $("stop").checked = !!opts.extra;
                setup(true);
              }
              if ($("pairToggle").checked !== !!opts.pair) {
                $("pairToggle").checked = !!opts.pair;
                setup("pair");
              }
              $("zoom").checked = !!opts.zoom;
              if (opts.mode) setHornMode(opts.mode);
              for (const p of panels) p.index = Math.min(opts.index || 0, p.data.features.length - 1);
              $("subtitle").textContent = line;
            }""", [line, opts])
            n_frames = seconds * FPS
            for frame in range(1, n_frames + 1):
                frac = frame / n_frames
                r = start + (target - start) * frac
                peel = opts.get("peel", None)
                if "peel_from" in opts and "peel_to" in opts:
                    peel = round(opts["peel_from"] + (opts["peel_to"] - opts["peel_from"]) * frac)
                page.evaluate("""([r,t,peel]) => {
                  yaw = .35 + t * .27;
                  if (peel !== null) {
                    peelSteps = peel;
                    $("peel").value = peel;
                    $("peelOut").textContent = peel + "/181";
                  }
                  seek(r);
                  $("scale").textContent = "r = " + $("value").textContent;
                }""", [r, elapsed + frame / FPS, peel])
                if frame == 1 and not page.evaluate("""() => {
                    const labBottom = document.querySelector(".lab").getBoundingClientRect().bottom;
                    const panelBottom = document.querySelector(".panel").getBoundingClientRect().bottom;
                    return $("subtitle").getBoundingClientRect().bottom <= 720 &&
                      document.querySelector(".tools").getBoundingClientRect().bottom <= labBottom + 2 &&
                      document.querySelector("#colorKey").getBoundingClientRect().bottom <= labBottom + 2 &&
                      document.querySelectorAll(".track i").length > 0 &&
                      [...document.querySelectorAll(".track i")].every(bar =>
                        bar.getBoundingClientRect().width > 0 && bar.style.left) &&
                      [...document.querySelectorAll(".status")].every(s =>
                        s.getBoundingClientRect().bottom <= panelBottom + 2);
                }"""):
                    raise ValueError(f"Layout clipped in {episode_id}: {line}")
                encoder.stdin.write(page.screenshot(type="jpeg", quality=93))
            start, elapsed = target, elapsed + seconds
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Video encoder failed")
    print(output.name, elapsed, "s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="*", help="Episode ids or stems to render (default: all)")
    args = parser.parse_args()
    wanted = set(args.only) if args.only else None
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for stem, episode_id, sections in CLIPS:
            if wanted and stem not in wanted and episode_id not in wanted:
                continue
            tab = browser.new_page(viewport={"width": 1280, "height": 720})
            movie(tab, stem, episode_id, sections)
            tab.close()
        browser.close()
