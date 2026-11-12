# P5 — Step 3 — L5: Substitutions and declared choices, and the Step 3 summary

Figure: `p5_step3_L5.svg`.

**Status of this file.** The substitution table below was written **before** any of the five mode-solve
passes was run. Several entries are expectations, not findings. Treat it as a draft. When the passes
are run, it is gone through again: measured values go in, entries the checks clear come out, and any
new substitution the run turns up is added. Until then nothing in it should be quoted as a result.

---

## 1. Two kinds of "not from a source"

Both are things that did not come from a paper or from the platform rules. They are recorded
differently, so they are kept apart.

- A **substitution** is something the real design needs and we cannot obtain, replaced by a stand-in
  whose error we do not know.
- A **declared choice** is something we set by decision. There is nothing in it to be wrong about,
  only consequences to accept.

**The sorting test.** Suppose someone proves the entry wrong. If the chip is then **wrong**, it is a
substitution. If the chip is then only **different from what we meant**, it is a declared choice.

The same item can split. The Gaussian fibre model is a substitution. The MFD number we put into it
is a declared choice.

## 2. Substitutions

The third column says how each one is to be checked or bounded. These are the **plan**, not work
already done.

| # | What stands in | What could be wrong | Planned check or bound |
|---|---|---|---|
| 1 | Our film is 300 nm. Every paper used 800 nm. | No literature number transfers. The ring is bigger, the bends larger and the squeezer weaker. | Structural, not removable. Recorded as the headline limit. |
| 2 | Si₃N₄ index from the Luke 2015 Sellmeier fit. | CORNERSTONE's own measured table may differ. | Swap in their table (design guidelines §6, Fig. 3) and re-run every pass. |
| 3 | One fused-silica fit for all oxides. | The real BOX and cladding oxides may differ slightly. | Sensitivity test of n_eff and n_g to a small change in the oxide index. |
| 4 | No silicon substrate in the solve window. | A weakly guided mode might leak into it. | Add the silicon below the 3 µm oxide and compare n_eff. |
| 5 | Bends use femwell's effective-ε model, with our own PML. | The docs call the model an approximation. The PML might set the answer. | Vary PML strength, thickness and window. Loss must not move. |
| 6 | Coupler: a straight-pair model for a curved ring. | The effective coupling length is not exact. | Recorded as an approximation, with κ² sensitivity to gap error. |
| 7 | Fibre: a Gaussian at the facet. | No gap, angle, reflection or substrate clipping. | Sweep the MFD. Record what the number leaves out. |
| 8 | Ring loss: the 0.6 dB/cm target as stand-in. | It is a limit, not a measured ring loss. | Report the κ² required over a range of α, not one value. |
| 9 | No heater or thermo-optic model. | Tuning efficiency is not computed here. | Not computed. Stated as out of scope. |
| 10 | No nonlinear (SFWM) performance. | We make a layout reproduction, not a performance copy. | Not computed. No performance claim is made. |

**Entry 1 is the one that explains "worse".** A thinner core holds the mode less tightly, so the mode
area is larger and the nonlinear strength smaller. That makes a weaker squeezer. It also means a bigger
ring and larger bends. The thickness is set by the platform, and CORNERSTONE offers 300 nm only.
Layout controls width, gap and radius, not thickness or the material's nonlinearity. Entries 8 and 9
are gaps in what we know, not physical disadvantages. Entry 10 means we make no performance claim at
all, so we cannot say the chip is better or worse.

## 3. Declared choices

Each has a reason, and a consequence we accept.

| choice | reason | consequence accepted |
|---|---|---|
| Four spatial modes | architecture reference, Role A | six MZIs, twelve mesh phases |
| m = 3 | the architecture reference states it, and m is platform-agnostic | pair spacing 600 GHz, so the filter is built for that spacing |
| Ring FSR 200 GHz | the architecture reference, and 2 × the 100 GHz grid | the ring length follows from n_g |
| Filter period 1200 GHz, ΔL = L_ring / 6 | derived from m and the FSR; n_g cancels | ΔL scales with the ring length |
| Over-coupled, η ≈ 0.75 | agreed by four sources, and dimensionless | the gap is computed to deliver it |
| TE polarisation, C-band near 1550 nm | the platform's stated operating condition | all solves are TE at that wavelength |
| CORNERSTONE 300 nm SiN | open published rules (Role D) | substitution 1 follows from it |
| Fibre MFD value | declared once chosen | the facet number depends on it |
| Waveguide width, backed off from the cutoff | chosen at pass 1 | width sets n_g and so the ring size |
| Filter stage count S | still open | decided in the build |

## 4. Condensed Step 3 summary

- **Sources.** Four roles, four picks. Role A: Arrazola et al., *Nature* 591, 54 (2021), the
  architecture. Role B: Borghi et al., *npj Quantum Information* 11, 135 (2025), the squeezer. Role C:
  Piekarek et al., *Opt. Lett.* 42, 815 (2017), the filter. Role D: CORNERSTONE Silicon Nitride
  MPW 9 design guidelines, the platform.
- **Quarantined.** Borghi's FSR and perimeter, which disagree with Arrazola on n_g. Piekarek's
  ring and filter numbers, which do not quite close (5.3%) and are recorded, not adopted. Two
  preprints, held as corroboration only.
- **Fixed in L3.** m = 3, ring FSR 200 GHz, filter period 1200 GHz, ΔL = L_ring / 6. The ring radius
  is not fixed, because it needs n_g.
- **Femwell passes.** Specified and not yet run: single-TE width, n_eff and n_g, bend loss, coupling
  gap, tip against a fibre mode. See `P5_Step3_notes_L4.md`.
- **Still to do before Step 4.** The coding, the CORNERSTONE index-table swap, the convergence checks,
  and the Step 2 notes amendment.

---

## THE QUESTIONS

**Q1.** Sort these five into substitution or declared choice, using the test: the Luke Sellmeier fit,
m = 3, the straight-pair coupler model, the ring FSR of 200 GHz, and the 0.6 dB/cm loss figure.

> Declared choices: m=3, ing FSR 200 GHz. The rest are substitutions.

*Reference.* All five correct. If either declared choice were disputed, the chip would be different
from what we meant, not wrong. The Luke fit stands in for CORNERSTONE's measured index, the
straight-pair model for the curved ring coupler, and the 0.6 dB/cm figure for a ring loss we have not
measured. Each of those three could make the chip wrong if the stand-in is off.

**Q2.** Why does a substitution need a check or a stated size of risk, while a declared choice only
needs a reason?

> A substitution might render the whole chip wrong; that is, it's very different from what the chip
> was supposed to accomplish. That's why it needs a stated size of risk. On the other side, a declared
> choice could render the chip different only. So, we just need to justify the choice.

*Reference.* Correct. One addition: the reason for a declared choice should also name the consequence
we accept. For example, choosing m = 3 means a 600 GHz pair spacing, so the filter has to be built for
that spacing.

**Q3.** A reviewer says our chip must perform worse than Xanadu's. Which entries explain that, and why
can layout alone not fix it?

> Entries 8, 9, and 10. These are beyond the scope of the layout.

*Reference.* Partly right. Entry 10 is true: we make no performance claim, so we cannot say better or
worse. Entries 8 and 9 are gaps in our knowledge, not physical disadvantages. The entry that explains
"worse" is **entry 1**: the film is 300 nm against 800 nm, so the mode area is larger and the
nonlinear strength smaller, which gives a weaker squeezer, a bigger ring and larger bends. Layout
cannot fix it because the thickness is set by the platform, and CORNERSTONE offers 300 nm only. Layout
controls width, gap and radius. The honest reply is that the chip is an architectural reproduction on
an available open platform, not a performance-equivalent copy.
