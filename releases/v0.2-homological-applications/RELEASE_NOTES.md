# TopoSpine v0.2 · Homological applications

**New here? [Download the starter pack](https://github.com/ajjcoppola/topospine/releases/download/v0.2-homological-applications/TopoSpine-v0.2-Starter-Pack.zip).** Extract the whole ZIP and open `START-HERE.html` in your browser. No Python, server or account is required. Choose the starter pack rather than GitHub's automatically generated source archives.

Try the San Francisco stop map at 350 meters. Add one hypothetical stop and watch a loop disappear. Undo it, then switch to the filtered spine. The calculation gets smaller, but this time the bar survives.

## Three field studies

- **Transit gaps:** compare the observed geometry of 513 stop records with one hypothetical addition. Straight-line coverage is not a measure of transit demand.
- **Two shapes:** two noisy point clouds each have two loops and one cavity throughout a common range of radii. A cohomology product distinguishes them.
- **Cosmic voids:** turn a shell of triangles in a sample of 909 SDSS spectra. These are illustrative features, not a confirmed void catalog.

The pack includes the interactive viewer, three short captioned films and explanations, Papers A, E and H, illustrated grid examples, seven articles, six whiteboards, five slide decks and a speaker guide. [Data credits and methods](https://github.com/ajjcoppola/topospine/tree/v0.2-homological-applications/applications/homological/barcode-lab).

## For developers

The new filtered simplicial engine computes intervals over F₂ and cycle representatives for finite bars. The application builder checks the full barcode against GUDHI and compares it again after equal-grade free-face collapses in the viewing window. In the galaxy example, 22,569 simplices reduce to 14,325 with the same 2,547 intervals through 16 Mpc.

For the source and other application areas, see the [applications index](https://github.com/ajjcoppola/topospine/tree/v0.2-homological-applications/applications). To verify the download, put the ZIP and its `.sha256` file together and run `shasum -a 256 -c TopoSpine-v0.2-Starter-Pack.zip.sha256`.

Questions, collaborators and datasets are welcome: [Alan J. Coppola](mailto:ajjcoppola@gmail.com) · [GitHub Issues](https://github.com/ajjcoppola/topospine/issues).
