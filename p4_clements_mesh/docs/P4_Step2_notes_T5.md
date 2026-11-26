## Step 2 — T5: neighbours only, and why that means no crossings

Schematic: `p4_step2_T5.svg` (to be placed in `docs/figures/`).

### Theory

**What a crossing costs.** In one waveguide layer two waveguides can only meet by intersecting. A crossing component does this; each one adds some loss and leaks a small fraction of power into the crossed waveguides. Both effects multiply with the number of crossings. No figure is quoted here: any number used later is measured on the generic PDK's crossing component.

**The distant block.** A block on wires 1 and 4 needs wires 2 and 3 crossed: 2 crossings going in and 2 coming back if the wires return to their places, so 4 for one block. A block on adjacent wires has nothing between its two couplers: 0 crossings. A mesh made only of neighbour blocks has none anywhere.

**Why neighbours are enough (intuition, not proof).**

- A block on wires k and k+1 mixes only two rows of the matrix, so it can be tuned to turn one entry of those rows into zero.
- Zeroing every entry below the diagonal, one block each, in a safe order, reduces U to a diagonal of phases: the D column (T3).
- Entries below the diagonal: N(N−1)/2 = 28 at N = 8, equal to the number of MZIs. This is a consistency check and, like every count, a fingerprint, not a proof.
- That the recipe zeroes every entry without undoing an earlier zero is the construction in the literature (Step 3), not re-derived here.

**What neighbours-only buys on the mask.** One waveguide layer with no crossing component; a regular grid (every block on two adjacent rails; pitch measured in Step 4); a checkable property (crossings = 0, verified on the exported file in Step 6).

**What it does not buy.** Crossing-free optics does not make the heater wiring crossing-free. Each heater needs leads to pads, and on one metal layer a lead crossing another lead is a short (T7).

### Questions, my answers, reference answers

This chunk was taken without its check (`skip`). The questions are kept as asked, with the reference answers only.

**Q1 (recall).** In a single waveguide layer, how many crossings does a block on wires 1 and 4 need if the wires must return to their places? Why does a block on wires 3 and 4 need none?

My answer: skipped.

Reference: 4 crossings (2 in, 2 back). A block on wires 3 and 4 is on adjacent wires, so nothing lies between its two couplers.

**Q2 (application).** For N = 8, how many entries sit below the diagonal of U? Same count at N = 12, and the number of MZIs of a 12-mode mesh. What do the two counts agreeing tell you, and what do they not tell you?

My answer: skipped.

Reference: 28 at N = 8. At N = 12, 66 entries and 66 MZIs. Agreement says the architecture is consistent with one block per entry. It does not prove that the recipe reaches every unitary; that is shown by the construction in the literature.

**Q3 (bridge).** T2 gave two phase shifters per MZI, T3 counted 56 in the mesh plus 8 in D at N = 8. If every phase shifter has two leads, how many leads must reach the pads at N = 8?

My answer: skipped.

Reference: 64 phase shifters × 2 leads = 128 leads before any sharing. Sharing a return between heaters reduces the pad count; that trade is T7.
