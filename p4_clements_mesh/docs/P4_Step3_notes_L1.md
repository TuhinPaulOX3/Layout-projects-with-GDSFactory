## Step 3 — L1: selection criteria, fixed before any paper is fetched

Schematic: `p4_step3_L1.svg` (to be placed in `docs/figures/`).

### Theory

**Why the rules come first.** Choosing the rules after looking at the papers would let the rules be fitted to the paper that looks best. Fixed now, the pick can be checked against rules written without knowing the result. The rubric is frozen from this point.

**Three gates (pass or fail).** A paper failing a gate cannot be primary.

- **G1** Rectangular nearest-neighbour MZI mesh with θ and φ in every MZI.
- **G2** Peer-reviewed: journal article or conference proceedings, not preprint only.
- **G3** I can retrieve and read the full text in this session. If not, I say so and do not describe the paper from memory.

**Six scores, 0 to 3 each, times a weight (maximum 3 × (3+2+2+1+2+1) = 33).**

| criterion | weight | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|
| S1 circuit figure | ×3 | full mesh: every MZI and its heaters | full mesh, no heaters | one cell or a sub-mesh | none |
| S2 mode count N | ×2 | N = 8 | 6 to 12, not 8 | 4 to 5, or 13 to 20 | anything else |
| S3 platform | ×2 | SOI + thermo-optic heaters | SiN + thermo-optic heaters | other + thermo-optic | non-thermal tuning |
| S4 figures of merit | ×1 | 3 or more reported | two | one | none |
| S5 electrical interface | ×2 | channels AND packaging, shown | one of the two | mentioned only | not mentioned |
| S6 coupler information | ×1 | type, ratio, imbalance or its effect | type and design ratio | type only | none |

S4 counts from: loss, fidelity or extinction, heater power, thermal crosstalk, bandwidth.

**Roles.** The top-scoring paper passing all gates with at least 20 of 33 is primary. A paper failing only G1 can be secondary for one named topic. If no gate-passing paper reaches 20, I say so and ask; no primary is forced (options: lower the threshold, nominate another paper, or accept the best with its gaps stated). Ties break on S1, then S5, then S2. Every score cites a figure or section; anything unread scores 0 and is marked "not verified". Candidates come from my search plus any paper nominated by the user.

### Questions, my answers, reference answers

**Q1 (recall).** Name the three gates. What happens if no paper that passes them reaches 20 of 33?

My answer: Gate 1: it is a rectangular nearest-neighbour MZI mesh with θ and φ in every MZI. Gate 2: it is peer-reviewed: a journal article or conference proceedings, not a preprint alone. Gate 3: the paper can be retrieved and read in full. Second half, after being asked: "They are used as secondary sources."

Reference: Gates as above (G3: *I* can read it in this session). If none reaches 20 of 33, I stop and tell the user, who decides; no primary is forced. Secondary is a different case: it applies to a paper that fails G1 only. Correction recorded: the second half was answered with the secondary role, which is not the rule.

**Q2 (application).** A paper: Clements-type, N = 6, silicon with heaters; figure shows every MZI and its heaters; reports loss and heater power; states the number of electrical channels but nothing on packaging; names the coupler type but gives no ratio. Score S1 to S6, give the weighted total, and say whether it reaches the primary threshold.

My answer: "27, yes it does reach the primary threshold." After asking for the breakdown, the difference was found in S6, scored 2.

Reference: S1 3×3 = 9; S2 2×2 = 4 (N = 6 is "6 to 12, not 8"); S3 3×2 = 6; S4 2×1 = 2; S5 2×2 = 4; S6 1×1 = 1 (type only; score 2 needs the design ratio). Total **26**, above 20. Correction recorded: S6 is 1, not 2.

**Q3 (bridge).** Which of the six scored criteria do you expect most published papers to score lowest on, and why?

My answer: "Probably S5 and S6."

Reference: Both are reasonable picks. A paper's claim is its optical performance, so authors rarely show pads, packaging or per-coupler imbalance. This is a prediction to be tested against the real papers in L2, not assumed.
