## Step 2 — T3: counting the degrees of freedom

Schematic: `p4_step2_T3.svg` (to be placed in `docs/figures/`).

### Theory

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

### Questions, my answers, reference answers

**Q1 (recall).** For general N, write the number of MZIs, the number of phases inside the MZIs, and the number of phases in D. What do the last two add up to?

My answer: The number of MZIs is N(N−1)/2, the number of phases inside the MZIs is N(N−1), the number of phases in D is N. The last two add up to N².

Reference: N(N−1)/2 MZIs; N(N−1) phases inside the MZIs; N in D; N(N−1) + N = N².

**Q2 (application).** N = 6: give MZIs, phases inside MZIs, phases in D, total, confirm N². Heaters at one per phase, and how many in D?

My answer: MZIs = 15, phases inside MZIs = 30, phases in D = 6, total = 36 = 6². With one heater per phase: 36 heaters, 6 of them in D.

Reference: 15, 30, 6, total 36 = 6². 36 heaters, 6 in D.

**Q3 (bridge).** The six MZIs of N = 4 could form a triangle or a rectangle. What do you expect to differ between the two arrangements, for the optical path?

My answer: The longest optical path traversed by the photons.

Reference: Partly right. The longest path is one quantity; the *shortest* path matters equally, because each MZI crossed costs loss, so the spread between best and worst route is the figure of merit. The depth (number of MZI columns) also differs and sets the die length along the light direction. Numbers in T4.
