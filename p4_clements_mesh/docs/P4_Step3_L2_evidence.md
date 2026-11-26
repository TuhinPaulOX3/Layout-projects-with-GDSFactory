# Step 3 — L2: evidence behind every score

Rubric: as frozen in L1 (gates G1–G3; scores S1–S6 with weights ×3, ×2, ×2, ×1, ×2, ×1; maximum 33).

How the text was read: C1 from the PDF uploaded by the user (published version, figures viewed). C4 from the publisher's page text. C2, C3, C5, C6 from the arXiv version of the same work (`*` in the table). The shell could not download PDFs (proxy blocks the hosts), so for C2 to C6 figure contents are taken from captions and body text, not from the images. Where that matters it is stated.

## C1 — Taballione et al., "8×8 reconfigurable quantum photonic processor based on silicon nitride waveguides", Optics Express 27(19), 26842 (2019)
- G1 **fail.** Architecture is a Blass matrix: "128 reconfigurable elements: 64 tunable beam splitters ... and 64 additional phase shifters, arranged in a novel linear optical architecture" (Sec. 1); "64 unit cells" (Sec. 2). 64 = N², not N(N−1)/2 = 28.
- G2 pass (journal). G3 pass (PDF read in full).
- S1 = 3: Fig. 2(a) viewed; 64 unit cells, each a phase shifter (red) and a tunable beam splitter (blue), 8 wires in and out. Drawn as a rhombus; "in the real processor the elements are arranged on a square mesh".
- S2 = 3: N = 8.
- S3 = 2: stoichiometric SiN, thermo-optic (Sec. 2).
- S4 = 2: propagation loss 0.2 dB/cm, on-chip transmission ≥ 60 %, coupling ≈ 2.9 dB/facet (Sec. 2); tuning range ≈ 4.59 rad, splitting ratio adjustable 5 % to 95 % (Sec. 3.1); fidelities in Secs. 3.2–3.4. Heater power, crosstalk, bandwidth not stated.
- S5 = 2: 128 thermally tunable elements, "remotely controllable" (Sec. 2). Fig. 1 (viewed) is an artist's rendering with heaters, feed wires and bond pads in gold; no pad count, no PCB or driver description.
- S6 = 3: directional couplers; "distribution of the splitting ratios of the 128 directional couplers ... average value of 0.497 with a standard deviation of 0.126" (Sec. 3.1).
- Weighted total **28**. Role: secondary (fails G1 only), for measured coupler imbalance.

## C2 — Taballione et al., "A universal fully reconfigurable 12-mode quantum photonic processor", Materials for Quantum Technology 1(3), 035002 (2021), DOI 10.1088/2633-4356/ac168c
- Venue confirmed from the University of Twente research portal record. Text read: arXiv 2012.05673, titled "A 12-mode Universal Photonic Processor for Quantum Information Processing". Same work as far as the author list and subject show; the published text was not read and may differ.
- G1 **pass by fingerprint, not by words.** "Square topology of 12 input/output modes and circuit depth of 12"; unit cell "repeated 66 times" = 12·11/2 (Sec. 2). Each tunable beam splitter has an internal phase and an external phase on the bottom output. The text never says "rectangular" or "Clements"; it cites Reck and Clements for the decomposition. To be confirmed on the figure in L3.
- S1 = 3 (caption-based): Fig. 1(b) "functional design of the 12-modes photonic processor"; the caption identifies the tunable beam splitter built from two 50:50 directional couplers with a thermo-optic phase shifter in red. Fig. 4(c) shows "the heater layout".
- S2 = 2: N = 12.
- S3 = 2: SiN (TripleX), thermo-optic, 1 mm platinum heaters (Sec. 2).
- S4 = 3: insertion loss ≈ 5 dB (Sec. 3), fidelities (Table 1), HOM visibility 0.923, Vπ ≈ 10 V and ≈ 385 mW per element (Sec. 2). Crosstalk discussed but not quantified.
- S5 = 2: 132 voltage drivers connected to a PCB that was "fabricated and wire-bonded to the photonic processor"; "156 phase shifters, of which 24 are redundant and not connected". Pad and wire-bond counts not stated. Fig. 1(c) is a photo of the assembly and Fig. 1(d) a control schematic, but the captions do not identify the PCB; the "shown" condition for 3 is therefore not verified.
- S6 = 3: directional couplers, design 50:50 (k = 0.5); three TBSs show low HOM visibility "due to an imperfectly optimized 50:50 splitting ratio setting" (Sec. 3, Fig. 4). Imbalance not measured as a number.
- Weighted total **27**.

## C3 — Taballione et al., "20-Mode Universal Quantum Photonic Processor", Quantum 7, 1071 (2023), DOI 10.22331/q-2023-08-01-1071
- Text read: arXiv 2203.01801 v5 ("Accepted in Quantum 2023-07-07").
- G1 **pass by fingerprint.** Unit cell = tunable beam splitter followed by a phase shifter, repeated "1/2 N(N−1) times where N = 20 for a total of 190 unit cells" (Fig. 1b caption); 380 thermo-optic elements. Cites Clements in the text for the unit cell. Not stated as "rectangular".
- S1 = 3 (caption-based): Fig. 1(b) "functional design ... outline of the thermo-optic tunable elements (in red)".
- S2 = 1: N = 20.
- S3 = 2: SiN (TripleX), thermo-optic.
- S4 = 2: insertion loss 2.9 ± 0.2 dB; fidelity 97.4 ± 0.5 % (Haar-random); HOM visibility 98 %. Heater power, crosstalk magnitude, bandwidth not stated.
- S5 = 2: Fig. 1(a) caption: chip "wire-bonded to the control PCB"; 380 elements. Number of electrical channels, pads and drivers not stated.
- S6 = 0: coupler type not specified ("tunable beam splitter"); design ratio not stated; no measured imbalance.
- Weighted total **21**.

## C4 — Lu et al., Nature Communications 15, 3515 (2024), DOI 10.1038/s41467-024-47907-z
- G1 **fail.** "8 × 8 triangular optical mesh", 28 MZIs (Fig. 2d/e text). Triangular is the Reck-style layout.
- G2, G3 pass (publisher page, full text).
- S1 = 2: Fig. 2(d) schematic of the full mesh; Fig. 2(e) a single MZI with θ1 and θ2. Whether every heater is labelled on 2(d) is not stated.
- S2 = 3: N = 8 (eight single-mode channels).
- S3 = 3: SOI 220 nm, TiW thermo-optic heaters, Al routing (Methods).
- S4 = 2: crosstalk suppression ≥ 21.3 dB, isolation > 15.2 dB (Figs. 3–5), grating coupler losses (Fig. 2b), footprint 8.5 × 1.8 mm. Mesh insertion loss deferred to the supplement; fidelity, heater power, extinction not stated.
- S5 = 2: wire-bonded, mounted on a PCB (Fig. 2f microscope image, Fig. 3b photo); aluminium pads; channel count not stated.
- S6 = 0: the on-chip couplers named are mode (de)multiplexers; the MZI couplers' type and ratio are not stated.
- Weighted total **24**. Role: secondary (fails G1 only), for an 8-mode silicon thermo-optic mesh with a wire-bonded PCB.

## C5 — Rausell-Campo, Pérez-López, Capmany, "Programming universal unitary transformations on a general-purpose silicon photonic platform", APL Photonics 10(2), 026102 (listing found in search; text read: arXiv 2407.03235 v1)
- G1 **fail.** The physical mesh is hexagonal (17 hexagonal cells, 72 programmable unit cells); Clements and Reck are mapped onto it (Sec. III.D, Fig. 4).
- G2 pass (journal listing). G3 pass* (arXiv v1 read; published text may differ).
- S1 = 2: Fig. 4 shows the mapping; Fig. 1(b) a single unit cell with two internal phase shifters. Not every heater of the used mesh is labelled.
- S2 = 1: 3×3 and 4×4 unitaries.
- S3 = 3: silicon, thermo-optic (Sec. II).
- S4 = 3: 0.48 dB per unit cell, 1.3 mW per π, fidelities 98.4 % to 99.2 %.
- S5 = 1: "electronic circuitry" mentioned; channel count, pads, PCB not stated.
- S6 = 0: no conventional coupler; splitting by programmable unit cells.
- Weighted total **19**. Role: secondary (fails G1 only), for mapping a Clements mesh onto a general mesh.

## C6 — Carolan et al., "Universal linear optics", Science 349, 711 (2015) (listing found in search; text read: ar5iv of arXiv 1505.01182)
- G1 **fail (not shown).** Six modes, 15 MZIs; topology not named on the page; cites Reck for the decomposition and a layout whose outputs feed "all but the uppermost input mode of the following" block, i.e. Reck-style.
- G2 pass (journal listing). G3 pass* (ar5iv text).
- S1 = 1: Fig. 1(a) is the generic decomposition; Fig. 1(b) device schematic; not confirmed to show every MZI and heater.
- S2 = 2: N = 6.
- S3 = 1: silica-on-silicon, thermo-optic.
- S4 = 1: fidelities only (loss, extinction, power, crosstalk, bandwidth not stated).
- S5 = 1: DAC and Peltier cooler mentioned; channel count not stated.
- S6 = 1: silica directional couplers; ratio not stated.
- Weighted total **13**.

## C7 — Clements et al., "Optimal design for universal multiport interferometers" (2016)
- Only the arXiv abstract and metadata were retrieved; no journal reference is listed on that page. G3 **fail** as retrieved. Not scored. It is the source of the architecture; its recipe and angle convention are read in full in L4.
