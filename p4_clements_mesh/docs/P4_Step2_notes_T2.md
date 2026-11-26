## Step 2 — T2: the 2×2 MZI as a tunable beam splitter

Schematic: `p4_step2_T2.svg` (to be placed in `docs/figures/`).

### Theory

**The block.** Two 50:50 couplers (C) with a phase shifter **θ** on the top arm between them, and a second phase shifter **φ** on the bottom output after the second coupler. The interferometer part is a Mach–Zehnder interferometer (MZI).

**Why the split is tunable.** The first coupler divides each input between two arms. θ delays one arm relative to the other. The second coupler recombines them, and the two paths add or cancel at each output. θ chooses which output receives the light, so a fixed 50:50 coupler pair acts as a beam splitter with an adjustable ratio.

**The matrix.** C = (1/√2)·[[1, i],[i, 1]]; a phase on one arm is diag(e^{iθ}, 1). Then

C · diag(e^{iθ}, 1) · C = i · e^{iθ/2} · [[ sin(θ/2), cos(θ/2) ], [ cos(θ/2), −sin(θ/2) ]]

(verified numerically at θ = 0, π/2, π, 2π/3).

Convention used from here on (top waveguide = 1, bottom = 2, θ on the top arm, φ after C₂):

- **bar**: light stays in its waveguide, power fraction **sin²(θ/2)**.
- **cross**: light switches waveguide, power fraction **cos²(θ/2)**.
- θ = 0: all cross. θ = π/2: 50:50. θ = π: all bar.

**What φ does.** It multiplies output 2 by e^{iφ}. A phase factor leaves |amplitude|² unchanged, so φ does not change the split. It matters only when this light later meets other light, which in a mesh it always does.

**Convention warning.** θ is the internal phase difference, so the power fractions carry θ/2. Published papers define their angle differently (a missing factor of 2, or cross and bar swapped). Step 3 fixes the primary reference and maps its angle onto ours.

**Shortfall of one block.** A general 2×2 unitary has 4 real parameters. The block has θ (split) and φ (relative output phase). It lacks the relative phase between the inputs and a freely settable common phase on both outputs (the factor i·e^{iθ/2} is slaved to θ). Counted in T3.

### Questions, my answers, reference answers

**Q1 (recall).** With our convention, where does light from input 1 go at θ = 0, and what is that state called? Which θ gives an equal split?

My answer: Light from input 1 goes to the cross output at θ = 0. That is the cross state. θ = π/2 gives the 50:50 split.

Reference: Cross state: the light leaves from output 2 (it switches waveguide). Equal split at θ = π/2.

**Q2 (application).** θ = 2π/3: what fraction appears in cross and in bar? Does φ = π change either number, and why?

My answer: Bar is sin²(θ/2) = 3/4; cross is cos²(θ/2) = 1/4. Setting φ = π changes neither number, as φ cannot influence the splitting ratio.

Reference: bar = sin²(π/3) = 3/4, cross = cos²(π/3) = 1/4 (sum 1). φ multiplies output 2 by e^{iφ}, a phase factor, which leaves |amplitude|² unchanged. It only affects later interference.

**Q3 (bridge).** A general 2×2 unitary has 4 real parameters but the block exposes only θ and φ. Which of the 4 does the block have, and which are missing?

My answer: First reply, "No idea". After a hint asking whether a unitary could put a different phase on each input, and a common phase on both outputs separate from θ: "Yes, in both cases."

Reference: The block has θ (split) and φ (relative phase of the outputs). Missing: the relative phase between the two inputs, and a free common phase on both outputs. Where these two phases are supplied from is covered in T3.
