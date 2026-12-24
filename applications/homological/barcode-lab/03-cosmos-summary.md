# 03 · When does empty space acquire a boundary?

[Interactive study](index.html#cosmos) · [34-second film](03-cosmos.mp4)

Select the first bar and isolate its shell. At about 7.565 Mpc, 24
triangles close around an empty region. Each edge occurs an even number
of times. The resulting cycle does not bound until about 8.378 Mpc, when
one last tetrahedron completes a filling. Rotate the shell to see how
little a flat projection tells us.

The input is 909 galaxy spectra from [SDSS DR18](README.md). We convert
redshifts to comoving distance by integrating 1/E(z) with 16-point
Gauss–Legendre quadrature in a flat Ωₘ = 0.3 model, H₀ = 70 km/s/Mpc.
The six rows rank the longest H₂ bars ending by 16 Mpc whose final empty
balls fit inside both angular and radial limits. The counters include
all features. This geometric screen does not account for survey masks,
sampling density or peculiar velocities.

TopoSpine reduces 22,569 simplices to 14,325 with the same 2,547 nonempty
intervals over F₂ through the cutoff. A different cycle can represent the
same class. The amber shell is one choice from the original complex.

Related work: [Aggarwal et al.](https://arxiv.org/abs/2409.01905). This
exercise uses an alpha filtration and a different galaxy sample, not the
paper's Rips filtration or a reproduction of its void catalog.
