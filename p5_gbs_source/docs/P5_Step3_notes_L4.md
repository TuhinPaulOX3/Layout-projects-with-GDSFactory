# P5 — Step 3 — L4: Platform characterisation by mode solve (the femwell study)

Figures: `p5_step3_F1.svg` to `p5_step3_F6c.svg`, one or more per chunk, all saved in `docs/`.

Sources checked directly: the femwell source and docs in the archive you supplied
(`femwell/maxwell/waveguide.py`, `femwell/fiber.py`, and the examples `bent_waveguide.py`,
`vary_wavelength.py`, `selecting_modes.py`, `coupled_mode_theory.py`, `fiber_overlap.py`), plus the
GVD example page on the femwell website.

---

## 0. A record of what is and is not recoverable

This lesson ran across a context break. Be clear about what the file below is built from.

- **F5, F6a, F6b, F6c and the F4 Q3 answer** are complete, with your answers copied as you typed them.
- **F4 Q1 and Q2** carry your answers as they were quoted in the session summary.
- **F1, F2, F3 and the body of F4** are rebuilt from the schematics and from the session summary. The exact lesson wording was not recoverable.
- **Your answers to the F1, F2 and F3 questions, and the wording of those questions, were not recoverable.** The saved transcript begins after the break, so they are not in it. Those places are marked below. Nothing has been invented to fill them.

## 1. What this lesson is for

L2 showed that the numbers the layout needs cannot come from any source we hold: n_eff, n_g, the
bend radius, the ring–bus gap and the edge-coupler tip width. The papers used an 800 nm film and ours
is 300 nm. The generic PDK carries layers and geometry, not the physics of light in a guide. The
CORNERSTONE rules give thicknesses and minimum features, not modal numbers.

A mode solve stands in for the missing PDK entry. It is **not device simulation** and it makes **no
performance claim**.

Five passes come out of this lesson. They are specified here and **not yet run**. The coding is
deferred to the end of Step 3.

| pass | question | output |
|---|---|---|
| 1 | the width at which a second TE mode appears | the single-mode width, backed off from the cutoff |
| 2 | n_eff and n_g at 1550 nm | the ring radius, from R = c / (2π · n_g · FSR) |
| 3 | bend loss against radius, with a PML | the smallest safe radius, and a check on the ring radius |
| 4 | supermode splitting against gap | the ring–bus gap for the escape-efficiency target |
| 5 | tip mode against a fibre mode | the tip width, for a declared fibre MFD |

---

## 2. F1 — Modes of a straight guide  *(rebuilt from the schematic)*

Figure: `p5_step3_F1.svg`.

- A straight guide is the same everywhere along z. So the field can be written as a pattern in x and
  y times a travelling wave in z. The 3-D problem becomes a 2-D one on the cross-section.
- What is left is an eigenvalue problem. The eigenvalue is **β²**, not n_eff. The effective index is
  derived from it: **n_eff = β / k₀**, with k₀ = 2π/λ. The phase velocity is c / n_eff.
- The cross-section is cut into triangles. The operator becomes two matrices and the problem is a
  generalised matrix eigenvalue problem, A x = λ B x. The solver returns a few eigenvalues near where
  you ask.
- A mode is **guided** when n_clad < n_eff < n_core. The levels are discrete, like bound states in
  a well, and finitely many.
- The solver does **not** know which are bound. It also returns radiating modes. You discard them.
- In two dimensions the modes are not purely TE or TM. They are hybrid, which is why `te_fraction`
  is a fraction.

Questions and your answers: **not recoverable.**

## 3. F2 — The five libraries, and the window  *(rebuilt from the schematic and the summary)*

Figure: `p5_step3_F2.svg`.

- Five libraries, one job each: shapely (polygons), `mesh_from_OrderedDict` in femwell (drives gmsh),
  gmsh (makes triangles), meshio (format bridge), and scikit-fem (the FEM machinery). femwell's
  `maxwell.waveguide` then does the physics.
- The `OrderedDict` of shapes is ordered **innermost first, outermost last**: core, then clad.
  Reversed, the core is swallowed and the mesh tracker fails with `IndexError: list index out of
  range`, which does not say what is wrong. This was tested.
- What comes out is a `MeshTri1`, with `.p` and `.t`, subdomains `core` and `clad`, and a boundary
  `core___clad`.
- `resolution` is the target triangle size, `distance` is how far that size persists outward from
  the shape, and everything else falls back to `default_resolution_max`.
- **The window.** The field decays in the cladding as e^(−γx), with γ = k₀·√(n_eff² − n_clad²). A
  mode near cutoff has small γ, so it spreads far. That is exactly the TE₁ mode pass 1 is hunting.
- A window that is too small squeezes the mode and **raises** n_eff. The test is to enlarge the
  window and confirm n_eff stops moving.
- **The hidden decision.** The real stack has silicon 3 µm below the core. Stopping the window
  inside the oxide assumes no leakage into the substrate. On a 300 nm film that must be checked.

Sandbox check, for reference only (your run is the record). Width 1.0 µm, 1550 nm, TE₀:

| padding (x, y) in µm | TE₀ n_eff |
|---|---|
| 0.5, 0.5 | 1.584703 |
| 1.0, 1.0 | 1.575562 |
| 2.0, 2.0 | 1.575059 |
| 3.0, 2.0 | 1.575028 |
| 5.0, 4.0 | 1.575123 |

The direction is confirmed: a small window gives a higher index. The last two rows differ by about
10⁻⁴ although the larger window should be at least as converged. That is the mesh changing with the
window. It sets a noise floor of roughly 10⁻⁴ for any comparison across meshes, and it is why F5
holds the mesh fixed.

Questions and your answers: **not recoverable.**

## 4. F3 — Where the numbers live  *(rebuilt from the schematic and the summary)*

Figure: `p5_step3_F3.svg`.

- **P0** holds one value per triangle, constant inside it. The index step falls exactly on triangle
  edges. **P1** holds one value per vertex and is linear between them. A vertex on the boundary
  would need two values, so the step would be smeared.
- ε is a material property, so it belongs on P0. On our test mesh: 3944 triangles and 2011 vertices,
  so P0 has 3944 degrees of freedom and P1 has 2011.
- ε is **n²**, not n. This is an easy slip and nothing raises an error.
- The field is solved on a richer basis. ε is not the field.
- **The failure this chunk exists to prevent.** A region you never assigned keeps the value
  `basis.zeros()` gave it: ε = 0. Nothing raises. The solve succeeds and returns effective indices
  that mean nothing. So put `assert not (epsilon == 0).any()` immediately after the assignment, every
  time.

**Correction to the delivered `mode_solve.py`.** The comment in `solve()` says
`get_dofs(elements=...)` "returns a DofsView and assigns nothing". That did not reproduce in
scikit-fem 12.0.2. Both `basis0.get_dofs(elements="core")` and `mesh.subdomains["core"]` assigned
correctly, and femwell's own examples (the dispersion, GVD and fibre-overlap examples) use
`get_dofs(elements=...)` throughout. You are on 12.0.1, which I did not test. Treat that comment as
wrong. Keep the assertion, because it is what actually protects you.

Questions and your answers: **not recoverable.**

## 5. F4 — `compute_modes` and the `Modes` object

Figure: `p5_step3_F4.svg`.

Signature, as in the source:

    compute_modes(basis_epsilon_r, epsilon_r, wavelength, *, mu_r=1, num_modes=1, order=1,
                  metallic_boundaries=False, radius=inf, n_guess=None, solver='scipy')

| argument | what it is |
|---|---|
| `basis_epsilon_r` | the P0 basis from F3 |
| `epsilon_r` | the array you filled and asserted |
| `wavelength` | in µm, because the geometry is in µm |
| `num_modes` | how many eigenvalues to return |
| `order` | polynomial order of the **field** basis, built inside femwell. Not related to the ε basis. |
| `n_guess` | where in the spectrum to look. Internally the shift is k₀²·n_guess². |
| `radius` | infinity means straight. A finite value makes a bend (F6a). |
| `mu_r` | 1 for everything we build |
| `metallic_boundaries` | window edge condition |
| `solver` | leave at `'scipy'` |

What comes back is a `Modes` object, iterable and indexable. **Correction (C4):** the order is not
guaranteed to be descending n_eff; in the first run rows 4 and 5 came out swapped. `solve` therefore
sorts explicitly with `modes.sorted(key=lambda m: -np.real(m.n_eff))`. The order is never by
polarisation. Each `Mode` carries `n_eff` (complex), `te_fraction`, `tm_fraction`,
`calculate_effective_area()`, `calculate_propagation_loss()` and `plot()`.

`te_fraction`, from the source, is ∫|Eₓ|² divided by (∫|Eₓ|² + ∫|E_y|²). It is the fraction of
x-polarised field energy.

**Loss in n_eff.** n_eff is complex. The real part is the phase and the imaginary part is the loss.
With real ε everywhere the matrices are real and Im(n_eff) = 0 by construction, so a bend can report
zero loss until the model can absorb radiation. That is the PML of F6a.

**Correction to the F4 schematic.** `p5_step3_F4.svg` shows "bend with a PML: Im > 0, radiating".
The sign is wrong for femwell. In femwell a lossy mode has a **negative** imaginary part of n_eff.
The source's own formula is `calculate_propagation_loss(distance)` = −20/ln(10) · k₀ · Im(n_eff) ·
distance, which is positive in dB only when Im(n_eff) is negative, and the PML in its bend example
is added as −10j times a ramp. The size of the loss, α = 2·k₀·|Im(n_eff)|, was right.

Two further facts from femwell's `selecting_modes.py`: its own text says `n_guess` "can still give
the wrong mode", and a second selector exists, `modes.sorted(key=lambda m:
-m.calculate_power(elements="core").real)`, which picks the mode with the most power in a named
region.

### Questions and answers

**Q1.** *(Question wording not recoverable. Judging from the answer and the summary, it was about what `order` controls.)*
Your answer: "Order controls polynomial order of the field basis. The basis in F3 was for epsilon.
No change in effective index."

*Reference.* The first two sentences are right. "No change" is not: `order` 1 to 2 moved TE₀ at
1.0 µm from 1.575028 to 1.575239, a shift of about 2×10⁻⁴. It is best used as a convergence check.

**Q2.** *(Question wording not recoverable. Judging from the answer and the summary, it was about how to pick the fundamental TE mode out of the returned list.)*
Your answer: "The highest effective index is the fundamental mode. The fundamental TE mode also has
the minimum loss."

*Reference.* Loss cannot discriminate, because it is zero for every mode on a straight guide with
real ε. And "highest n_eff" holds only within a polarisation family, not across them. The tests, in
order: first bound (n_eff > n_clad), then polarisation (`te_fraction > 0.5`), then the highest n_eff
within the TE family is TE₀ and the next is TE₁. In our sandbox the second mode of the 300 nm strip
was TM₀, not TE₁, which is why the classification matters.

**Q3.** You will solve at several wavelengths and take a finite difference to get n_g. What must be
true about those solves for the derivative to be trustworthy?
Your answer: "They need to involve the same mode. The solutions should show a clear ascending or
descending trend."

*Reference.* "Same mode" is right, with the detail that the solver sorts by n_eff at every
wavelength, so index 0 is not guaranteed to be the same mode each time. Identify TE₀ with the Q2
tests on every solve. A clear trend is an expected result, not a condition: it is a sanity check, and
a smooth curve can still hide an offset. Three conditions were missing:
1. Identical mesh, window and `order` at every wavelength. Each shifts n_eff by a small systematic
   amount that is nearly the same at neighbouring wavelengths, so it cancels in the difference only
   if nothing changes between solves.
2. A step between two limits. A derivative amplifies noise: 10⁻⁵ in n_eff with a 10 nm step gives
   roughly 10⁻³ in n_g, and a 1 nm step is about ten times worse. A step that is too large biases
   the slope through curvature. Use a central difference.
3. Material dispersion rebuilt at each wavelength, by calling the two Sellmeier functions inside the
   loop.

---

## 6. F5 — Dispersion and the group index

Figure: `p5_step3_F5.svg`.

- n_eff sets the phase speed and so the position of each resonance. **n_g sets the speed of the
  energy and so the spacing**, and therefore the FSR.
- **n_g = n_eff − λ · (dn_eff/dλ).** The slope is negative, because a longer wavelength spreads
  further out of the nitride into the oxide, which has the lower index. So the second term is
  positive and **n_g is always larger than n_eff** for this guide. The units check: λ in µm and the
  slope per µm, so the product has no units.
- The slope has two sources, and both must be in the solve. **Material dispersion**: the index of
  nitride and of silica both fall with wavelength, and enter through the Sellmeier functions.
  **Geometric dispersion**: the mode spreads into the oxide as the wavelength grows, and enters
  through the solve itself. On a thin film the geometric part is large.
- Method: three solves at λ₀ − h, λ₀ and λ₀ + h, with ε rebuilt from the Sellmeier functions on the
  **same** mesh, then n_g = n_eff(λ₀) − λ₀ · (n₊ − n₋) / (2h).
- From n_g to the ring: FSR = c / (n_g · L) and L = 2πR, so **R = c / (2π · n_g · FSR)**. This n_g is
  for a straight guide. In a ring the mode is pushed outward, which shifts n_g a little, so the
  straight-guide radius is a first estimate to be corrected after pass 3.
- femwell's own `vary_wavelength.py` uses the same formula with the derivative taken from a
  degree-4 polynomial fit over 20 wavelengths from 1.2 to 1.9 µm. Both routes are valid. We compare
  them as a convergence check.
- femwell's `calculate_GVD.py` uses the same two Sellmeier fits as ours, on one fixed mesh, selects
  the TE mode by highest `te_fraction`, and does not check for a mode swap. We will check.

### Questions and answers

**Q1.** Why is dn_eff/dλ negative, and what does that say about n_g against n_eff?
Your answer: "The longer the wavelength, the smaller the effective index. Group index will always be
larger than the effective index."

*Reference.* Both claims are right. The missing part is the reason: a longer wavelength spreads the
mode further into the lower-index oxide, so the mode's average index falls.

**Q2.** Practice numbers: n_eff = 1.5020, 1.5000, 1.4980 at 1.54, 1.55, 1.56 µm. Compute n_g at
1.55 µm.
Your answer: "5 the slope with units n(1.56) - n(1.54)/ 0.02"

*Reference.* The method is right but it needs brackets, (n(1.56) − n(1.54)) / 0.02, and the number
was missing. Slope = (1.4980 − 1.5020) / 0.02 = **−0.2 per µm**. n_g = 1.5000 − 1.55 × (−0.2) =
**1.81**.

**Q3.** The n_g used to size the ring is 5% too high. What happens to the drawn radius and to the
real FSR? Does the filter–ring alignment survive?
Your answer: "FSR shrinks; radius remains same. Yes, it does. The effect of group index change does
not alter the geometry."

*Reference.* The radius is computed from n_g, so it changes: it is drawn about 5% too small. The
real guide has the lower true n_g, so the real FSR is about 5% **higher**, roughly 210 GHz instead of
200 GHz. The alignment survives, but for a different reason: ΔL = L_ring / 6 is a ratio of lengths,
and n_g cancels out of it. The filter period moves to about 1260 GHz together with the ring, and the
3-FSR pair spacing becomes about 630 GHz. An n_g error does not break the filter. It shifts the whole
comb in absolute frequency.

---

## 7. F6a — Bends, and the PML (pass 3)

Figure: `p5_step3_F6a.svg`.

- In a bend the outer side of the mode has farther to travel. At a small enough radius it would have
  to move faster than light can in the oxide, so the mode radiates.
- **How femwell models it.** The bend is mapped to a straight guide. In the source (lines 580–586 of
  `waveguide.py`), ε is multiplied by (1 + x/R) across the guide and divided by (1 + x/R) along
  the propagation direction. **x = 0 must lie on the guide centre line** and **positive x is the
  outer side**, which gets the higher index. femwell's example describes this as an "effective
  epsilon approximation".
- **The PML.** The radiated light must be absorbed or it reflects off the window edge. The example
  adds an imaginary part to ε on the outer side only, starting at a distance x₀ and rising
  quadratically: −10j · max(0, x − x₀)². This requires complex ε and a basis that can hold a smooth
  ramp. The example uses `ElementDG(ElementTriP1())`, which is linear in each triangle and allowed
  to jump between them, so material steps stay sharp. Complex dtype alone is not the issue: the
  `vary_wavelength.py` example runs complex ε on a plain P0 basis.
- **Reading the loss.** Loss shows as a **negative** Im(n_eff). dB = −20/ln(10) · k₀ · Im(n_eff) ·
  distance, with distance = R·π/2 for a 90° bend and 2πR for a ring round trip.
- **Sweeping.** Solve the straight guide first. Then step the radius from large to small, passing
  each previous n_eff as `n_guess`. Confirm every time that the mode is still TE₀.
- **Trust test.** The example's PML strength, thickness and offset are tuned for a 220 nm silicon
  wire. Vary the strength, the thickness and the window. If the loss moves, the PML is setting the
  number.
- **Cautions about femwell's own example.** Its plotted 90° transmission multiplies by `radius`,
  which is the leftover value from the last pass of the loop (5 µm), not the radius array. Do not
  copy it. Use the loss formula above.
- The ring radius is set by the FSR, so it will be large and I expect bend loss there to be small.
  That is a result to measure, not to assume. The pass also gives the smallest safe radius for the
  AMZI arms and the mesh routing.

### Questions and answers

**Q1.** Which side does the PML go on, and why not both or the inner side?
Your answer: "PML goes on the outer side. Light tends to get pushed out of a waveguide bend on the
outer side. So, an absorbing boundary condition is required on that side."

*Reference.* Correct. In femwell's transformed picture the outer side has the higher index, so the
light leaves toward positive x. Nothing leaves toward the inner side. A PML there would absorb
nothing real and would risk eating the tail of the guided mode.

**Q2.** Our straight solves used real ε on a P0 basis. Name two things that must change for a bend
solve.
Your answer: "Epsilon needs to be complex and of P1 order."

*Reference.* Right on both: ε complex, and a basis that can hold a smooth ramp (DG P1 in the
example). Two more, not required by the question: pass `radius=R`, which defaults to infinity, and
extend the window past the PML on the outer side.

**Q3.** Practice numbers: Im(n_eff) = −1×10⁻⁵ at 1.55 µm. Loss in dB over 100 µm?
Your answer: "I don't have a calculator. k_0 = 2*pi/lambda_0. Loss per um is 2k_0Im(n_eff)"

*Reference.* k₀ = 2π / 1.55 ≈ 4.05 µm⁻¹. 2·k₀·|Im| = 8.1×10⁻⁵ per µm, which is a power loss in
natural units. Multiply by 4.343 to get dB: about 3.5×10⁻⁴ dB per µm, so **0.035 dB** over 100 µm.
femwell's formula gives the same in one step: 8.686 · k₀ · |Im| · distance.

---

## 8. F6b — From an escape-efficiency target to a coupling gap (pass 4)

Figure: `p5_step3_F6b.svg`.

1. **Turn η into a coupling fraction.** κ² is the fraction of power that crosses from the bus into
   the ring in one pass. For small κ² and small αL, η = κ² / (κ² + αL), so
   **κ² = η / (1 − η) · αL**. At η = 0.75 this is κ² = 3·αL. α is the power loss per length and L
   is the ring length. CORNERSTONE's target of under 0.6 dB/cm for a straight TE guide is a limit,
   not a measured ring loss, so the κ² we need is a range, not one number.
2. **Supermodes.** Two identical guides side by side, with the gap measured edge to edge, have an
   even mode (same sign in both, index n_e) and an odd mode (opposite sign, index n_o). With
   Δn = n_e − n_o, complete transfer needs the length **L_x = λ / (2Δn)**, and the fraction coupled
   after a length L is **κ² = sin²(π·L / 2L_x)**. femwell's coupled-mode example prints the same
   L_x as π / (k₀·Δn).
3. **Picking the modes.** Ask for four, because TM modes interleave. Apply the F4 tests: bound, then
   `te_fraction > 0.5`, then the top two in that family. The higher is the even mode.
4. **Gap dependence.** The overlap is the evanescent tail, so Δn should fall roughly exponentially
   with the gap. That is an expectation to be tested by sweeping the gap and tabulating Δn(g).
5. **The length L_c is not fixed.** The supermode result is for a straight pair. A ring is curved and
   coupling continues along the curve. Whether the coupler is a straight section or a bend is a
   layout choice not yet made. The straight-pair model is recorded as an approximation.
6. **Checks.** The rules table gives a minimum gap of 250 nm on the waveguide layer. How CORNERSTONE's
   5 µm trench processing treats a gap that small has not been worked out and must be read from the
   PDF at Step 4. Δn must be converged against mesh and window. Record how far κ² moves for a small
   gap error.
7. **Why Δn is delicate.** It is a difference of two nearly equal numbers, so it amplifies numerical
   noise, as the n_g derivative did. femwell's own coupled-mode example carries the authors'
   warning: "under construction, results are not yet all correct". We use only `compute_modes` on
   the two-guide cross-section and the textbook formula.

### Questions and answers

**Q1.** With η = 0.75 and αL = 0.01, what κ² is required?
Your answer: "0.03"

*Reference.* Correct: 3 × 0.01.

**Q2.** Why does Δn fall as the gap grows, and why is it more delicate to compute than n_eff? Name
two protections.
Your answer: "Δn falls as the gap grows because the overlap between the two guides is the evanescent
tail, which dies off roughly exponentially. It is more difficult to compute than n_eff itself because
Δn is a difference of two nearly equal numbers, so it amplifies numerical noise. Protection 1: Δn
must be converged against mesh resolution and window size. Protection 2: Record how far κ² moves for
a small gap error"

*Reference.* The reasoning and protection 1 are right. Protection 2 is a different kind of check: it
tests sensitivity to fabrication error, not numerical noise. The second protection meant was to solve
both modes in the same run, on the same mesh, so a common offset shifts n_e and n_o equally and
cancels in the difference. A fine mesh in the gap region also helps.

**Q3.** Δn = 2.0×10⁻³ at 1.55 µm. Give L_x, and write κ² for a 100 µm length with the angle in
radians.
Your answer: "L_x = λ / (2Δn) = 387.5 um; κ² = sin²(πL / 200);"

*Reference.* L_x is correct. The expression put the interaction length where L_x belongs. The
denominator is 2L_x = 775 µm, so the angle is π · 100 / 775 ≈ **0.405 rad** and κ² ≈ sin²(0.405) ≈
**0.155**, using sin x ≈ x − x³/6. A self-check: at L = L_x the angle must be π/2 and κ² must be 1.
With the denominator 200, L = 100 µm already gives π/2, which contradicts L_x = 387.5 µm.

---

## 9. F6c — The facet: matching the tip to a fibre mode (pass 5)

Figure: `p5_step3_F6c.svg`.

- **Method, as femwell does it.** Solve the tip cross-section with `compute_modes`, a plain solve with
  no PML. Build a Gaussian "fibre mode" on the same mesh with radius MFD/2, so the field falls to
  1/e at that radius. Compute the overlap integral.
- **Setup.** The tip is centred at (0, 0), with a large oxide surround (15 µm all round in the
  example). A tip mode is weakly guided and spread out, so the window must be large. The example's
  own test is that the field has died at the window edge.
- **The fibre Gaussian works only at the facet plane, z = 0.** The code warns that propagation to
  z ≠ 0 "seems not to be working right". The result is therefore mode-mismatch loss only: no air gap,
  angle or reflection.
- **Three traps in the helper** (`femwell/fiber.py`):
  1. `overlap()` returns a normalised **amplitude**, |∫E_i E_j*| / (‖E_i‖ ‖E_j‖), between 0 and 1.
     The example's axis calls it "efficiency". Power is its square, and loss is −10·log₁₀ of that.
  2. The example passes the **y** component, because its tip (200 × 300 nm) is taller than wide, so
     its mode is y-polarised. A TE mode of ours is wider than tall and is x-polarised.
  3. `overlap()` normalises by the one component you pass, so power in the other component is
     ignored. A near-square tip gives a hybrid mode with `te_fraction` below 1, and the helper then
     overstates the result. A good estimate is **power ≈ c² × te_fraction**.
- **What the calculation does not know.** The fibre is a declared input. As far as I know a
  standard single-mode fibre has an MFD of about 10 µm at 1550 nm, and smaller-MFD fibres exist.
  No source is in hand for the fibre this chip would use. We sweep the MFD and record the choice
  in L5.
- The rules limit the tip: 250 nm minimum with a 20 µm length limit, or 350 nm with no limit. Tip
  width is not a free variable.
- The example's surround is oxide on all sides. Ours has 3 µm of oxide under the guide and silicon
  beneath. A 10 µm spot cannot fit in 3 µm, and the model ignores that loss. Whether the substrate
  also affects the tip mode itself is a check, not an assumption.

### Questions and answers

**Q1.** `overlap()` returns 0.5. What is the power efficiency and the loss in dB?
Your answer: "Power efficiency is 0.25; loss -10log(0.25) =6.0206"

*Reference.* Correct. Using the amplitude as if it were power would have given 3 dB, half the real
loss.

**Q2.** The helper returns 0.70 using the x component only, and `te_fraction` is 0.80. What is the
power efficiency, and why does `te_fraction` enter?
Your answer: "Power efficiency is 0.49*0.8. A near square tip makes a hybrid mode, with te fraction
below 1."

*Reference.* 0.49 × 0.8 = **0.392**, about 4.1 dB. Without the step you would report 0.49, about
3.1 dB, which is too good. `te_fraction` enters because the helper normalises by the x component
alone. A hybrid mode carries part of its energy in y. The fibre field is x-polarised, so that part
cannot couple, yet it is real power in the mode and it is lost.

**Q3.** Why can the overlap calculation not tell us which fibre the chip should use? Name two effects
a real facet adds.
Your answer: "Don't know enough to formulate an answer"

*Reference.* The overlap reports how well the tip mode matches a Gaussian of whatever MFD we feed
it, so the fibre is an input, not a result. Effects a real facet adds that the number leaves out:
reflection at the facet and any air or index-matching gap; misalignment in position or angle; facet
roughness or polish quality; clipping of a large spot by the silicon under the 3 µm oxide.

---

## 10. Status after the passes (written after C10)

All five passes were run as C1–C10 in `src/mode_solve.py`. The results and the values taken into Step 4
are in `P5_Step3_design_values.md`.

- Pass 1, width and cutoff: corrected by C6. The second-TE bracket is 1.20–1.25 µm, not the 1.25–1.30 µm
  of the first run, because the default window was too small near cutoff.
- Convergence (C6): window, mesh and element order move TE0 by at most about 2e-4. Order 2 is the
  largest single effect.
- n_eff, n_g and the ring radius (C7): the n_g error is not smaller than the n_eff error. Only the part
  of the error common to all three wavelengths cancels.
- Bend (C8): a PML too close to the guide eats the mode's own tail and gives a spurious loss in a
  straight guide. Radii of 80 µm and above give upper bounds only. Between 30 and 60 µm the loss is
  good to a factor of 2 to 10.
- Coupling gap (C9): Δn is stable to 0.4% against window, mesh and order, and moves 3% for 10 nm of gap.
- Facet (C10): a square tip (width equal to the 300 nm film) gives degenerate TE and TM and is skipped.
  The 0.25 µm tip is window-limited.
- The 250 nm gap and the 5 µm trench: read from the CORNERSTONE guidelines. Every drawn waveguide has a
  5 µm trench grown around it, so the space between two close guides is simply etched, and the nitride
  film remains beyond 5 µm from the nearest guide edge. The solves above do not include that sheet.

Decisions that closed items from the earlier list:

- The CORNERSTONE nitride index file (the CSV) was compared in a sandbox run only, as a bound. The
  Luke fit stays by decision. The CSV disagrees with Figure 3 of the guidelines; this is unresolved.
- Not done, by decision: the three-point against polynomial-fit derivative comparison, and the ±15 nm
  film-thickness sensitivity.
- Still to do: correct the F4 schematic's sign for Im(n_eff) when it is next edited.
