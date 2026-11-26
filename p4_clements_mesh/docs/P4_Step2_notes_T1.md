## Step 2 — T1: unitaries, and what a passive lossless mesh can implement

Schematic: `p4_step2_T1.svg` (to be placed in `docs/figures/`).

### Theory

**A mode is a waveguide.** One spatial channel: one waveguide, one wavelength, one polarisation. Its state is one complex number (amplitude and phase). Eight waveguides in give an input vector *a* of eight complex numbers.

**Linear optics gives a matrix.** Beam splitters and phase shifters add amplitudes; they do not multiply them. Each output amplitude is a weighted sum of all input amplitudes, so the whole chip is one matrix: **b = U a**. That equation is the complete optical description of the device.

**Two physical facts make U unitary.** The chip is passive (no gain) and, idealised, lossless (nothing absorbed or radiated). Total power out equals total power in for every input. In matrix form this is U†U = I, which splits into two statements:

- Each **column** has unit length: for each input *j*, the power fractions over all outputs sum to 1. N conditions.
- Different **columns** are orthogonal: distinguishable inputs stay distinguishable. N(N−1)/2 complex conditions = N(N−1) real. This is why a mesh can be inverted, which is the MIMO descrambling use.

**Knob count.** A free N×N complex matrix has 2N² real numbers. Unitarity removes N + N(N−1) = N². What remains is **N² real parameters** that a universal processor must set independently. At N = 8: 128 − 64 = 64.

**What it cannot do.** Only unitaries: no gain, no deliberate loss, no projection, no non-linearity. An arbitrary matrix needs U Σ V† (two meshes plus a row of attenuators for Σ). U is set at one wavelength; the mesh is dispersive.

### Questions, my answers, reference answers

**Q1 (recall).** Which two physical properties of the chip force U to be unitary, and what single conservation law do they express together?

My answer: The chip is passive (no gain anywhere) and lossless (no incoming light is absorbed or radiated). Together they express conservation of power; the total energy in the incoming light remains the same as in the outgoing light.

Reference: Passive and lossless. Together they conserve optical **power** (not energy), which is U†U = I.

**Q2 (application).** N = 4: how many real parameters does a 4×4 unitary have, how many would a free 4×4 complex matrix have, and what hardware must be added to apply an arbitrary non-unitary matrix?

My answer: 16 (4²) for the unitary, 32 for the free matrix, and a row of attenuators.

Reference: Unitary N = 4: 16 (N²). Free complex 4×4: 32 (2N²). Added hardware: a row of attenuators (the diagonal Σ in U Σ V†), plus a second mesh for V†.

**Q3 (bridge).** If all 64 parameters of U(8) came from two-phase blocks, how many blocks? The real Clements mesh at N = 8 has 28 MZIs. Where do the missing parameters come from?

My answer: 32 blocks. The Clements mesh uses 28; the missing parameters probably come from the output phase shifter column.

Reference: 64 / 2 = 32 blocks would be needed. 28 MZIs × 2 = 56. The missing 8 = N come from the output phase column **D**, one phase shifter per output mode. 56 + 8 = 64 = N². (Covered in T3.)
