# Homological applications

Start with [Watch the barcode form](barcode-lab/README.md). Download the
[newcomer pack](https://github.com/ajjcoppola/topospine/releases/tag/v0.2-homological-applications)
or open `barcode-lab/index.html` from a local checkout. No installation is
needed for playback.

- [Transit coverage](barcode-lab/01-transit-summary.md): How does adding one stop change a loop?
- [Two shapes](barcode-lab/02-shapes-summary.md): What can products of cohomology classes tell us that counts miss?
- [Cosmic voids](barcode-lab/03-cosmos-summary.md): When does a shell of triangles become a boundary?

![Three examples with synchronized persistent homology barcodes](barcode-lab/preview.jpg)

The [filtered simplicial engine](../../python/topospine/core/filtered.py)
computes intervals and representative cycles. The [tests](../../tests/test_barcode_lab.py)
check them on the same data used for the films. For other domains, see
the [applications index](../README.md).
