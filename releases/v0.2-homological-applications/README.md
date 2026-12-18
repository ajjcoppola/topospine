# Homological applications milestone

**For recipients:** [Download the starter ZIP](https://github.com/ajjcoppola/topospine/releases/download/v0.2-homological-applications/TopoSpine-v0.2-Starter-Pack.zip).
Extract the entire folder, then open `START-HERE.html`. The three movies
and nine PDFs can also be opened on their own. See [release notes](RELEASE_NOTES.md).

**For maintainers:** With Git, Python 3.10+ and Pandoc 3 installed, run
`python3 scripts/build_starter_pack.py --ref v0.2-homological-applications`
from the checkout at that tag. Before tagging, omit `--ref` to use HEAD.
The builder reads only committed inputs, renders native MathML and checks
files and local links after extraction. Generated archives and checksums
go under `build/` and are distributed as release assets, not Git blobs.
The HTML fragment and CSS in this directory are pack templates.

**Suggested note to forward**

> Here’s a short introduction to TopoSpine. Start with the transit map,
> then try the two 3D examples. The question is how much of a computation
> we can remove without losing the features we want to study. The ZIP
> includes short films, papers, articles and seminar slides. Extract it
> and open START-HERE.html. I'd love to hear which feature matters most
> in your own data.
