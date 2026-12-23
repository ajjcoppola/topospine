"""Build the v0.2 reader ZIP from an explicit list of files at one Git revision."""
import argparse
from functools import cache
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
TAG = "v0.2-homological-applications"
NAME = "TopoSpine-v0.2-Starter-Pack"
PACK = f"releases/{TAG}"
LAB = "applications/homological/barcode-lab"
TRACK = "series/track1-million-point"
BLOGS = [
    "ep00_announcing_topospine", "ep01_original_horn_idea", "ep02_cover_noninvariance_lean4",
    "ep03_cad_abc_h3_duality", "ep04_million_point_mayer_vietoris",
    "ep05_industrial_cad_compbio_quantum", "ep06_million_gate_abc_roadmap",
]
BOARDS = [
    "wb00_announcing_topospine", "wb01_horn_to_million_point", "wb02_cover_noninvariance_q4",
    "wb03_cad_abc_h3_duality", "wb04_industrial_1M_workflow", "wb05_three_pillar_cad",
]
PDFS = {
    "papers/paper-a.pdf": "papers/A-cyclic-core/main.pdf",
    "papers/grids.pdf": "papers/A-cyclic-core/intuition_examples.pdf",
    "papers/paper-e.pdf": "papers/E-tda-horn-programs/main.pdf",
    "papers/paper-h.pdf": "papers/H-million-point-abc-horn/main.pdf",
    "seminars/overview.pdf": "docs/talks/siam_topospine_tda.pdf",
    "seminars/paper-a.pdf": "papers/A-cyclic-core/talk/main.pdf",
    "seminars/01.pdf": f"{TRACK}/seminars/seminar1_horn_and_lean4.pdf",
    "seminars/02.pdf": f"{TRACK}/seminars/seminar2_cad_espresso_abc.pdf",
    "seminars/03.pdf": f"{TRACK}/seminars/seminar3_million_point_industries.pdf",
}


def git(*args):
    return check_output(["git", *args], cwd=ROOT)


@cache
def pandoc_flags():
    help_text = check_output(["pandoc", "--help"], text=True)
    return [
        "--math-method=mathml" if "--math-method=" in help_text else "--mathml",
        "--syntax-highlighting=none" if "--syntax-highlighting=" in help_text else "--no-highlight",
    ]


def article(markdown):
    """Use native MathML so recipients need neither a CDN nor a local server."""
    return check_output([
        "pandoc", "-f", "markdown+tex_math_single_backslash-raw_html", "-t", "html5",
        "--wrap=none", *pandoc_flags(),
    ], input=markdown, text=True)


def page(title, body, home=False):
    prefix = "" if home else "../"
    back = '' if home else '<nav><a href="../START-HERE.html">← TopoSpine · Start here</a></nav>'
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · TopoSpine</title><link rel="stylesheet" href="{prefix}reader.css">
</head><body>{back}<main>{body}</main>{back}</body></html>
""".encode()


class Links(HTMLParser):
    def __init__(self, root, source):
        super().__init__()
        self.root, self.source = root, source

    def handle_starttag(self, tag, attrs):
        for attr, value in attrs:
            if attr not in ("src", "href") or not value:
                continue
            url = urlsplit(value)
            if tag == "a" and url.scheme in ("http", "https", "mailto"):
                continue
            if not url.path and value.startswith("#"):
                continue
            path = (self.source.parent / unquote(url.path)).resolve()
            if url.scheme or url.netloc or not path.is_relative_to(self.root) or not path.is_file():
                raise ValueError(f"Invalid or nonlocal dependency: {self.source.name}: {value}")


def collect(commit, working_tree=False):
    def read(path):
        if working_tree:
            return (ROOT / path).read_bytes()
        return git("show", f"{commit}:{path}")

    files = {name: read(src) for name, src in PDFS.items()}
    for name in ("LICENSE", "NOTICE"):
        files[name + ".txt"] = read(name)
    files["CITATION.cff"] = read("CITATION.cff")
    files["reader.css"] = read(f"{PACK}/reader.css")
    files["START-HERE.html"] = page("Start here", read(f"{PACK}/welcome.html.in").decode(), True)
    files["READ-ME.txt"] = (
        "Extract the whole ZIP, then open START-HERE.html in your browser.\n"
        "Keep the files together. The films and PDFs also open independently.\n"
        f"Source code and rebuild tools: https://github.com/ajjcoppola/topospine/tree/{commit}\n"
        "Questions: Alan J. Coppola <ajjcoppola@gmail.com>\n"
    ).encode()
    for name in ("viewer.js", "style.css", "scenes.js", "preview.jpg", "stops.csv", "galaxies.csv"):
        files["applications/" + name] = read(f"{LAB}/{name}")
    app = read(f"{LAB}/index.html").decode()
    app = app.replace("<strong>TopoSpine", '<strong><a href="../START-HERE.html">← Start here</a> · TopoSpine')
    files["applications/index.html"] = app.replace('href="README.md"', 'href="README.html"').encode()
    documents = {
        "papers/paper-a-summary": "papers/A-cyclic-core/paper-a-horn-retraction-summary.md",
        "papers/paper-e-summary": "papers/E-tda-horn-programs/paper-e-tda-horn-programs-summary.md",
        "seminars/guide": f"{TRACK}/seminars/million_point_seminar_guide.md",
        "applications/README": f"{LAB}/README.md",
    }
    for stem in ("00-grid", "01-transit", "02-shapes", "03-cosmos", "04-selfcup", "05-chairs", "06-glass"):
        files[f"applications/{stem}.mp4"] = read(f"{LAB}/{stem}.mp4")
        documents[f"applications/{stem}-summary"] = f"{LAB}/{stem}-summary.md"
    for dest, src in documents.items():
        text = read(src).decode()
        body = article(text).replace('-summary.md"', '-summary.html"')
        body = body.replace('href="README.md"', 'href="README.html"')
        files[dest + ".html"] = page(text.splitlines()[0].lstrip("# "), body)
    for i, stem in enumerate(BLOGS):
        text = read(f"{TRACK}/blogs/{stem}.md").decode()
        body = article(text).replace('href="ep00_announcing_topospine.md"', 'href="00.html"')
        body = body.replace("../../../releases/v0.1-horn-springboard/index.html",
                            "https://github.com/ajjcoppola/topospine/releases/tag/v0.1-horn-springboard")
        if i < len(BOARDS):
            name = BOARDS[i] + ".jpg"
            files["articles/" + name] = read(f"{TRACK}/whiteboards/{name}")
            body = f'<a href="{name}"><img src="{name}" alt="Episode {i} whiteboard"></a>' + body
        files[f"articles/{i:02}.html"] = page(text.splitlines()[0].lstrip("# "), body)
    files["SHA256SUMS.txt"] = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    ).encode()
    return files


def build(ref, out, working_tree=False):
    commit = git("rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").decode().strip()
    files = collect(commit, working_tree=working_tree)
    out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out) as tmp:
        archive = Path(tmp) / (NAME + ".zip")
        with ZipFile(archive, "w") as z:
            for name, data in sorted(files.items()):
                info = ZipInfo(f"{NAME}/{name}")  # fixed timestamp for reproducibility
                info.external_attr = 0o100644 << 16
                z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(archive) as z:
            z.extractall(tmp)
        root = (Path(tmp) / NAME).resolve()
        for name, data in files.items():
            path = root / name
            if path.read_bytes() != data:
                raise ValueError(f"ZIP round trip failed for {name}")
            if name.endswith(".html"):
                Links(root, path).feed(data.decode())
        result = archive.replace(out / archive.name)
    digest = sha256(result.read_bytes()).hexdigest()
    result.with_suffix(".zip.sha256").write_text(f"{digest}  {result.name}\n")
    print(f"{commit}: {len(files)} files, {result.stat().st_size:,} bytes\n{result}\n{digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--out", type=Path, default=ROOT / PACK / "build")
    parser.add_argument("--working-tree", action="store_true",
                        help="Read curated files from the working tree instead of git show")
    args = parser.parse_args()
    build(args.ref, args.out, working_tree=args.working_tree)
