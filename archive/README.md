# How TopoSpine began

What can the shape of a logic problem tell us about how to simplify it?
In a covering table we see rows and columns. Draw the same problem with
cubes and we can ask which faces are free to collapse. The subtlety is that
preserving the holes in a shape and preserving the cost of a minimum cover
are different requirements.

For a visual introduction, start with the [2022 PNW SIAM slides](SIAM-PNW-2022/PNW-SIAM-2022-Covrs-SHom.pdf).
For the original question, start with [Cover Homology](IWLS-1998/Cover-Homology.pdf).
These are historical documents, not statements of the current solver's guarantees.

## From logic covers to simple homotopy

- **1998 · [Cover Homology](IWLS-1998/Cover-Homology.pdf).** Alan J. Coppola, IWLS working paper, February 20.
  A Boolean cover gives a collection of cubes. The paper computes homology modulo two
  on small examples and asks whether that information can help bound the size of a cover.
  The proposed bounds in the appendix are conjectures.
- **2006 · [Cyclic-core drafts](cyclic_core_sat06/).** Early work on what to do when
  ordinary covering-table reductions stop.
- **2007 · [Cyclic Core Covering and Finite Cell Complexes](Cyclic_Core_2007/cyclic_core_031607.pdf).**
  Alan Coppola and Richard Weiss, unpublished March 16 manuscript and [April working notes](Cyclic_Core_2007/cyclic_core_042407.docx).
  Can one collapse replace two branches of the search in suitable cases?
- **2022 · [Cover Minimization and Simple Homotopy](SIAM-PNW-2022/PNW-SIAM-2022-Covrs-SHom.pdf).**
  Alan Coppola, PNW SIAM presentation. [Original PowerPoint](SIAM-PNW-2022/PNW-SIAM-2022-Covrs-SHom.pptx).

## A related thread: CRC benchmarks and PDCRC

How can we generate a family of circuits and check that each implementation
agrees with a reference model? This was a companion design and verification
problem, separate from the homology question.

- **1998 · CRC Benchmarks.** The [IWLS ’98 program](https://www.logic-synthesis.com/IWLS1998pro.html)
  lists both “CRC Benchmarks” and “Cover Homology” under Alan J. Coppola.
  No separate 1998 CRC manuscript has been identified in the recovered files.
- **2001 · [PDCRC: A Public Domain CRC Toolkit](PDCRC-2001/PDCRC-Toolkit.pdf).**
  Alan J. Coppola, submitted to HLDVT on July 1. The toolkit describes generating
  hardware models and checking them against software. The submission is not
  labeled here as a published paper or as the 1998 manuscript.
- **Related draft · [PDCRC: A Public Domain Self Verifying CRC System](PDCRC-2001/PDCRC-Abstract-Excerpt.pdf).**
  Title and abstract only. The remaining pages of the recovered Word file are template material.

## Provenance

The 2006, 2007 and 2022 materials were migrated from `math-tda/CyclicCore-2026`
on November 17, 2026. The 2007 files and both 2022 slide formats matched the
December recovery byte for byte and were left in place.

The December 29, 2026 additions are reading copies. The 1998 PDF was rendered from
`iwls98_hom.ps`; `iwls_f.ps` contains the same PostScript after normalizing printer
wrappers and line endings. The 2001 PDF comes from `hldvt01_1.PDF`, not a reflow
of the Word version. Historical phone, email and street-address lines were removed
from the two title pages. The abstract excerpt comes from `PDcrc.doc`.
The [source fingerprints](source-sha256.txt) identify the original files, which
are not included here. To check the three reading copies, run
`sha256sum -c reading-copies.sha256` from this directory.
