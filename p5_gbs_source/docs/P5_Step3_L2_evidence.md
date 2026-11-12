# P5 — Step 3 — L2 evidence

Every score below is traced to a section or figure. Per L1's rule, **an uncited score counts
as 0**. All candidates are listed, including those rejected at a gate.

Scoring scale: 0 absent · 1 present but qualitative or only inferable · 2 explicit with a
locatable section or figure. Weights from `P5_Step3_notes_L1.md`.

---

## 1. Retrieval record

| ref | how retrieved | outcome |
|---|---|---|
| Arrazola et al. 2021 | ar5iv HTML of arXiv:2103.02109 | full text |
| Borghi et al. 2025 | PDF supplied by Mishuk (nature.com refused direct fetch) | full text, pp. 1–6 |
| Piekarek et al. 2017 | PDF supplied by Mishuk (repository PDF loops https↔http) | full text, 4 pp. |
| Vaidya et al. 2020 | ar5iv HTML of arXiv:1904.07833 | full text |
| Lei et al. (preprint) | PDF supplied by Mishuk + arXiv HTML | full text |
| Brusaschi et al. (preprint) | arXiv HTML of 2510.04300 | full text |
| arXiv:2106.15534 | arXiv PDF | sufficient for gating |
| arXiv:2202.00634 | arXiv HTML | sufficient for gating |
| CORNERSTONE SiN MPW #9 | web fetch + PDF supplied by Mishuk | full, Table 2 confirmed from PDF p. 9–10 |
| arXiv:1708.06344 | export.arxiv.org listing | **abstract only** — body not retrieved |
| Oser et al., ECIO 2019 | conference PDF | full text |

---

## 2. Role A — Architecture

### Gate results

| candidate | G1 fetch | G2 measured | G3 subject | G5 χ⁽³⁾ | verdict |
|---|---|---|---|---|---|
| **A1** Arrazola et al., *Nature* **591**, 54 (2021) | pass | pass | pass | pass | **scored** |
| A2 arXiv:2106.15534 (*PRL* **127**, 180502) | pass | pass | **fail** | **fail** | out |
| A3 arXiv:2202.00634 | pass | pass | **fail** | **fail** | out |
| A4 Borghi et al., *npj QI* **11**, 135 (2025) | pass | pass | **fail** | pass | out |
| A5 "A manufacturable platform for photonic quantum computing", *Nature* (2025) | **fail** | — | — | — | not scored |

**A2 — gate evidence.** "are focused on PPKTP crystals to generate two-mode squeezed states";
the interferometer is a "compact 3-dimensional interferometer" with 144 modes, and the output
is "collected into the single-mode fiber". Source and interferometer are separate components,
so G3 fails (not one die). χ⁽²⁾ in PPKTP, so G5 fails.

**A3 — gate evidence.** Sec. III: "The chip is made using silicon-on-insulator" — the
interferometer is monolithic, but the source is an off-chip ppKTP waveguide whose beams "are
then coupled into a chip using grating couplers". G3 fails (source not on the die); G5 fails
(χ⁽²⁾).

**A4 — gate evidence.** Results, Experimental setup: the interferometer "is a fiber-based
Mach–Zehnder interferometer in which an electro-optic phase modulator (PM) is inserted in both
arms", with "A ~4m-long fiber" giving a 20 ns delay; Fig. 1a shows the fibre loop. One ring on
the die, no on-chip mesh; pump "is sufficiently low to reset the state of the resonator between
the pulses" and is suppressed "using a bandpass filter" off chip. G3 fails.

### A1 scoring — 19 / 22

| criterion | w | score | evidence |
|---|---|---|---|
| whole chain shown, pump in to facet out | 3 | 2 → 6 | Methods, *Integrated components*, Fig. 9a–d: MMI splitter tree, four ring squeezers, one AMZI per channel, rectangular MMI+phase mesh, edge couplers to a fibre array |
| element counts stated or derivable | 3 | 1 → 3 | rings = 4 (Hardware); AMZI = 1 per channel (Methods); "six SU(2) transformations" (Methods); input phase shifters = 3, on modes 0,1,2, mode 3 bare (Methods, *Chip calibration*). **Mesh phase count and crossing count not stated** — hence 1, not 2 |
| pump rejection in the circuit, with numbers | 2 | 1 → 2 | Methods: AMZI per squeezer; total rejection "well in excess of 100 dB"; **no per-stage figure** |
| circuit figure usable on screen | 2 | 2 → 4 | Fig. 9a–d; Fig. 2a |
| 4 spatial modes | 2 | 2 → 4 | Hardware, *Chip and control system*: four spatial modes, eight optical modes |

### A1 numbers recorded (role-permitted: topology and counts only)

- four spatial modes; eight optical modes (signal + idler)
- modules in order: MMI splitter tree 1→4 · 4 ring squeezers · 1 AMZI per channel ·
  rectangular mesh (six SU(2) transformations) · edge couplers → fibre array → off-chip filter
  stack → 8 TES detectors
- input phase shifters: **3** (modes 0, 1, 2)
- output phase column: none. "the SU(4) transformation has three extra free parameters that
  correspond to irrelevant output phases" (Hardware)
- die ≈ 10 × 4 mm (Hardware; Fig. 9 caption)
- fabricated by Ligentec SA; measured at Xanadu with TES detectors

### A1 numbers NOT adopted (dimensions — outside Role A's standing)

ring cross-section 1500 × 800 nm; ring radius 113 µm; FSR 200 GHz; loaded Q ≈ 7 × 10⁵;
linewidth 275 MHz FWHM; escape efficiency ≈ 75%. Held for the L3 arithmetic check only.

---

## 3. Role B — Squeezer device

### Gate results

| candidate | G1 | G2 | G3 | G4 | G5 | verdict |
|---|---|---|---|---|---|---|
| **B1** Borghi et al., *npj QI* **11**, 135 (2025) | pass | pass | pass | pass | pass | **16 / 22** |
| B2 Vaidya et al., *Sci. Adv.* **6**, eaba9186 (2020) | pass | pass | pass | pass | pass | **12 / 22** |
| B3 Arrazola et al. 2021, considered for Role B | pass | pass | pass | pass | pass | **12 / 22** |
| B4 Lei et al., arXiv:2608.03402v1 | pass | **held** | pass | pass | pass | preprint — corroboration only |
| B5 Brusaschi et al., arXiv:2510.04300 | pass | **held** | pass | — | pass | preprint — corroboration only |

**B4/B5 gate evidence.** arXiv:2608.03402v1, dated 4 Aug 2026, carries no journal reference or
DOI on its title page. arXiv:2510.04300 is "(Dated: October 7, 2025)" with no journal line.
G2 requires peer review; neither is attested.

### Scoring

| criterion | w | B1 Borghi | B2 Vaidya | B3 Arrazola |
|---|---|---|---|---|
| coupling regime explicit **and** escape efficiency | 3 | 2 → 6 | 2 → 6 | 1 → 3 |
| ring–bus gap as a drawn dimension | 3 | **0** | **0** | **0** |
| FSR and radius/circumference both given | 2 | 2 → 4 | 0 | 2 → 4 |
| SiN / low index contrast | 2 | 2 → 4 | 2 → 4 | 2 → 4 |
| tuning method described | 1 | 2 → 2 | 2 → 2 | 1 → 1 |
| **total** | | **16** | **12** | **12** |
| weight-3 subtotal | | 6 | 6 | 3 |

**B1 evidence.** Results, *Experimental setup*: "The resonator has a waveguide cross-section of
1.5 × 0.8 µm and a perimeter of 835 µm, corresponding to a free spectral range of ~200 GHz. The
resonator is over-coupled to the bus-waveguide, with a loaded quality factor of Q ~ 8 × 10⁵ and
a measured escape efficiency of ~0.75. The pump resonance is tuned to the wavelength of the
input laser using a thermal phase shifter placed on the top of the resonator." Pump 1544.53 nm;
λ_s1 = 1550.9 nm (193.3 THz), λ_i1 = 1538.18 nm (194.9 THz). Coupling gap: **not stated**.

**B2 evidence.** Sec. 1: Si₃N₄ rings clad in SiO₂, point-coupled, with microheaters; waveguide
cross-sections 800 × 1000 nm and 800 × 1650 nm. Fig. 1(d) caption: "three over-coupled
resonances near 1550 nm". Sec. 2.2: loaded Q ≈ 8 × 10⁵; escape efficiency ≈ 80%. Sec. 2.1:
escape efficiency ≈ 75%. Radius, circumference, FSR, intrinsic Q, coupling Q and coupling gap:
**all not given** — the paper uses the round-trip length L symbolically only.

**B3 evidence.** Methods, *Integrated components*: radius 113 µm, FSR 200 GHz, loaded Q ≈ 7 ×
10⁵, escape efficiency ≈ 75%, cross-section 1500 × 800 nm. The coupling **regime** is not named
(escape efficiency implies over-coupling but is not stated as such) → 1. Coupling gap: **not
stated**. Ring tuning implied by resonance locking but not described as a heater → 1.

### Tie-break

B2 and B3 tie at 12. Tie-break 1 (weight-3 subtotal only): B2 = 6, B3 = 3 → B2 ahead. Both are
beaten outright by B1 at 16.

**Role B → B1, Borghi et al., npj Quantum Information 11, 135 (2025).**

A secondary benefit: Role A and Role B are filled by different groups, preserving independent
corroboration.

### The standing zero

The weight-3 criterion *"ring–bus gap as a drawn dimension"* scores **0 for every candidate in
the role**, including both held preprints — Lei et al. state only that "a bend directional
coupler is used to achieve over-coupling", with no gap; Brusaschi et al. give no gap. No
retrieved source publishes a ring–bus coupling gap. **The gap cannot be sourced from the
literature and must come from the supermode solve at L4.**

### Quarantined number (L1 §5, tie-break 2)

B1's circumference/FSR pair is internally checkable and does not agree with the other sources:

| source | cross-section | L (µm) | FSR | n_g = c / (FSR · L) |
|---|---|---|---|---|
| Arrazola | 1500 × 800 nm | 710.0 (2π · 113) | 200 GHz | **2.111** |
| Lei (preprint) | 1700 × 800 nm | 716.3 (2π · 114) | ~200 GHz | **2.093** |
| Borghi | 1500 × 800 nm | 835 (perimeter) | ~200 GHz | **1.795** |

Arrazola and Lei agree to 0.9% despite different widths. Borghi shares Arrazola's cross-section
exactly yet sits 15% lower — backwards from what geometry predicts. Si₃N₄ is ≈2.0 at 1550 nm,
and a strongly confined 1.5 × 0.8 µm mode should give n_g *above* the core material index, so
1.795 is implausible. Inverting with n_g = 2.09 gives FSR = 172 GHz for an 835 µm round trip,
suggesting the tilde on "~200 GHz" is carrying a rounded value.

**Resolution:** B1 keeps Role B. Neither its FSR nor its perimeter is adopted as a source of
n_g. Recorded here; revisited in L3.

---

## 4. Role C — Filter

### Gate results

| candidate | G1 | G2 | G3 | G4 | verdict |
|---|---|---|---|---|---|
| **C1** Piekarek et al., *Opt. Lett.* **42**, 815 (2017) | pass | pass | pass | pass | **22 / 22** |
| C2 arXiv:1708.06344 (Si₃N₄ 3rd-order ring filter) | **fail** (abstract only) | — | **fail** (resonant, not interferometric) | — | out |
| C3 Oser et al., ECIO 2019 (cascaded multimode Bragg) | pass | **held** (conference abstract) | **fail** (not interferometric) | — | out |
| C4 arXiv:2204.01230 (single-stage MMI-MZI) | pass | **held** (preprint) | pass | — | held |
| C5 Lei et al., arXiv:2608.03402v1 | pass | **held** (preprint) | pass | pass | corroboration only |

### C1 scoring — 22 / 22

| criterion | w | score | evidence |
|---|---|---|---|
| measured extinction per stage, separated from total | 3 | 2 → 6 | "A single stage filter was expected to provide up to 20 dB pass-band to stop-band contrast"; Fig. 2 gives 2-, 4-, 6- and 8-stage spectra; "the 4-stage filter provided approximately 56 dB extinction between 1550 and 1558 nm"; "an estimate of at least 100 dB pass-band to stop-band contrast" for 8 stages |
| alignment to the source's comb | 3 | 2 → 6 | "Four of the structures were combined with microring resonator photon pair sources with a free spectral range (FSR) of 400 GHz (corresponding to a cavity length of ≈180 µm). The FSR was designed to be 800 GHz, double that of the source." Plus thermal overlap: chips A and B tuned to 29.5 °C and 30.6 °C with Peltier modules |
| stage count with stated rationale | 2 | 2 → 4 | "Filters on the same device with 2, 4, 6 and 8 cascaded stages were characterized and compared as shown in Fig. 2"; chip A carries a 6-stage, chip B a 4-stage filter (Fig. 1 caption); rationale — a single stage gives only ~20 dB, "Therefore, the lattice filter was incoherently cascaded to generate higher stage filters" |
| where the rejected light goes | 2 | 2 → 4 | "The unwanted output of each stage was tapered out into the cladding away from the grating couplers" |
| pass-port insertion loss | 1 | 2 → 2 | "We estimate the average loss per filter stage—calculated by subtracting the grating coupler loss from the peak transmission through the filter and dividing it by the number of stages—to be ≈0.25 dB"; signal channel 0.5–1.5 dB depending on cascade order |

### C1 numbers recorded

- **topology:** "Lattice filters are coherently cascaded unbalanced Mach–Zehnder
  interferometers (UMZI)". Third order; "The order is defined by the maximum number of
  elementary delays ΔL between the two outputs"
- ΔL ≈ 95 µm, with a 2ΔL section; coupler power splitting 0.5 / 0.71 / 0.92 (Fig. 1 inset)
- stop-band bandwidth designed ≥1 nm at −20 dB suppression
- stages cascaded **incoherently**, with single-mode waveguide between them
- source ring: FSR 400 GHz, cavity length ≈180 µm, Q ≈ 90 000, coherence length ≈5 mm in Si
- **filter FSR designed 800 GHz = 2 × source FSR** — the T4 alignment condition at m = 1
- platform SOI, fabricated by CEA-LETI in 193 nm lithography
- grating couplers matched to 127 µm V-groove pitch, ≈5 dB each
- polarisation: pump TE-to-TM rejection 20 dB; four grating couplers each suppressing TM by
  20–25 dB, giving ≈100–120 dB TE-to-TM rejection

### C1's measured confirmation of T7

- the measurement floor was "limited to around −65 dB by the background noise identified as the
  on-chip scattering from the pump, as shown in Fig. 2"
- two interconnected dies were required because of it: "to get beyond this limit and measure
  correlated photon pairs, two chips had to be interconnected, with each one providing
  approximately 65 dB of suppression of the unguided light"
- Fig. 3 measures optical crosstalk against input-to-output port separation over 11 ports:
  "a reduction in crosstalk of less than 0.6 dB per 100 µm" at larger spacings
- "Therefore, while increasing the distance between the input and output ports may lead to some
  improvement, it is not a practical solution for fully suppressing the crosstalk"
- "Full integration of single-photon sources, filters, and detectors is limited by the on-chip
  scattering. Future systems will have to mitigate this effect by understanding and managing the
  scattering in the full substrate."

This is `achieved isolation = min(filter extinction, bypass isolation)` measured on silicon,
with the bypass term dominating.

### C5 as corroboration only

Lei et al. use unbalanced MZI filters with FSR ≈ 400 GHz against a ring FSR ≈ 200 GHz — again
2 × the source FSR, m = 1 — and quote "> 30 dB extinction for the pump fields" for filters F1
and F2. Independent reproduction of C1's alignment choice. Not load-bearing (G2 held).

---

## 5. Role D — Platform

**CORNERSTONE Silicon Nitride MPW #9 Design Guidelines (Oct 2024).** Requirements check, not a
score.

| requirement | met | evidence |
|---|---|---|
| SiN, few-hundred-nm class | yes | §4: LPCVD SiN core h_wg = 300 nm ± 15 nm |
| published minimum width and gap | yes | Table 2 (p. 9–10) |
| published metal width and space | yes | Table 2, GDS 39 and 41 |
| published die area | yes | §5.1: standard user cell 11.47 × 15.45 mm²; §5.1.1: physical die ≈16.5 × 12.5 mm² |
| MPW-accessible | yes | the document is an MPW call |

### Table 2 — design rules summary (confirmed from the PDF)

| layer | GDS | field | min feature | min gap | max feature length | target CD |
|---|---|---|---|---|---|---|
| SiN etch 1, 300 nm full etch to BOX | 203 | light | 250 nm | 250 nm | 20 µm | 660 nm |
| | 203 | light | 350 nm | 250 nm | N/A | 660 nm |
| | 204 | dark | 250 nm | 250 nm | 20 µm | 660 nm |
| | 204 | dark | 250 nm | 350 nm | N/A | 660 nm |
| heater filaments | 39 | light | 600 nm | 10 µm | N/A | 900 nm |
| heater contact pads | 41 | light | 2 µm | 10 µm | N/A | 2 µm |
| cladding opening window | 22 | dark | 20 µm | 20 µm | N/A | 20 µm |
| cell outline | 99 | — | — | — | — | — |
| labels | 100 | dark | 250 nm | 250 nm | N/A | — |

### Consequences that bind our geometry

- **Practical minimum waveguide width is 350 nm, not 250 nm.** Footnote to Table 2: "For the
  waveguide layer there is a maximum feature length restriction of 20 µm when the minimum
  feature is 250 nm. This is because resist features that are long and thin can collapse during
  the development process. Resist widths of > 350 nm are stable and therefore there are no
  length restrictions for widths > 350 nm."
- **Heater minimum gap is 10 µm on both metal layers** (GDS 39 and 41). T6's thermal-crosstalk
  spacing argument is a hard DRC rule here.
- **GDS 203 is processed into 5 µm trenches either side of each drawn waveguide** (§5.2,
  Fig. 1). The user draws the guide; CORNERSTONE draws the etch.
- §5.3: "A minimum spacing between waveguides of at least 10 µm is recommended to avoid power
  coupling."
- §5.3: overlap of at least 2 µm between GDS 39 and GDS 41 recommended.
- §5.3: minimum cladding opening 20 × 20 µm².
- **Labels (GDS 100) are merged into SiN etch 1 by CORNERSTONE and receive no DRC.** Relevant
  to the Step 0 decision to draw labels on the generic PDK's TEXT layer (66/0).
- §4: BOX 3 µm thermal SiO₂; top cladding 2 µm ± 200 nm.
- §7, Table 3: propagation loss target < 0.6 dB/cm for TE in the C-band, straight single-mode
  strip waveguide.
- §5.5: 1 nm manufacturing grid; GDSII or OASIS.
- **§6 Material properties, Fig. 3: CORNERSTONE publish their own measured LPCVD SiN refractive
  index versus wavelength**, "also available in tabular format on our website". This is a better
  dispersion source for L4 than a literature Sellmeier fit, and L4 must use it or justify not
  doing so.

### Not given by Role D, therefore computed at L4

- bend radius — no guidance at all in the document
- maximum waveguide width — only a maximum feature *length* for narrow features is given
- n_eff, n_g, coupling gap, edge-coupler tip width
