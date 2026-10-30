# Project 4 — Step 2 notes (consolidated)

Theory first (T1 to T7), then every question with my answer and the reference answer, in order.
Figures: `p4_step2_T1.svg` to `p4_step2_T7.svg` (place in `docs/figures/`).

## Contents

- Step 2 — T1: unitaries, and what a passive lossless mesh can implement
- Step 2 — T2: the 2×2 MZI as a tunable beam splitter
- Step 2 — T3: counting the degrees of freedom
- Step 2 — T4: Reck against Clements
- Step 2 — T5: neighbours only, and why that means no crossings
- Step 2 — T6: the couplers, and an error that phase cannot repair
- Step 2 — T7: the thermo-optic phase shifter, and why the wiring sets the die

---

# Part 1 — Theory

### Step 2 — T1: unitaries, and what a passive lossless mesh can implement

Schematic: `p4_step2_T1.svg` (to be placed in `docs/figures/`).



**A mode is a waveguide.** One spatial channel: one waveguide, one wavelength, one polarisation. Its state is one complex number (amplitude and phase). Eight waveguides in give an input vector *a* of eight complex numbers.

**Linear optics gives a matrix.** Beam splitters and phase shifters add amplitudes; they do not multiply them. Each output amplitude is a weighted sum of all input amplitudes, so the whole chip is one matrix: **b = U a**. That equation is the complete optical description of the device.

**Two physical facts make U unitary.** The chip is passive (no gain) and, idealised, lossless (nothing absorbed or radiated). Total power out equals total power in for every input. In matrix form this is U†U = I, which splits into two statements:

- Each **column** has unit length: for each input *j*, the power fractions over all outputs sum to 1. N conditions.
- Different **columns** are orthogonal: distinguishable inputs stay distinguishable. N(N−1)/2 complex conditions = N(N−1) real. This is why a mesh can be inverted, which is the MIMO descrambling use.

**Knob count.** A free N×N complex matrix has 2N² real numbers. Unitarity removes N + N(N−1) = N². What remains is **N² real parameters** that a universal processor must set independently. At N = 8: 128 − 64 = 64.

**What it cannot do.** Only unitaries: no gain, no deliberate loss, no projection, no non-linearity. An arbitrary matrix needs U Σ V† (two meshes plus a row of attenuators for Σ). U is set at one wavelength; the mesh is dispersive.

### Step 2 — T2: the 2×2 MZI as a tunable beam splitter

Schematic: `p4_step2_T2.svg` (to be placed in `docs/figures/`).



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

### Step 2 — T3: counting the degrees of freedom

Schematic: `p4_step2_T3.svg` (to be placed in `docs/figures/`).



**The ledger.** T1 gave the target: a universal mesh must set **N²** real parameters. The hardware supplies:

- **N(N−1)/2** MZIs.
- Two phases (θ, φ) per MZI: **N(N−1)** phases inside MZIs.
- A column **D** of one phase shifter on each of the N output modes: **N** phases.
- Total N(N−1) + N = **N²**.

| N | MZIs | phases inside MZIs | D | total | N² |
|---|---|---|---|---|---|
| 2 | 1 | 2 | 2 | 4 | 4 |
| 3 | 3 | 6 | 3 | 9 | 9 |
| 4 | 6 | 12 | 4 | 16 | 16 |
| 8 | 28 | 56 | 8 | 64 | 64 |

At N = 8 the 8 parameters not supplied inside the MZIs are the D column (answers the T1 bridge question).

**Why two per MZI, not four.** A general 2×2 unitary has four parameters (T2); one MZI supplies two. Neighbouring MZIs share a wire, and a phase on that wire is the output phase of one block and the input phase of the next. It is counted once. Giving every block four parameters would count each shared phase twice (N = 4: 6 × 4 = 24 against 16 needed). What a block cannot get from its neighbours is collected in D.

**What the count proves, and what it does not.**

- *Necessary:* fewer than N² phases can never reach every unitary.
- *Not sufficient:* N² phases could still be placed so that some unitaries stay out of reach. Reaching all of them is shown by a construction, a step-by-step recipe producing θ and φ for any target U. That recipe comes from the literature (Step 3) and is not re-derived here.

(Correction recorded: the chunk map described the count closing at N² as "the universality proof". It is a necessary condition, a fingerprint, not a proof.)

**Decision carried forward.** Without D, the mesh reaches every unitary only up to a phase on each output. That is harmless for intensity detection of each output and not harmless when outputs interfere with other light downstream. Whether D is built in this chip is a Step 4 floor-plan decision.

### Step 2 — T4: Reck against Clements

Schematic: `p4_step2_T4.svg` (to be placed in `docs/figures/`).



**Same optics, different arrangement.** Both meshes at N = 8 have 28 MZIs and the same 56 + 8 phases (T3). They differ only in how the MZIs are arranged along the light direction.

- **Reck (triangular):** depth **2N − 3** columns (13 at N = 8). Column occupancy 1, 1, 2, 2, 3, 3, 4, 3, 3, 2, 2, 1, 1.
- **Clements (rectangular):** depth **N** columns (8 at N = 8). Odd columns hold ⌊N/2⌋ MZIs (4), even columns ⌊(N−1)/2⌋ (3). Check: 4 × 4 + 4 × 3 = 28.

**Two figures of merit.**

- *Depth*: die length along the light. Clements 8 columns against Reck 13.
- *Route spread*: shortest route to longest route, counted in MZIs. Each MZI crossed costs loss, so the spread is the loss imbalance between modes.

| N = 8 | depth | shortest | longest | spread |
|---|---|---|---|---|
| Reck | 13 | 1 | 13 | 12 |
| Clements | 8 | 4 | 8 | 4 |

**Why the Clements shortest route is N/2.** An edge wire has an MZI only in odd columns. A photon that stays on the edge wire meets N/2 MZIs (even N). In Reck the edge wires almost miss the mesh while the middle wires see the whole depth, hence the large spread.

**Provenance.** The table values come from a script that enumerated every route through both topologies (Reck 13 / 1 / 13, Clements 8 / 4 / 8 at N = 8; N = 6 also run). The Reck triangle is built from the Reck block sequence and reproduces the known 2N − 3 depth and 28 MZIs. Step 3 checks the exact layout against the primary reference.

**Topology, not a programmed chip.** The routes are the ones the wiring allows; which route a photon takes depends on θ. Clements is more balanced, not uniform: crossing-free does not mean path-uniform. The Step 6 check traces this on the exported file.

### Step 2 — T5: neighbours only, and why that means no crossings

Schematic: `p4_step2_T5.svg` (to be placed in `docs/figures/`).



**What a crossing costs.** In one waveguide layer two waveguides can only meet by intersecting. A crossing component does this; each one adds some loss and leaks a small fraction of power into the crossed waveguides. Both effects multiply with the number of crossings. No figure is quoted here: any number used later is measured on the generic PDK's crossing component.

**The distant block.** A block on wires 1 and 4 needs wires 2 and 3 crossed: 2 crossings going in and 2 coming back if the wires return to their places, so 4 for one block. A block on adjacent wires has nothing between its two couplers: 0 crossings. A mesh made only of neighbour blocks has none anywhere.

**Why neighbours are enough (intuition, not proof).**

- A block on wires k and k+1 mixes only two rows of the matrix, so it can be tuned to turn one entry of those rows into zero.
- Zeroing every entry below the diagonal, one block each, in a safe order, reduces U to a diagonal of phases: the D column (T3).
- Entries below the diagonal: N(N−1)/2 = 28 at N = 8, equal to the number of MZIs. This is a consistency check and, like every count, a fingerprint, not a proof.
- That the recipe zeroes every entry without undoing an earlier zero is the construction in the literature (Step 3), not re-derived here.

**What neighbours-only buys on the mask.** One waveguide layer with no crossing component; a regular grid (every block on two adjacent rails; pitch measured in Step 4); a checkable property (crossings = 0, verified on the exported file in Step 6).

**What it does not buy.** Crossing-free optics does not make the heater wiring crossing-free. Each heater needs leads to pads, and on one metal layer a lead crossing another lead is a short (T7).

### Step 2 — T6: the couplers, and an error that phase cannot repair

Schematic: `p4_step2_T6.svg` (to be placed in `docs/figures/`).



**Two ways to make a 50:50 2×2 coupler.**

- *Directional coupler:* two waveguides run close together; light leaks across over a length L. The ratio depends on the gap g, L and the wavelength.
- *MMI 2×2:* light passes through a wide multimode section; the input field repeats itself as an image at the output. Width W and length L set the ratio. Generic PDK `mmi2x2`: 25.5 × 2.5 µm (Step 0).
- Qualitatively, the directional coupler is more sensitive to fabrication error and to wavelength; the MMI is less sensitive, with a small excess loss. Which one this chip uses is a Step 4 decision.

**The error.** Both couplers of an MZI split 50+δ : 50−δ (δ as a fraction, 0.05 = 55:45). In the all-cross state (θ = 0) the unwanted (bar) port keeps a **leakage floor of 4δ²**, for two identical couplers, however θ is set. The all-bar state still reaches 1. Verified numerically against the matrix product C · diag(e^{iθ}, 1) · C.

| split | δ | floor 4δ² | in dB |
|---|---|---|---|
| 51 : 49 | 0.01 | 0.0004 | −34 |
| 52 : 48 | 0.02 | 0.0016 | −28 |
| 55 : 45 | 0.05 | 0.0100 | −20 |
| 60 : 40 | 0.10 | 0.0400 | −14 |

dB = 10 · log₁₀(power fraction). The more negative number is the better one, because it means less leakage.

**Why θ and φ cannot repair it.** They add a phase to a signal; they never change how much power a coupler sends down each path. The error is in the amplitude, so no phase setting reaches below the floor. Every block has this limit, so some unitaries fall outside what the chip can reach. T3's count assumed each block could reach the full range 0 to 1.

**What the layout can and cannot do.** The imbalance is a fabrication outcome. The GDS holds only the geometry that sets it (coupler type, gap or width, length). The layout's control is that choice and keeping the two couplers of an MZI identical. The mesh-level effect of many such blocks comes from the literature (Step 3).

### Step 2 — T7: the thermo-optic phase shifter, and why the wiring sets the die

Schematic: `p4_step2_T7.svg` (to be placed in `docs/figures/`).



**The heater.** A metal strip above the waveguide warms it. Silicon's refractive index rises with temperature, so the light picks up phase: Δφ = 2π · (dn/dT) · ΔT · L / λ. A full 2π needs **ΔT · L = λ / (dn/dT) ≈ 1.55 µm / 1.8×10⁻⁴ K⁻¹ ≈ 8600 µm·K**. dn/dT ≈ 1.8×10⁻⁴ K⁻¹ is an approximate textbook value for silicon near 1550 nm; the generic PDK draws the heater but does not model heat, so the number is not in the GDS.

| heater length L | 100 µm | 150 µm | 200 µm | 300 µm | 400 µm |
|---|---|---|---|---|---|
| ΔT for 2π | 86 K | 57 K | 43 K | 29 K | 22 K |
| ΔT for π | 43 K | 29 K | 22 K | 14 K | 11 K |

To first order the electrical power for a π shift does not depend on L: a longer heater needs a lower ΔT but loses more heat. The heater length is a Step 4 decision.

**Thermal crosstalk.** Heat does not stop at the edge of the heater. With heater A on and heater B off, waveguide B still warms, so its phase moves though nothing touched it. Closer rows: more crosstalk. Farther rows: less crosstalk, more area. The effect is linear, so a real chip measures it as a matrix and corrects in software (calibration, not layout).

**Why the wiring sets the die.**

- At N = 8: 64 heaters (56 in the MZIs, 8 in D). 2 × 64 = 128 terminals if nothing is shared; 65 or more pads if returns are shared; 57 to 112 if D is not built.
- Pads grow as N², the edge available for them as N. There is always a crossover N beyond which pads, not optics, set the die.
- On one metal layer two leads cannot cross: overlap is connection. Every net passing a column needs its own lane, so lanes widen the columns and the pads fill the edge.
- Chain: two phases per MZI → every phase is a heater → every heater needs its own signal net → one metal layer, nets cannot cross, each gets a lane → lanes widen the columns, pads fill the edge.

Whether the wiring or the optics sets the die at N = 8 is a measurement (Step 4). Pad pitch and column pitch are not chosen here.

---

# Part 2 — Questions, my answers, reference answers

### Step 2 — T1: unitaries, and what a passive lossless mesh can implement

**Q1 (recall).** Which two physical properties of the chip force U to be unitary, and what single conservation law do they express together?

My answer: The chip is passive (no gain anywhere) and lossless (no incoming light is absorbed or radiated). Together they express conservation of power; the total energy in the incoming light remains the same as in the outgoing light.

Reference: Passive and lossless. Together they conserve optical **power** (not energy), which is U†U = I.

**Q2 (application).** N = 4: how many real parameters does a 4×4 unitary have, how many would a free 4×4 complex matrix have, and what hardware must be added to apply an arbitrary non-unitary matrix?

My answer: 16 (4²) for the unitary, 32 for the free matrix, and a row of attenuators.

Reference: Unitary N = 4: 16 (N²). Free complex 4×4: 32 (2N²). Added hardware: a row of attenuators (the diagonal Σ in U Σ V†), plus a second mesh for V†.

**Q3 (bridge).** If all 64 parameters of U(8) came from two-phase blocks, how many blocks? The real Clements mesh at N = 8 has 28 MZIs. Where do the missing parameters come from?

My answer: 32 blocks. The Clements mesh uses 28; the missing parameters probably come from the output phase shifter column.

Reference: 64 / 2 = 32 blocks would be needed. 28 MZIs × 2 = 56. The missing 8 = N come from the output phase column **D**, one phase shifter per output mode. 56 + 8 = 64 = N². (Covered in T3.)

### Step 2 — T2: the 2×2 MZI as a tunable beam splitter

**Q1 (recall).** With our convention, where does light from input 1 go at θ = 0, and what is that state called? Which θ gives an equal split?

My answer: Light from input 1 goes to the cross output at θ = 0. That is the cross state. θ = π/2 gives the 50:50 split.

Reference: Cross state: the light leaves from output 2 (it switches waveguide). Equal split at θ = π/2.

**Q2 (application).** θ = 2π/3: what fraction appears in cross and in bar? Does φ = π change either number, and why?

My answer: Bar is sin²(θ/2) = 3/4; cross is cos²(θ/2) = 1/4. Setting φ = π changes neither number, as φ cannot influence the splitting ratio.

Reference: bar = sin²(π/3) = 3/4, cross = cos²(π/3) = 1/4 (sum 1). φ multiplies output 2 by e^{iφ}, a phase factor, which leaves |amplitude|² unchanged. It only affects later interference.

**Q3 (bridge).** A general 2×2 unitary has 4 real parameters but the block exposes only θ and φ. Which of the 4 does the block have, and which are missing?

My answer: First reply, "No idea". After a hint asking whether a unitary could put a different phase on each input, and a common phase on both outputs separate from θ: "Yes, in both cases."

Reference: The block has θ (split) and φ (relative phase of the outputs). Missing: the relative phase between the two inputs, and a free common phase on both outputs. Where these two phases are supplied from is covered in T3.

### Step 2 — T3: counting the degrees of freedom

**Q1 (recall).** For general N, write the number of MZIs, the number of phases inside the MZIs, and the number of phases in D. What do the last two add up to?

My answer: The number of MZIs is N(N−1)/2, the number of phases inside the MZIs is N(N−1), the number of phases in D is N. The last two add up to N².

Reference: N(N−1)/2 MZIs; N(N−1) phases inside the MZIs; N in D; N(N−1) + N = N².

**Q2 (application).** N = 6: give MZIs, phases inside MZIs, phases in D, total, confirm N². Heaters at one per phase, and how many in D?

My answer: MZIs = 15, phases inside MZIs = 30, phases in D = 6, total = 36 = 6². With one heater per phase: 36 heaters, 6 of them in D.

Reference: 15, 30, 6, total 36 = 6². 36 heaters, 6 in D.

**Q3 (bridge).** The six MZIs of N = 4 could form a triangle or a rectangle. What do you expect to differ between the two arrangements, for the optical path?

My answer: The longest optical path traversed by the photons.

Reference: Partly right. The longest path is one quantity; the *shortest* path matters equally, because each MZI crossed costs loss, so the spread between best and worst route is the figure of merit. The depth (number of MZI columns) also differs and sets the die length along the light direction. Numbers in T4.

### Step 2 — T4: Reck against Clements

**Q1 (recall).** Depth of the Reck mesh and the Clements mesh as functions of N. At N = 8, how many MZIs does each kind of Clements column hold?

My answer: The depth of the Reck mesh is 2N − 3 columns, the depth of the Clements mesh is N columns. At N = 8, the odd Clements column has 4 MZIs, the even ones have 3.

Reference: Reck 2N − 3, Clements N. Odd columns ⌊N/2⌋ = 4, even columns ⌊(N−1)/2⌋ = 3.

**Q2 (application).** N = 6, assumed 0.2 dB per MZI (made up for the exercise, not a PDK value). For each mesh: longest route, shortest route, worst-case loss, best-case loss, spread.

My answer: Reck: longest route 2N − 3 = 9 MZIs, worst loss 9 × 0.2 = 1.8 dB; shortest 1 MZI, best loss 0.2 dB; spread 1.6 dB. Clements: longest 6 MZIs, 1.2 dB; shortest 3 MZIs, 0.6 dB; spread 0.6 dB.

Reference: identical. Reck 9 / 1 MZIs, 1.8 / 0.2 dB, spread 1.6 dB. Clements 6 / 3 MZIs, 1.2 / 0.6 dB, spread 0.6 dB. (Confirmed by script: N = 6 gives 9 columns and routes 1 to 9 for Reck, 6 columns and routes 3 to 6 for Clements.)

**Q3 (bridge).** Both meshes only put an MZI on two neighbouring wires. Why does that matter for the mask? What would a block on wires 1 and 4 have to do in the layout?

My answer: "I don't know." After a hint: "I give up." Answer supplied.

Reference: In a single waveguide layer, wires 2 and 3 lie between wires 1 and 4 and both must keep running to the right. A waveguide joining wires 1 and 4 would have to cut across them, so the mask would need waveguide crossings at that point. A block on adjacent wires has nothing between its two couplers, so no wire is crossed. The cost of a crossing, and why neighbours-only blocks suffice for every unitary, is T5.

### Step 2 — T5: neighbours only, and why that means no crossings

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

### Step 2 — T6: the couplers, and an error that phase cannot repair

**Q1 (recall).** In the all-cross state, what sets the lowest power the unwanted port can reach? Why can neither θ nor φ lower it?

My answer: In the all-cross state, the uneven splitting ratio (δ) of the coupler sets the lowest power the unwanted port can reach. The unwanted port keeps a leakage floor of 4δ². θ and φ add a phase to a signal. They never change how much power a coupler sends down each path. The error is in the amplitude, so no phase setting gets below the floor.

Reference: The splitting-ratio error δ of the couplers sets a floor of 4δ² (two identical couplers). Phase shifters change phase, not amplitude, so they cannot lower it.

**Q2 (application).** Couplers split 53:47 (δ = 0.03). Leakage fraction and dB? Better or worse than 52:48?

My answer: 4 × (0.03)² = 0.0036, −24.4369749923 dB, approximately −25 dB, better than 52:48 split. (After a hint on the conversion: dB = 10 · log₁₀ of the power fraction.)

Reference: 4δ² = 0.0036, i.e. 0.36 % leakage, 10 · log₁₀(0.0036) = −24.4 dB (rounds to −24, not −25). It is **worse** than 52:48 (0.0016, −28 dB): a larger imbalance gives a higher floor, and a floor of −24 dB is more leakage than −28 dB. Correction made after grading: the first reading of "better" was wrong.

**Q3 (bridge).** A heater warms the waveguide and changes the phase of the light in it. Two heaters sit side by side. What do you expect a heater to do to the phase in its neighbour's waveguide?

My answer: It'll affect its operation via unwanted thermal crosstalk.

Reference: Heat spreads sideways, so a heater shifts the phase of neighbouring waveguides a little as well. Phases then interact: setting one changes the others, and the chip cannot be programmed one phase at a time without allowing for it. Size, dependence and layout consequence are T7.

### Step 2 — T7: the thermo-optic phase shifter, and why the wiring sets the die

**Q1 (recall).** What ΔT · L does a 2π shift need, and to first order how does the power for a π shift change when you make the heater longer?

My answer: A full 2π needs ΔT · L ≈ 8600 µm·K. To first order the electrical power for a π shift does not depend on L, since a longer heater loses more heat.

Reference: ΔT · L ≈ 8600 µm·K. Power for π is independent of L to first order.

**Q2 (application).** 200 µm heater: ΔT for π? If doubled to 400 µm: ΔT for π, and the electrical power to first order?

My answer: "43 K, 21.5 K, unchanged." After a prompt about which values belonged where and the missing 400 µm number: "10.75K".

Reference: 8600 / (2 × 200) = 21.5 K for π at 200 µm (43 K is the 2π figure). At 400 µm: 10.75 K, since doubling L halves ΔT. Power unchanged to first order.

**Q3 (bridge).** Pads grow as N², the edge as N. At N = 8, 64 heaters. Name the two lengths to measure to decide whether the optics or the wiring sets the die.

My answer: The optics sets the length, the wiring sets the fanout region and hence the height.

Reference: Partly right. The optics sets the mesh length and the fan-out takes height, but the wiring also competes for the length when pads sit along the edges parallel to the light. The two lengths: (1) the edge length available, i.e. the mesh length = columns × column pitch; (2) the pad row length needed = number of pads × pad pitch. If (2) exceeds (1) the wiring sets the die length; otherwise the optics does and the fan-out only adds height. Assumes pads on those edges, a Step 4 decision.
