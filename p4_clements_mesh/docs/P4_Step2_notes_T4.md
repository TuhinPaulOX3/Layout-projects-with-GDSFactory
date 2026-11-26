## Step 2 — T4: Reck against Clements

Schematic: `p4_step2_T4.svg` (to be placed in `docs/figures/`).

### Theory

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

### Questions, my answers, reference answers

**Q1 (recall).** Depth of the Reck mesh and the Clements mesh as functions of N. At N = 8, how many MZIs does each kind of Clements column hold?

My answer: The depth of the Reck mesh is 2N − 3 columns, the depth of the Clements mesh is N columns. At N = 8, the odd Clements column has 4 MZIs, the even ones have 3.

Reference: Reck 2N − 3, Clements N. Odd columns ⌊N/2⌋ = 4, even columns ⌊(N−1)/2⌋ = 3.

**Q2 (application).** N = 6, assumed 0.2 dB per MZI (made up for the exercise, not a PDK value). For each mesh: longest route, shortest route, worst-case loss, best-case loss, spread.

My answer: Reck: longest route 2N − 3 = 9 MZIs, worst loss 9 × 0.2 = 1.8 dB; shortest 1 MZI, best loss 0.2 dB; spread 1.6 dB. Clements: longest 6 MZIs, 1.2 dB; shortest 3 MZIs, 0.6 dB; spread 0.6 dB.

Reference: identical. Reck 9 / 1 MZIs, 1.8 / 0.2 dB, spread 1.6 dB. Clements 6 / 3 MZIs, 1.2 / 0.6 dB, spread 0.6 dB. (Confirmed by script: N = 6 gives 9 columns and routes 1 to 9 for Reck, 6 columns and routes 3 to 6 for Clements.)

**Q3 (bridge).** Both meshes only put an MZI on two neighbouring wires. Why does that matter for the mask? What would a block on wires 1 and 4 have to do in the layout?

My answer: "I don't know." After a hint: "I give up." Answer supplied.

Reference: In a single waveguide layer, wires 2 and 3 lie between wires 1 and 4 and both must keep running to the right. A waveguide joining wires 1 and 4 would have to cut across them, so the mask would need waveguide crossings at that point. A block on adjacent wires has nothing between its two couplers, so no wire is crossed. The cost of a crossing, and why neighbours-only blocks suffice for every unitary, is T5.
