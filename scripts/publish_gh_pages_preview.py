#!/usr/bin/env python3
"""Publish an unlisted, noindex GitHub Pages preview of TopoSpine v0.1-horn-springboard.

Stages everything inside a clean temporary directory and pushes ONLY an orphan
`gh-pages` branch to `origin`, leaving the user's current branch and working tree
completely untouched.

Default live preview URL:
  https://ajjcoppola.github.io/topospine/preview-horn-v01/
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE_DIR = ROOT / "releases" / "v0.1-horn-springboard"
GITHUB_URL = "https://github.com/ajjcoppola/topospine"

NOINDEX_META = '<meta name="robots" content="noindex, nofollow">'

REVIEWER_BANNER_CSS = """
.reviewer-bar{background:#FFFBEB;border-bottom:2px solid #F59E0B;color:#78350F;padding:.7rem 1.25rem;font-size:.92rem}
.reviewer-bar .wrap{max-width:1080px;margin:0 auto;display:flex;flex-wrap:wrap;gap:.75rem;align-items:center;justify-content:space-between}
.reviewer-pill{background:#F59E0B;color:#fff;font-weight:800;font-size:.74rem;letter-spacing:.04em;text-transform:uppercase;padding:.18rem .55rem;border-radius:999px;margin-right:.45rem}
.reviewer-bar a{color:#92400E;font-weight:700;text-decoration:underline}
"""

REVIEWER_BANNER_HTML = """<div class="reviewer-bar"><div class="wrap">
  <div><span class="reviewer-pill">Early Reviewer Preview</span><strong>Unlisted pre-launch copy</strong> — shared privately for feedback, technical review, co-authorship discussion, or benchmark dataset suggestions ahead of public release.</div>
  <div><a href="mailto:ajjcoppola@gmail.com?subject=TopoSpine%20Early%20Preview%20Feedback">Send Feedback to Alan (ajjcoppola@gmail.com)</a></div>
</div></div>
"""

ROOT_PLACEHOLDER_HTML = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{NOINDEX_META}
<title>TopoSpine — Open-Source Project</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:#F8FAFC;color:#102A43;display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0;padding:1.5rem}}
.box{{background:#fff;border:1px solid #E2E8F0;border-radius:12px;padding:2rem 2.2rem;max-width:540px;box-shadow:0 4px 14px rgba(16,42,67,.06)}}
h1{{margin:0 0 .5rem 0;font-size:1.5rem}}
p{{color:#334E68;line-height:1.6}}
a.btn{{display:inline-block;background:#0E7C7B;color:#fff;text-decoration:none;font-weight:600;padding:.5rem .95rem;border-radius:8px;margin-top:.5rem}}
</style></head>
<body><div class="box">
  <h1>TopoSpine</h1>
  <p>Public launch site coming soon. Source code, Lean 4 proofs, and papers live on GitHub.</p>
  <a class="btn" href="{GITHUB_URL}">Visit github.com/ajjcoppola/topospine &rarr;</a>
</div></body></html>
"""


def inject_noindex_and_banner(preview_dir: Path, include_reviewer_banner: bool) -> int:
    count = 0
    for html_file in sorted(preview_dir.rglob("*.html")):
        text = html_file.read_text()
        if NOINDEX_META not in text:
            text = text.replace("<head>", f"<head>{NOINDEX_META}", 1)
        if include_reviewer_banner and html_file.name == "index.html" and html_file.parent == preview_dir:
            if ".reviewer-bar{" not in text:
                text = text.replace("</style>", f"{REVIEWER_BANNER_CSS}</style>", 1)
            if 'class="reviewer-bar"' not in text:
                text = text.replace("<body>", f"<body>\n{REVIEWER_BANNER_HTML}", 1)
        html_file.write_text(text)
        count += 1
    return count


def run(cmd: list[str], cwd: Path) -> str:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True)
    return (proc.stdout + proc.stderr).strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish TopoSpine v0.1-horn-springboard to GitHub Pages.")
    parser.add_argument("--slug", default="preview-horn-v01", help="Unlisted subpath under GitHub Pages root.")
    parser.add_argument("--remote", default="origin", help="Git remote to push gh-pages to.")
    parser.add_argument("--no-reviewer-banner", action="store_true", help="Omit Early Reviewer Preview banner.")
    parser.add_argument(
        "--publish-public",
        action="store_true",
        help="Publish clean public launch portal at site root (/) while preserving /<slug>/ alias.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Stage only without pushing.")
    args = parser.parse_args()

    if not RELEASE_DIR.exists():
        raise FileNotFoundError(f"Release dir not found: {RELEASE_DIR}. Run scripts/build_springboard_release.py first.")

    remote_url = run(["git", "remote", "get-url", args.remote], cwd=ROOT)

    with tempfile.TemporaryDirectory(prefix="topospine_gh_pages_") as tmp:
        stage = Path(tmp)
        (stage / ".nojekyll").write_text("")

        if args.publish_public:
            shutil.copytree(RELEASE_DIR, stage, dirs_exist_ok=True)
            serve_py = stage / "serve.py"
            if serve_py.exists():
                serve_py.unlink()
            (stage / "robots.txt").write_text("User-agent: *\nAllow: /\n")
            # Preserve existing preview slug so previously shared links remain valid
            preview_dst = stage / args.slug
            shutil.copytree(RELEASE_DIR, preview_dst)
            if (preview_dst / "serve.py").exists():
                (preview_dst / "serve.py").unlink()
            n_html = len(list(stage.glob("*.html"))) + len(list(stage.glob("*/*.html")))
            print(f"Staged PUBLIC root + /{args.slug}/ alias ({n_html} root HTML pages)")
            commit_msg = "Publish TopoSpine v0.1-horn-springboard public launch portal"
        else:
            (stage / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
            (stage / "index.html").write_text(ROOT_PLACEHOLDER_HTML)

            preview_dst = stage / args.slug
            shutil.copytree(RELEASE_DIR, preview_dst)
            # Don't expose local server helper script on static host
            serve_py = preview_dst / "serve.py"
            if serve_py.exists():
                serve_py.unlink()

            n_html = inject_noindex_and_banner(preview_dst, include_reviewer_banner=not args.no_reviewer_banner)
            print(f"Staged {args.slug}/ ({n_html} HTML pages with noindex, reviewer_banner={not args.no_reviewer_banner})")
            commit_msg = f"Publish unlisted preview {args.slug} (v0.1-horn-springboard)"

        if args.dry_run:
            print("Dry run complete; not pushing.")
            return

        run(["git", "init", "-b", "gh-pages"], cwd=stage)
        run(["git", "config", "user.name", "Alan J. Coppola"], cwd=stage)
        run(["git", "config", "user.email", "ajjcoppola@gmail.com"], cwd=stage)
        run(["git", "add", "."], cwd=stage)
        run(["git", "commit", "-m", commit_msg], cwd=stage)
        run(["git", "remote", "add", "origin", remote_url], cwd=stage)
        run(["git", "push", "--force", "origin", "gh-pages"], cwd=stage)
        print(f"Pushed orphan gh-pages branch to {remote_url}")
        if args.publish_public:
            print("Public Launch Portal: https://ajjcoppola.github.io/topospine/")
        else:
            print(f"Preview URL: https://ajjcoppola.github.io/topospine/{args.slug}/")


if __name__ == "__main__":
    main()
