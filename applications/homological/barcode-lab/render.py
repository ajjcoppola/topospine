"""Render narrated-by-caption 720p clips from the same offline scenes as the viewer."""
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FPS = 20
STYLE = """
header, nav, #intro, .controls, .tools, #legend, .notes, details, footer {display:none}
main.wrap {width:1200px;padding-top:24px}
h1 {font-size:40px;margin-bottom:16px}
.stage canvas {height:378px}
.dual .stage canvas {height:185px}
.dual .readout {display:grid;grid-template-columns:1fr 1.2fr;gap:14px}
.dual .chart {grid-column:2;grid-row:1 / span 2}
.dual .status {min-height:90px}
.dual .bar {height:34px}
.chart .eyebrow {font-size:0}
.chart .eyebrow:before {content:'Selected intervals';font-size:12px}
.lab {height:476px}
.panel {height:475px}
#subtitle {margin-top:16px;font-size:21px;font-weight:500}
#scale {font:600 17px monospace;float:right;color:#00685e}
"""

# (seconds, ending radius, caption, display options). Pauses hold the scale
# fixed, so changing the sample is never depicted as a filtration step.
STORIES = {
    "transit": [
        (5, 210, "One disk per stop. The radius measures straight-line distance in metres.", {}),
        (5, 350, "At 248 m the disks surround a gap in Golden Gate Park. Its bar starts.", {}),
        (3, 350, "At 350 m one loop remains. Where would you put one more stop?", {}),
        (4, 350, "Same radius, one hypothetical stop added in coral. No enclosed gap remains.", {"extra": True}),
        (5, 500, "Back to the original stops. The last gap fills at 459 m.", {}),
    ],
    "shapes": [
        (5, .42, "Grow the scale on two noisy clouds. Watch two long loop bars emerge in each.", {}),
        (4, .7, "Amber triangles close around a cavity. The third row records its lifetime.", {"index": 2}),
        (4, .7, "Same counts: one component, two loops and one cavity in each cloud.", {}),
        (5, .8, "Only on the torus do the two loop classes give a nonzero cup product across 0.60–0.80.", {"index": 1}),
        (5, 1.25, "Keep growing. The bars stop at different radii as the holes fill.", {"index": 2}),
    ],
    "cosmos": [
        (5, 6.8, "909 galaxy spectra from SDSS DR18. Distances are in comoving megaparsecs.", {}),
        (4, 7.56, "Zoom into one pocket. The amber triangles do not yet close.", {"zoom": True}),
        (4, 7.97, "At 7.565 Mpc, 24 triangles enclose a cavity. Its H₂ bar begins.", {"zoom": True}),
        (4, 8.5, "At 8.378 Mpc a final tetrahedron completes the filling. The bar stops.", {"zoom": True}),
        (5, 16, "Six selected shells in one survey patch. Their bars record different spatial scales.", {}),
    ],
}


def movie(page, name, number):
    output = HERE / f"{number:02d}-{name}.mp4"
    with TemporaryDirectory(dir=HERE) as tmp:
        pending = Path(tmp) / output.name
        encode(page, name, pending)
        expected = FPS * sum(section[0] for section in STORIES[name])
        if imageio_ffmpeg.count_frames_and_secs(str(pending))[0] != expected:
            raise ValueError("Incomplete movie")
        pending.replace(output)


def encode(page, name, output):
    page.goto(HERE.joinpath("index.html").as_uri() + "#" + name)
    page.wait_for_function("id => episode === episodes[id]", arg=name)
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
        for seconds, target, line, opts in STORIES[name]:
            page.evaluate("""([line,opts]) => {
              if ($("stop").checked !== !!opts.extra) {
                $("stop").checked=!!opts.extra;
                setup(true);
              }
              $("zoom").checked=!!opts.zoom;
              for(const p of panels) p.index=opts.index||0;
              $("subtitle").textContent=line;
            }""", [line, opts])
            for frame in range(1, seconds * FPS + 1):
                r = start + (target - start) * frame / (seconds * FPS)
                page.evaluate("""([r,t]) => {
                  yaw=.35+t*.27; seek(r);
                  $("scale").textContent="r = "+$("value").textContent;
                }""", [r, elapsed + frame / FPS])
                if frame == 1 and not page.evaluate("""() =>
                    $("subtitle").getBoundingClientRect().bottom <= 720 &&
                    document.querySelectorAll(".track i").length > 0 &&
                    [...document.querySelectorAll(".track i")].every(bar=>
                      bar.getBoundingClientRect().width>0 && bar.style.left) &&
                    [...document.querySelectorAll(".status")].every(s=>
                      s.getBoundingClientRect().bottom<=document.querySelector(".lab").getBoundingClientRect().bottom)
                """):
                    raise ValueError("Caption or barcode missing or clipped")
                encoder.stdin.write(page.screenshot(type="jpeg", quality=93))
            start, elapsed = target, elapsed + seconds
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Video encoder failed")
    print(output.name, elapsed, "s", flush=True)


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for number, name in enumerate(STORIES, 1):
            tab = browser.new_page(viewport={"width": 1280, "height": 720})
            movie(tab, name, number)
            tab.close()
        browser.close()
