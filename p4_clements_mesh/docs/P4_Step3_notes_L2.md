## Step 3 — L2: candidates scored against the frozen rubric

Schematic: `p4_step3_L2.svg` (to be placed in `docs/figures/`). Evidence per score: `P4_Step3_L2_evidence.md`.

### Result

Weighted totals (S1 to S6 as frozen in L1, maximum 33):

| id | paper | N, platform | G1 | scores S1..S6 | total | role |
|---|---|---|---|---|---|---|
| C1 | Taballione 2019, Opt. Express 27, 26842 | 8, SiN, Blass, 64 cells | fail | 3,3,2,2,2,3 | 28 | secondary: coupler imbalance |
| **C2** | **Taballione 2021, Mater. Quantum Technol. 1, 035002** | **12, SiN, square, 66 cells, depth 12** | **pass (fingerprint)** | 3,2,2,3,2,3 | **27** | **PRIMARY** |
| C3 | Taballione 2023, Quantum 7, 1071 | 20, 190 cells | pass | 3,1,2,2,2,0 | 21 | runner-up |
| C4 | Lu 2024, Nat. Commun. 15, 3515 | 8, SOI, triangular, 28 MZIs | fail | 2,3,3,2,2,0 | 24 | secondary: 8-mode SOI wiring |
| C5 | Rausell-Campo, Pérez-López, Capmany, APL Photonics 10, 026102 | hexagonal | fail | 2,1,3,3,1,0 | 19 | secondary |
| C6 | Carolan 2015, Science 349, 711 | 6, 15 MZIs, Reck-style | fail | 1,2,1,1,1,1 | 13 | not used |
| C7 | Clements 2016, arXiv 1603.08788 | abstract only at scoring time | G3 fail | not scored | — | reread in full in L4 |

Primary rule: top gate-passer with at least 20 of 33. C2 passes all gates at 27. Robustness: raising C2's S5 to 3 gives 29; raising C3's S6 to 3 gives 24, still below C2.

Checked against the uploaded PDF of C2: Fig. 1(b) shows the full mesh with every unit cell; unit cell = two 50:50 directional couplers, θ inside, φ on the bottom output; 66 cells, 12 modes, depth 12; 156 phase shifters, 132 voltage drivers. No L2 score changed.

### Questions, my answers, reference answers

**Q1 (recall).** Why can the paper with the highest raw score not be the primary? Name it, the gate it fails, its platform and mode count.

My answer: The highest raw score, 28, belongs to C1 (8×8 reconfigurable quantum photonic processor based on silicon nitride waveguides). That is a Blass matrix, with N² = 64 cells and not 28, so it fails G1, which requires a rectangular nearest-neighbour MZI mesh with θ and φ in every MZI.

Reference: C1, 28, fails G1 (Blass square mesh of 64 cells, not a rectangular mesh of 28 MZIs). SiN, 8 modes. A G1 failure cannot be primary; C1 is a secondary source for coupler imbalance. Note: G1 tests the structure, not the name "Clements".

**Q2 (application).** If C3 had scored 3 on S6, what would its weighted total be, and would it beat C2?

My answer: 24, No.

Reference: C3 scored S6 = 0, so +3 gives 21 → 24, below C2's 27. Not primary. (The question text was first reposted with "instead of 1"; S6 was 0. Wording error was mine, answer correct.)

**Q3 (bridge).** C2 has 132 voltage drivers but 156 phase shifters. Where do the missing 24 sit, and what does that say about what the chip is meant to measure?

My answer: Probably the ground terms have been common grounded.

Reference: 132 = 66 × 2 = every θ and φ in the mesh. The other 24 are the input and output phase shifters (12 + 12), used for delay compensation and external phase tuning (Sec. 2.1). That they are undriven is an inference from the counts, not stated in the paper. Without a driven output column D, the mesh reaches any unitary up to a phase per output, harmless when each output is detected on its own (T3). Sharing grounds changes wires and pads, not the number of heaters (T7). Correction recorded: grounding is not the explanation.
