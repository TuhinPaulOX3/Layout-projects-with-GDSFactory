# P5 — Step 3 — L2: The search and the scoring

Criteria fixed in `P5_Step3_notes_L1.md` before any search.
Full tracing in `P5_Step3_L2_evidence.md` — every score cited to a section or figure.

---

## 1. The four picks

| role | source | score |
|---|---|---|
| **A — Architecture** | Arrazola et al., *Nature* **591**, 54 (2021), arXiv:2103.02109 | 19 / 22 |
| **B — Squeezer device** | Borghi, Brusaschi, Liscidini, Galli, Bajoni, *npj Quantum Information* **11**, 135 (2025) | 16 / 22 |
| **C — Filter** | Piekarek et al., *Opt. Lett.* **42**, 815 (2017) | 22 / 22 |
| **D — Platform** | CORNERSTONE Silicon Nitride MPW #9 Design Guidelines (Oct 2024) | requirements met |

Roles A, B and C are filled by three different groups, so no single source is load-bearing
twice.

## 2. What each gate actually removed

- **arXiv:2106.15534** — PPKTP crystals and a 3-D interferometer, source and interferometer
  separate. Fails G3 (not one die) and G5 (χ⁽²⁾).
- **arXiv:2202.00634** — monolithic SOI interferometer, but an off-chip ppKTP source
  grating-coupled in. Fails G3 and G5.
- **Borghi et al. for Role A** — the interferometer is "a fiber-based Mach–Zehnder
  interferometer" with a ~4 m fibre delay. One ring on the die, no on-chip mesh. Fails G3 for
  Role A, then wins Role B outright.
- **Lei et al., arXiv:2608.03402v1** and **Brusaschi et al., arXiv:2510.04300** — no journal
  reference on either. Held at G2; usable as corroboration, never load-bearing.
- **arXiv:1708.06344** — a third-order *ring* filter. Resonant, not interferometric: fails G3.
  Body never retrieved either.
- **Oser et al., ECIO 2019** — cascaded multimode Bragg gratings. Not interferometric: fails G3.

## 3. Role C, and why it scored 22 / 22

Piekarek et al. is not merely adequate for the role; it states every quantity the role was
defined to extract.

- **Topology, in our own vocabulary:** "Lattice filters are coherently cascaded unbalanced
  Mach–Zehnder interferometers (UMZI)." Third order, ΔL ≈ 95 µm with a 2ΔL section, couplers at
  0.5 / 0.71 / 0.92.
- **The T4 alignment condition, stated outright:** source ring FSR 400 GHz, cavity length
  ≈180 µm; "The FSR was designed to be 800 GHz, double that of the source." That is
  FSR_f = 2m · FSR_ring at m = 1.
- **Per-stage extinction separated from the total:** one stage ~20 dB; 4-stage ≈56 dB over
  1550–1558 nm; 8-stage ≥100 dB. Loss ≈0.25 dB per stage.
- **Where the reject goes:** "The unwanted output of each stage was tapered out into the
  cladding away from the grating couplers."
- **Stages cascaded incoherently**, with single-mode waveguide between them.

### T7 confirmed by measurement

The same paper measures the governing statement from T7 on real silicon:

- their floor was −65 dB, "limited by the background noise identified as the on-chip scattering
  from the pump"
- **two separate dies** were required because of it, each giving ≈65 dB of suppression of the
  unguided light
- Fig. 3 measures crosstalk against input-to-output port separation across 11 ports and finds
  "a reduction in crosstalk of less than 0.6 dB per 100 µm"
- and concludes that increasing port separation "is not a practical solution for fully
  suppressing the crosstalk"

So `achieved isolation = min(filter extinction, bypass isolation)`, with the bypass term
dominating, is not our inference — it is their measurement. It also sets realistic expectations
for the isolation corridor: distance alone buys well under 1 dB per 100 µm.

## 4. Two quantities the literature cannot give us

### 4.1 The ring–bus coupling gap — nobody publishes it

The weight-3 criterion *"ring–bus gap as a drawn dimension"* scores **0 for every candidate**,
including both held preprints. Lei et al. say only that "a bend directional coupler is used to
achieve over-coupling". No retrieved source states a gap.

What the literature *can* give, and what transfers, is dimensionless: **over-coupled, escape
efficiency ≈ 0.75**, agreed by Arrazola (≈75%), Vaidya (75–80%), Borghi (≈0.75) and Lei (≈70%).
That is a design target. The gap that delivers it on **our** film is an L4 output.

A gap is a coupling strength written as a length. κ is set by how far each mode's evanescent
tail reaches into the oxide between the guides, and that reach is governed by confinement. An
800 nm SiN core holds the mode tightly; a 300 nm core does not. Transplanting a gap across that
difference is a large multiplicative error, not a trim.

### 4.2 The group index — those who publish it disagree

| source | cross-section | L (µm) | FSR | n_g = c / (FSR · L) |
|---|---|---|---|---|
| Arrazola | 1500 × 800 nm | 710.0 (2π · 113) | 200 GHz | **2.111** |
| Lei (preprint) | 1700 × 800 nm | 716.3 (2π · 114) | ~200 GHz | **2.093** |
| Borghi | 1500 × 800 nm | 835 (perimeter) | ~200 GHz | **1.795** |

The two with *different* widths agree to 0.9%. The one that shares Arrazola's cross-section
exactly sits **15% lower** — backwards from what geometry predicts.

Si₃N₄ is ≈2.0 at 1550 nm, and a strongly confined 1.5 × 0.8 µm mode should give n_g *above* the
core material index, so 1.795 is implausible. Inverting with n_g = 2.09 gives FSR = 172 GHz for
an 835 µm round trip, which suggests the tilde on "~200 GHz" is carrying a rounded value.

**Quarantined** per L1 §5: Borghi keeps Role B; neither its FSR nor its perimeter is adopted as
a source of n_g.

And the conclusion that matters: **all three are 800 nm films; ours is 300 nm.** A 300 nm core
confines far more weakly, so none of these values transfers even if they agreed. Borrowing any
of them would produce exactly the failure T2 described — a chip perfectly self-consistent and
absolutely wrong, invisible to every geometric check.

**Both weight-3 quantities that the literature cannot supply are L4's job.** That is the
evidence case for the mode solve, established by scoring rather than asserted.

## 5. Role D — what the rules bind, and what they leave open

Confirmed from the PDF (full Table 2 in the evidence file):

- SiN core 300 nm ± 15 nm; BOX 3 µm; top cladding 2 µm ± 200 nm
- **practical minimum waveguide width 350 nm**, not 250 nm — the 250 nm entry carries a 20 µm
  maximum feature *length*, because long thin resist collapses
- **heater minimum gap 10 µm** on both metal layers (GDS 39 filaments, GDS 41 pads); filament
  minimum 600 nm, recommended 900 nm; pad minimum 2 µm; ≥2 µm overlap between the two
- **GDS 203 is processed into 5 µm trenches either side of each drawn waveguide** — the user
  draws the guide, CORNERSTONE draws the etch
- ≥10 µm between waveguides recommended against power coupling
- labels on GDS 100 are merged into SiN etch 1 and receive **no DRC**
- user cell 11.47 × 15.45 mm²; physical die ≈16.5 × 12.5 mm²
- propagation loss target < 0.6 dB/cm, TE, C-band
- 1 nm manufacturing grid
- **§6 publishes CORNERSTONE's own measured LPCVD SiN refractive index versus wavelength**,
  with tabular data on their website — a better dispersion source for L4 than a literature
  Sellmeier fit

Left open by Role D, therefore computed at L4: **bend radius** (no guidance given at all),
maximum waveguide width, n_eff, n_g, coupling gap, edge-coupler tip width.

---

## THE QUESTIONS

**Q1 (recall).** Which gate holds the Lei/Cui preprint out, and why does failing *that* gate not
imply its numbers are wrong?

> It is yet to qualify as a peer reviewed work. That doesn't invalidate its numbers.

*Reference.* Correct. G2 is about **evidential standing**, not correctness. The Lei/Cui numbers
may be exactly right. What is missing is independent attestation, so the paper can
**corroborate** — its unbalanced MZI filters at 2× the ring FSR independently reproduce
Piekarek's alignment choice, strengthening confidence in m = 1 as real design practice — but it
cannot **carry** a role, or an unreviewed claim becomes load-bearing in the design.

**Q2 (application).** Suppose a paper had given a ring–bus gap of 0.8 µm on an 800 nm SiN
platform. Could we have used it?

> Don't know.

*Reference.* No, and the reason is physical rather than procedural.

L1's table lets Role B supply the coupling *regime* and the escape-efficiency *target*, not a
dimension — the crossed-out arrow in the L1 schematic. The rule exists because a gap is a
coupling strength wearing a length's clothes: κ is set by how far each guided mode's evanescent
tail reaches into the oxide between the guides, and that reach is governed by confinement. An
800 nm core holds the mode tightly, so the field dies quickly and a small gap is needed to
couple. A 300 nm core confines far more weakly and the mode spreads much further. The same
0.8 µm on a 300 nm film could be grossly over-coupled — a large multiplicative error, not a
trim.

What transfers is the dimensionless part: *over-coupled, escape efficiency ≈ 0.75*. Then we
solve for whatever gap delivers that target on our film. The gap is the **output** of a
requirement plus a platform solve, never a transplanted number.

A small irony: the literature's refusal to publish gaps removed the temptation. Had someone
published 0.8 µm it would have looked authoritative, carried a citation, and been wrong for us.

**Q3 (bridge).** Three sources give a ring circumference together with an FSR. What single
quantity can you extract from each pair, and what do you notice across all three?

> We can extract the platform group index. The first two references have a different platform
> compared to the third one.

*Reference.* Group index: correct, and it is the only thing the pair yields.

The grouping is the other way round. All three are 800 nm SiN, and the two that share a
cross-section are **Arrazola and Borghi** (both 1.5 × 0.8 µm); Lei is 1.7 × 0.8 µm. So the two
with *different* widths agree to 0.9%, while the one sharing Arrazola's cross-section exactly
sits 15% below — backwards from what geometry predicts, which is what makes it a finding rather
than a spread. Full arithmetic in §4.2 above.
