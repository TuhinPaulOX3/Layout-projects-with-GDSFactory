## Step 3 — L3: C2's circuit read against the fingerprint

Schematic: `p4_step3_L3.svg` (to be placed in `docs/figures/`). Source figure: C2 Fig. 1(b), cropped as `fig1b.png`.

### Theory

**What Fig. 1(b) shows (N = 12).**
- Every blue bar (one MZI) sits on two adjacent wires. Odd columns: wires 1–2, 3–4, … 11–12 (6 MZIs). Even columns: wires 2–3, … 10–11 (5 MZIs).
- 6 × 6 + 6 × 5 = 66 = N(N−1)/2. Depth 12 = N. Crossings: none. G1 passes on the figure, not only on the count.
- Wires 1 and 12 meet an MZI only in odd columns, so the shortest route is N/2 = 6 MZIs.
- Unit cell: two 50:50 directional couplers, θ inside, φ on the bottom output. The blue bar is the whole MZI drawn as one symbol, so θ is inside it; the red marks in the mesh are φ.
- 66 θ + 66 φ = 132 = N(N−1). Red marks on the left and right edges: 12 + 12 = 24. Total 156, as in the text; 132 drivers match the mesh phases exactly.

**What the figure does not show.** Coupler gap or length, bend radius, heater geometry, wiring and pads, angle values. Those come from the text or from nowhere; they are the L4 substitution table.

**Published against arXiv text.** The title differs; the facts used (66, 12, 156, 132, ~5 dB, Vπ, 385 mW) are the same in both. No line-by-line comparison was made.

**What survives from N = 12 to N = 8.** The pattern: alternating odd and even columns, adjacent wires only, no crossings, edge wires shortest route N/2, and the formulas. The numbers change: columns of 6 and 5 become 4 and 3, 66 MZIs become 28, depth 12 becomes 8.

### Questions, my answers, reference answers

**Q1 (recall).** From the figure: how many MZIs in an odd and in an even column at N = 12, and what do they add up to over 12 columns?

My answer: Odd column (6), even column (5). 6*6 + 5*6 = 66 MZIs compatible with the N*(N-1)/2 formula for N = 12.

Reference: 6 and 5; 6 × 6 + 6 × 5 = 66 = N(N−1)/2.

**Q2 (application).** Which of θ and φ is drawn inside the blue bar, and what does the figure mark in red inside the mesh? How many of each, and how does that reach 156?

My answer: θ is drawn inside the blue bar. Phase heaters. 132 + 24 (12 input heaters + 12 output heaters).

Reference: θ is inside the blue bar. Red inside the mesh is φ (external phase, bottom output). 66 θ + 66 φ = 132, plus 12 input and 12 output shifters = 24, total 156. Correction recorded: "phase heaters" does not say which phase, and 132 needed its split into 66 + 66.

**Q3 (bridge).** At N = 8: occupancy of an odd and an even column, total MZIs, and which of the figure's numbers survives unchanged.

My answer: Odd column 4 (N/2), even column 3 (N/2 − 1), total MZIs = 15 (N(N−1)/2), depth 8 (= N). Apparently every figure changes.

Reference: 4 and 3; total 28 (8 × 7 / 2; check 4 × 4 + 4 × 3 = 28); depth 8. All three numbers change (6 → 4 or 3, 66 → 28, 12 → 8). The pattern and the formulas survive. Correction recorded: 15 is the N = 6 value; N = 8 gives 28. Traces to T3.
