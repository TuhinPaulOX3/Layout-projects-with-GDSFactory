# P5 — Step 3 — Design values for Step 4

Source: the FEMWELL passes C1–C10, run by you, plus the arithmetic below. Platform: CORNERSTONE
SiN, 300 nm film, 3 µm BOX, 2 µm top oxide, TE at 1550 nm. Nitride index: the Luke 2015 fit
(substitution 2, kept by decision). No number here was taken from the old Project 5 document.

Status column: **measured** = read from a pass you ran; **derived** = arithmetic on measured
values; **declared** = set by decision; **estimate** = a hand calculation, not a solver output.

## 1. The values

| # | Quantity | Value | Status | Stated uncertainty |
|---|---|---|---|---|
| 1 | Waveguide width | **0.90 µm** | declared (you accepted it) | 25–28% below the TE1 cutoff bracket of 1.20–1.25 µm; inside the 20–40% rule |
| 2 | n_eff (TE0, 1550 nm) | 1.56042 | measured (C7) | ±2e-4 numerical (C6); material, see §3 |
| 3 | n_g | 1.93398 | measured (C7) | ±4e-4 numerical (C7 robustness); material, see §3 |
| 4 | Ring FSR | 200 GHz | declared (L3) | — |
| 5 | Ring radius | **123.36 µm** | derived: R = c / (2π n_g FSR) | ±0.05 µm numerical; −5 µm if the CSV index were right |
| 6 | Ring perimeter | 775.07 µm | derived | — |
| 7 | AMZI delay ΔL | **129.18 µm** | derived: L_ring / 6 | follows the ring |
| 8 | Filter period | 1200 GHz | declared (L3) | — |
| 9 | Width tolerance on n_g | ±0.0022 per ±10 nm | measured (n_g at 0.89 and 0.91 µm) | a 10 nm width error moves the FSR by 0.11%, 0.22 GHz |
| 10 | Bend radius, minimum | **50 µm** | derived: criterion ≤ 1e-3 dB per 90° | see §2 |
| 11 | Required κ² | **0.032** | derived: η/(1−η)·round-trip loss, η = 0.75, 0.6 dB/cm | 0.016 at 0.3 dB/cm, 0.064 at 1.2 dB/cm |
| 12 | Ring–bus gap | **about 1.0 µm** | **estimate** | ±0.1 µm; see §2, not solver-verified |
| 13 | Fibre | PM fibre, MFD 10 µm | declared (you) | Gaussian model only |
| 14 | Tip width | **0.25 µm** | derived from 13 and C10 | see §2 |
| 15 | Facet loss at the tip | about 0.44 dB, quote ≤ 0.5 dB | measured (C10 and a sandbox run at MFD 10.0) | lower bound; see §2 |

## 2. How the harder ones were obtained

**Bend radius (row 10).** C8 gave, at 0.90 µm width and with the PML far from the guide:
2e-4 dB per 90° at 50 µm, 2e-5 at 60 µm, and below 1e-7 from 80 µm up (upper bounds only). At 40 µm the
loss is of order 1e-2 dB per 90°, at 35 µm about 6e-3, at 30 µm 7e-2, at 20 µm 0.3, and these values
are good to a factor of 2 to 10 only (the PML independence table). The criterion "at most 1e-3 dB
per 90°" is met from 50 µm upward and not below it. The ring at 123 µm is about 2.5 times above
that radius.

**Ring–bus gap (row 12).** C9 gives Δn against gap for a parallel pair. A ring is not a parallel
pair, so the gap is an estimate, made like this. The bus is straight and the ring curves away,
so the local gap is g0 + x²/(2R). Δn falls off with gap as exp(−g/δ), with δ = 0.37 µm from the
C9 values between 0.8 and 1.2 µm. The effective interaction length is the Gaussian integral
L_eff = √(2π R δ) = 17.0 µm. The required phase angle is θ = asin(√0.032) = 0.180 rad, so
Δn(g0) = θλ/(π L_eff) = 5.2e-3, which C9 places at a gap of 1.03 µm. The mismatch between the
bus and ring propagation constants is about 4e-4 per µm, which over 17 µm is 0.007 rad and is
negligible. What this estimate leaves out: the ring mode's distorted shape, the bus
bend if any, and the trench processing around both guides. The solver has not checked it.
κ² changes by about 5% per 10 nm of gap (from C9 and from κ² ∝ exp(−2g/δ)).

**Tip (rows 14 and 15).** At MFD 10.0 µm the facet loss from the C10 model is 0.44 dB at a 0.25 µm tip
(window 16 µm), 0.45 dB at 0.26 µm, 0.75 dB at 0.28 µm and 2.9 dB at 0.35 µm. Wider tips lose more,
because their mode is smaller than the fibre mode. So the tip is pinned at the platform minimum
feature of 250 nm. Four consequences:

- A feature at the 250 nm minimum is limited to 20 µm in length (CORNERSTONE Table 2). The 250 nm
  section is a stub of at most 20 µm, after which the guide must widen. Widths above 350 nm have no
  length limit.
- The 0.25 µm mode is barely bound (0.0008 above the oxide) and extends about 5 µm. The loss rose from
  0.36 dB at an 8 µm window to 0.44 dB at 16 µm and is still creeping. It is a lower bound.
- A width near the film thickness (0.285–0.315 µm, since the film is 300 ± 15 nm) makes TE and TM
  degenerate, so the mode is hybrid and the model is meaningless. An etch bias that widens the tip
  moves it towards that region.
- The CORNERSTONE 5 µm trenches leave a nitride sheet 5 µm from the guide edge. A mode with a
  tail of this size is the case most affected by it. Not simulated (L5, entry 11).

## 3. What the material choice costs

The Luke fit was kept. The CSV from the CORNERSTONE site, used in a sandbox comparison that you did not
need to run, gives:

| | Luke (used) | CSV | Difference |
|---|---|---|---|
| n_core at 1550 nm | 1.9963 | 2.0626 | +0.066 |
| n_eff at 0.90 µm | 1.5604 | 1.5994 | +0.039 |
| n_g at 0.90 µm | 1.9340 | 2.0156 | +0.082 (4.2%) |
| ring radius at 0.90 µm | 123.36 µm | 118.36 µm | −5.0 µm |
| TE1 cutoff | 1.20–1.25 µm | 1.10–1.20 µm | about −0.1 µm |

Figure 3 in the same PDF reads about 2.02–2.03 by eye at 1550 nm, between the two, and the CSV does
not match that figure. Which one is right is not resolved. The bracket above stands as the size of this
risk on rows 2, 3, 5, 7 and 12. The gap and the tip were not re-evaluated with the CSV.

## 4. Not computed

- Thickness sensitivity (±15 nm).
- Wavelength dependence of κ² across the band.
- Bend loss at any width other than 0.90 µm.
- Anything involving the heaters.
