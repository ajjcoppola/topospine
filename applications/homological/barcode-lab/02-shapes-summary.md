# 02 · Two loops and a cavity. A torus?

[Interactive study](index.html#shapes) · [34-second film](02-shapes.mp4)

At radius 0.70, count the loops and cavities before looking at the names
of the shapes. Each cloud has Betti numbers (1, 2, 1). Those counts stay
fixed from 0.60 through 0.80, though the complete barcodes differ.

Take a basis of H¹ at 0.80. Restrict it to the complex at 0.60. Both
classes remain independent on each shape. Multiply them and test whether
the result is a coboundary. The product survives on the torus. On the
sphere with two rings, every product of two degree-one classes is zero.
This is one interval calculation over F₂, not a reconstruction theorem.

Each cloud has 240 points: a 24 × 10 sample on a torus of radii 2.2 and 1,
or 160 points on a sphere and 40 on each unit ring, tangent at opposite
poles before perturbation. Both use Gaussian coordinate noise σ = 0.012
from the same NumPy generator, seed 17. The filtration uses ambient
Euclidean distances. The displayed loop representatives are not claimed
to be dual to the particular cohomology basis.

Related work: [Ivshina, Anikeeva & Zhou, Fig. 1](https://arxiv.org/html/2507.11151),
whose comparison uses intrinsic metrics and a common attachment point.
