## Step 3 — L4: what carries over from C2, and the angle convention

Schematic: `p4_step3_L4.svg` (to be placed in `docs/figures/`).

### Theory

**Kept from C2 (N = 12 → N = 8).** Rectangular nearest-neighbour topology; unit cell of two 50:50 couplers with θ inside and φ on the bottom output; the formulas for depth (N), occupancy (⌊N/2⌋, ⌊(N−1)/2⌋), MZI count N(N−1)/2 and phase count. Only N changes.

**Replaced.** SiN platform (0.1 dB/cm, minimum bend 100 µm) → generic PDK Si strip. Those numbers do not transfer.

**Step 4 floor-plan decisions.** Coupler type (MMI or directional); heater length; output column D included or not; delay compensation; pads and pitch (measured); optical I/O (edge ports or couplers).

**Not transferable.** Peltier and active cooling: a GDS has no thermal model.

**Angle conventions (power map).**
- Ours (T2): bar = sin²(θ/2), cross = cos²(θ/2); θ = 0 all cross; φ after coupler 2 on the bottom output.
- C2 (Sec. 2.3): same unit cell and power map; θ = 0 gives a zero in the bar entry. Phase of θ enters as e^(−iθ), ours e^(+iθ).
- Clements 2016, Eq. 1: reflectivity (bar) = cos²θc, θc ∈ [0, π/2]; φc on the input wire (ours and C2: output).
- Power mapping: cos²θc = sin²(θ/2) → **θc = π/2 − θ/2**. Our θ = 0 ↔ θc = π/2 (cross); θ = π/2 ↔ θc = π/4 (50:50); θ = π ↔ θc = 0 (bar).
- Not mapped: where φ sits (input or output) changes the recipe's phases. The explicit algorithm is in Clements's supplement, not in the 8-page PDF used here.

### Questions, my answers, reference answers

**Q1 (recall).** Three things from C2 that carry over unchanged to N = 8, and three that cannot be copied.

My answer: Kept as it is. The topology (rectangular, nearest-neighbour), the unit cell (two 50:50 couplers, θ inside, φ on the bottom output), and the formulas for depth, occupancy and counts. Only N changes, from 12 to 8. Not transferable. Peltier and active cooling. The platform is SiN with 0.1 dB/cm loss and a 100 µm minimum bend in C2. Ours is the generic Si PDK, so those numbers do not transfer.

Reference: kept: topology, unit cell, formulas. Not copied: SiN platform numbers (loss, bend radius), Peltier and active cooling, and one of: 1 mm Pt heater with ~385 mW, 132 PCB-bonded drivers, spot-size converters and PM fibre array. Note recorded: the answer repeats the wording of the schematic message; a third item in the student's own words was requested.

**Q2 (application).** Our θ = π/2 and θ = 0: Clements θc and splitting state.

My answer: θc = 0 (bar), θc = π/2 (cross).

Reference: θ = π/2 → θc = π/4, 50:50 (cos²(π/4) = 1/2). θ = 0 → θc = π/2, cross. θc = 0 (bar) belongs to our θ = π. Correction recorded: θ = π/2 is the 50:50 point (T2).

**Q3 (bridge).** ΔT for π at 1 mm and at 320 µm, using ΔT·L ≈ 8600 µm·K, and the cost of the shorter heater.

My answer: 13.4375, 4.3 K. The shorter heater requires more temperature dependence and hence more heat to be generated.

Reference: 320 µm → 8600 / 320 = 26.9 K; 1000 µm → 8.6 K (check: 200 µm → 43 K, as in T7). The values given were 8600 / 2L, a factor of 2 too small. Cost: a higher temperature rise (about 3 times) for roughly the same power (T7: power for π is independent of L to first order), so a hotter local spot and more thermal crosstalk into neighbours. Correction recorded: factor 2; and "more heat generated" is wrong, "higher temperature" is right.

---

## Step 3 — summary (L1 to L4)

- **Method:** criteria and weights frozen before any paper was fetched (L1): three gates G1–G3, six scores S1–S6, maximum 33, primary needs top gate-passer and at least 20.
- **Primary:** C2, Taballione et al. 2021, Mater. Quantum Technol. 1, 035002 (12 modes, SiN, 66 cells, depth 12), 27 of 33. Fig. 1(b) confirms G1: rectangular, nearest-neighbour, no crossings; column occupancy 6 and 5; 66 θ + 66 φ = 132; plus 24 input and output shifters = 156; 132 drivers.
- **Secondary sources by topic:** C1 (coupler imbalance, 28 but fails G1), C4 (8-mode SOI wiring), C5 (hexagonal mesh). C3 runner-up (21). C6 low (13).
- **Convention:** C2 and our T2 share the power map; Clements's θc = π/2 − θ/2. The φ position and the full programming recipe are not mapped here.
- **Open decisions for Step 4:** coupler type, heater length, D column, delay compensation, pad and column pitch, optical I/O.
