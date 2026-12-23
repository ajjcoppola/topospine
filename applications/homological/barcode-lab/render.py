"""Render narrated-by-caption 720p clips from the same offline scenes as the viewer."""
import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FPS = 20
STYLE = """
header, nav, #intro, .controls, .tools, #colorKey, #legend, .notes, details, footer {display:none}
main.wrap {width:1200px;padding-top:20px}
h1 {font-size:36px;margin-bottom:14px}
.stage canvas {height:378px}
.dual .stage canvas {height:164px}
.dual .readout {display:grid;grid-template-columns:1fr 1.25fr;gap:10px;padding:12px 14px}
.dual .chart {grid-column:2;grid-row:1 / span 2}
.dual .status {min-height:0;padding-top:6px;font-size:.8rem;line-height:1.35}
.dual .cup-box {margin-top:5px;padding:4px 7px;font-size:.73rem;gap:7px}
.dual .bar {height:30px}
.chart .eyebrow {font-size:0}
.chart .eyebrow:before {content:'Selected intervals';font-size:12px}
.lab {height:476px}
.panel {height:475px}
#subtitle {margin-top:16px;font-size:21px;font-weight:500}
#scale {font:600 17px monospace;float:right;color:#00685e}
"""

# (output stem, episode id, list of (seconds, ending radius, caption, display options))
# Pauses hold the scale fixed, so changing the sample is never depicted as a filtration step.
CLIPS = [
    ("00-grid", "grid", [
        (4, 1.32, "15 sites on a 13×10 grid. Squares enter when their center reaches a disk.", {"mode": "full", "peel": 0}),
        (4, 1.60, "Three staggered H₁ gaps open—A, B and C—while H₀ components merge.", {"mode": "full", "peel": 0}),
        (4, 1.60, "Switch to Horn moves: 362 removed cells glow rose around the 205-cell emerald spine.", {"mode": "diff", "peel": 0}),
        (5, 1.60, "Peel all 181 equal-grade Horn pairs live—not one of the 16 barcode intervals moves.", {"mode": "diff", "peel_from": 0, "peel_to": 181}),
        (5, 2.80, "Only the 205-cell emerald spine remains. Every gap fills at its exact original radius.", {"mode": "spine", "peel": 0}),
    ]),
    ("01-transit", "transit", [
        (5, 210, "One disk per stop. The radius measures straight-line distance in metres.", {}),
        (5, 350, "At 248 m the disks surround a gap in Golden Gate Park. Its bar starts.", {}),
        (3, 350, "At 350 m one loop remains. Where would you put one more stop?", {}),
        (4, 350, "Same radius, one hypothetical stop added in coral. No enclosed gap remains.", {"extra": True}),
        (5, 500, "Back to the original stops. The last gap fills at 459 m.", {}),
    ]),
    ("02-shapes", "shapes", [
        (5, .42, "Grow the scale on two noisy clouds. Watch two long loop bars emerge in each.", {}),
        (4, .7, "Amber triangles close around a cavity. The third row records its lifetime.", {"index": 2}),
        (4, .7, "Same counts: one component, two loops and one cavity in each cloud.", {}),
        (5, .8, "Only on the torus do the two loop classes give a nonzero cup product across 0.60–0.80.", {"index": 1}),
        (5, 1.25, "Keep growing. The bars stop at different radii as the holes fill.", {"index": 2}),
    ]),
    ("03-cosmos", "cosmos", [
        (5, 6.8, "909 galaxy spectra from SDSS DR18. Distances are in comoving megaparsecs.", {}),
        (4, 7.56, "Zoom into one pocket. The amber triangles do not yet close.", {"zoom": True}),
        (4, 7.97, "At 7.565 Mpc, 24 triangles enclose a cavity. Its H₂ bar begins.", {"zoom": True}),
        (4, 8.5, "At 8.378 Mpc a final tetrahedron completes the filling. The bar stops.", {"zoom": True}),
        (5, 16, "Six selected shells in one survey patch. Their bars record different spatial scales.", {}),
    ]),
    ("04-selfcup", "selfcup", [
        (4, .58, "Klein bottle (ℝ⁴) vs. Torus (ℝ³). Watch nearly identical 𝔽₂ barcodes form.", {"mode": "full", "pair": False}),
        (4, .70, "Same β = (1, 2, 1) and a ∪ b ≠ 0—only the Klein bottle has diagonal self-cup b ∪ b ≠ 0.", {"mode": "full", "pair": False}),
        (4, .80, "Horn moves turn 4,297 pairs rose (−68%) on the Klein bottle with zero barcode change.", {"mode": "diff", "pair": False}),
        (4, .56, "Switch to ℝP² (ℝ⁴) vs. S² ∨ S¹ (ℝ³): same β = (1, 1, 1), cup matrix [1] vs. [0].", {"mode": "diff", "pair": True, "r_from": .56}),
        (4, .65, "On ℝP² the lone H¹ class squares to H² (a ∪ a ≠ 0); on S² ∨ S¹ the product vanishes.", {"mode": "diff", "pair": True}),
        (4, .90, "On the emerald Horn spine, 62% of ℝP²’s cells vanish while every bar survives.", {"mode": "spine", "pair": True}),
    ]),
    ("05-chairs", "chairs", [
        (4, .22, "Two 3D chair clouds: an open backrest on the left, one center slat on the right.", {"mode": "full"}),
        (4, .40, "The open chair holds one big H₁ loop; the center slat splits it into two half-loops.", {"mode": "full"}),
        (4, .40, "Color-coded Horn moves highlight redundant seat and leg triangles in rose.", {"mode": "diff"}),
        (4, .65, "The bridged half-loops close near 0.51 while the open backrest loop survives to 0.984.", {"mode": "diff"}),
        (4, 1.25, "On the emerald Horn spine, 66–67% of all simplices vanish with identical barcodes.", {"mode": "spine"}),
    ]),
    ("06-glass", "glass", [
        (4, .50, "102 atoms in a disordered Si–O tetrahedral network (bright Si, teal O).", {"mode": "full", "index": 0}),
        (4, .74, "Six medium-range atomic H₁ rings open around 0.42–0.50. Ring A glows in amber.", {"mode": "full", "index": 0}),
        (4, .74, "Select another row to isolate a different atomic ring inside the same disordered glass.", {"mode": "full", "index": 2}),
        (4, .90, "Switch to Horn moves: 412 rose pairs highlight local tetrahedral collapses (−35%).", {"mode": "diff", "index": 0}),
        (4, 1.35, "All six rings close around 1.02–1.08 on the emerald spine—exact same 257 intervals.", {"mode": "spine", "index": 0}),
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
                if frame == 1 and not page.evaluate("""() =>
                    $("subtitle").getBoundingClientRect().bottom <= 720 &&
                    document.querySelectorAll(".track i").length > 0 &&
                    [...document.querySelectorAll(".track i")].every(bar =>
                      bar.getBoundingClientRect().width > 0 && bar.style.left) &&
                    [...document.querySelectorAll(".status")].every(s =>
                      s.getBoundingClientRect().bottom <= document.querySelector(".lab").getBoundingClientRect().bottom + 2)
                """):
                    raise ValueError(f"Caption or barcode missing or clipped in {episode_id}: {line}")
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
