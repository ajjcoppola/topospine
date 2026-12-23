# TopoSpine v0.2 · Homological applications

**New here? [Download the starter pack](https://github.com/ajjcoppola/topospine/releases/download/v0.2-homological-applications/TopoSpine-v0.2-Starter-Pack.zip).** Extract the whole ZIP and open `START-HERE.html` in your browser. No Python, server or account is required. Choose the starter pack rather than GitHub's automatically generated source archives.

Open **Cubical grid & Horn peeling** in **Horn moves** mode: 362 cells (181 equal-grade Horn pairs) light up in **rose** around a 205-cell **emerald** spine. Drag **Peel pairs** to 181—not one of the 16 H₀ and H₁ bars moves. Then open **Cup product II** to see a Klein bottle and a Torus with nearly identical barcodes separated by the diagonal of the 𝔽₂ cup-product matrix (`b ∪ b ≠ 0`) while Horn moves strip 68% of the Klein bottle's 12,637 cells.

## Seven interactive field studies (with color-coded Horn moves)

Every study supports **Full complex** (cyan), **Horn moves** (emerald spine vs. rose removed pairs), and **Horn spine** (emerald spine alone), with every persistence interval verified against GUDHI over 𝔽₂ before and after reduction:

- **01 · Cubical grid & Horn peeling (ℝ²):** 15 synthetic sites on a 13 × 10 grid; peel 181 equal-grade Horn pairs (`567 → 205`, −63.8%) live while all 16 H₀ and H₁ intervals stay locked.
- **02 · Transit gaps (ℝ²):** compare 513 San Francisco Muni stop records with one hypothetical addition (`2,975 → 2,815`, 80 Horn pairs). Straight-line coverage is not a measure of transit demand.
- **03 · Cup product I · Torus vs. Sphere + rings (ℝ³):** both clouds have β = (1, 2, 1) across 0.60–0.80, separated by the 𝔽₂ cup-product matrix `[[0, 1], [1, 0]]` vs. `[[0, 0], [0, 0]]`.
- **04 · Cup product II · Klein bottle & ℝP² self-cup (ℝ⁴ → 3D view):** Klein bottle vs. Torus (nearly identical barcodes, both with `a ∪ b ≠ 0`, separated by the diagonal self-cup `b ∪ b ≠ 0`, `[[0, 1], [1, 1]]` vs. `[[0, 1], [1, 0]]`, with `12,637 → 4,043` = −68.0% Horn reduction), plus a live toggle to projective plane ℝP² vs. S² ∨ S¹ (β = (1, 1, 1), cup matrix `[1]` vs. `[0]`, −62.0% Horn reduction).
- **05 · Cosmic voids (ℝ³):** isolate 24 triangles around a pocket of empty space in 909 SDSS DR18 spectra (`22,569 → 14,325`, 4,122 Horn pairs, same 2,547 intervals).
- **06 · Open vs. bridged 3D chair (ℝ³):** one vertical center backrest slat splits one long H₁ loop `[0.169, 0.984)` into two half-width loops `[0.167, 0.519)` and `[0.169, 0.510)`, with 66–67% Horn reduction (`2,209 → 725`).
- **07 · Silica glass rings (ℝ³):** 102-atom disordered tetrahedral Si–O network (46 Si, 56 O) revealing six medium-range atomic H₁ rings (`2,351 → 1,527`, −35.1%).

The pack includes the offline interactive viewer, **seven captioned 720p films** and explanations, Papers A, E and H, illustrated grid examples, seven articles, six whiteboards, five slide decks and a speaker guide. [Data credits and methods](https://github.com/ajjcoppola/topospine/tree/v0.2-homological-applications/applications/homological/barcode-lab).

## For developers

The filtered simplicial and cubical engines compute persistence intervals over 𝔽₂, cycle representatives for finite bars, and cochain-level 𝔽₂ cup-product matrices restricted across test windows. The application builder verifies every full and Horn-reduced barcode against GUDHI (`pytest tests/test_barcode_lab.py`).

For the source and other application areas, see the [applications index](https://github.com/ajjcoppola/topospine/tree/v0.2-homological-applications/applications). To verify the download, put the ZIP and its `.sha256` file together and run `shasum -a 256 -c TopoSpine-v0.2-Starter-Pack.zip.sha256`.

Questions, collaborators and datasets are welcome: [Alan J. Coppola](mailto:ajjcoppola@gmail.com) · [GitHub Issues](https://github.com/ajjcoppola/topospine/issues).
