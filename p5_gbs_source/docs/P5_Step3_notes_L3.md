# P5 — Step 3 — L3: Architecture, then arithmetic

Figure: `p5_step3_L3.svg` — **redrawn by Claude from the counts stated in Arrazola et al. 2021.
It is not the paper's own figure.**

A retrieval limit, recorded plainly: Claude could not put the paper's own figure on screen.
The sandbox has no network route to arxiv.org, and the web-fetch tool returns pages as text
rather than images. Mishuk supplied the PDFs for the other three sources; the architecture
paper's figure was not on screen when this chunk was written.

---

## 1. What this chunk is for

Step 2 established what the chip has to do. L1 and L2 established which papers we may take
numbers from. This chunk does two things with that.

First, it counts the elements in the architecture reference and compares them against what the
theory predicted. Second, it checks each paper's numbers against each other before any of them
is adopted.

One number gets fixed at the end: the integer m.

## 2. The element counts

| element | what Arrazola et al. state |
|---|---|
| spatial modes | 4 |
| ring squeezers | 4 |
| AMZI pump filters | one per channel |
| mesh MZIs | six, described as "six SU(2) transformations" |
| mesh phase shifters | not stated |
| input phase shifters | three, on modes 0, 1 and 2; mode 3 has none |
| output phase column | none |
| MMIs in the pump tree | not stated; a binary 1→4 tree needs three |
| waveguide crossings | not stated anywhere |

Most of this matches Step 2 exactly. T5 predicted six MZIs from N(N−1)/2 at N = 4, and the
paper has six. T5 argued the output phase column can be dropped, and the paper has none.

## 3. The one disagreement with Step 2 — and T6 was wrong

T6 said the chip needs four input phase shifters, and that they supply the parameters the mesh
is missing. The paper has three. Following that difference shows the reasoning in T6 was
wrong, even though its mechanism was right.

The paper explains its own count: the SU(4) transformation "has three extra free parameters
that correspond to irrelevant output phases."

Read carefully, that says: SU(4) has fifteen parameters, the mesh supplies twelve, and the
three missing ones are output phases — which a photon counter cannot see. **So the twelve mesh
phases are already as complete as the measurement allows.** Nothing needs adding to finish the
unitary.

The three input shifters therefore do something else. They set the **relative phases of the
four squeezers**. From T5, the GBS matrix transforms as A → U C Uᵀ with the squeezing
parameters on the diagonal of C. An input phase does not change U; it changes C, turning
tanh r into tanh r · e^{2iφ}. That is a separate, observable physical quantity.

And the count of three explains itself: four squeezers have four phases, one of which is
global and undetectable, leaving three independent relative phases. Mode 3 is the reference,
which is why it is left bare.

**Correction to be carried into the Step 2 notes:** T6's mechanism (D C D = diag(tanh r·e^{2iφ}))
is correct. Its interpretation — that the input bank completes U(4) — is not. The input bank
programs the squeezers, not the unitary.

## 4. The architecture paper checked against itself

L1 requires that a paper's numbers be checked against each other before any is adopted.
Arrazola gives enough quantities to do this four ways.

| check | computed | stated | verdict |
|---|---|---|---|
| n_g from radius and FSR | R = 113 µm → L = 710.0 µm; with 200 GHz → **n_g = 2.111** | — | plausible for 1.5 × 0.8 µm SiN |
| Q from linewidth | ν = c/1554.9 nm = 192.81 THz; /275 MHz = **7.01 × 10⁵** | ≈7 × 10⁵ | agrees |
| finesse, two ways | FSR/δν = **727**; Q·FSR/ν = **726** | — | agrees |
| pair detuning | 3 × 200 GHz = **600 GHz** | "approximately 600 GHz" | agrees |

A further consistency note, not independent: escape efficiency 0.75 with Q_L = 7 × 10⁵ implies
Q_c = 9.3 × 10⁵ and Q_i = 2.8 × 10⁶, both ordinary for this foundry's nitride.

**Nothing in the paper contradicts anything else in it.** That is a property the L2 scoring
table could not measure.

## 5. The other papers checked

### Borghi passes, and illustrates T1 on published data

Pump at 1544.53 nm = 194.100 THz. Stated signal 193.3 THz, idler 194.9 THz. Both are
**800 GHz** from the pump: exactly symmetric in frequency.

In wavelength it is not symmetric. Signal is 6.37 nm above the pump, idler 6.35 nm below. This
is T1's asymmetry appearing in a published table. T1's closed form, 1/λ_i = 2/λ_p − 1/λ_s,
gives 1538.22 nm against the paper's 1538.18 nm — agreement to 0.04 nm, which is rounding.

With FSR ≈ 200 GHz and detuning 800 GHz, **Borghi runs at m = 4.**

### Piekarek does not quite close, and the ratio check is what shows it

| route | numbers | implied n_g |
|---|---|---|
| source ring | FSR 400 GHz, cavity length ≈180 µm | 4.164 — right for a silicon wire |
| filter | ΔL ≈ 95 µm, period 800 GHz | 3.945 |

The two disagree by 5.3%.

The cleaner view is T4's ratio, which contains no group index at all: L_ring/ΔL should equal
2m, and since this paper runs at m = 1, it should equal 2. Instead 180/95 = **1.895**. If n_g
really is 4.164, the arm difference giving an 800 GHz period is 90.0 µm, not 95.

Both figures are quoted with "≈" in the paper, so this is most likely rounding in the text
rather than a design error. We need neither value — the paper is SOI and we are on nitride —
so it is **recorded, not adopted**.

It is a clean demonstration of T4's point: neither number looks wrong alone, and only the ratio
reveals the problem.

## 6. What L3 fixes

Four quantities. None of them contains a group index, which is why L3 can fix them and L4
cannot change them.

| quantity | value | source |
|---|---|---|
| **m** | **3** | Role A, stated and self-consistent |
| **ring FSR** | **200 GHz** | Role A; the paper notes it is 2 × the 100 GHz DWDM grid |
| **filter period** | **2m · FSR_ring = 1200 GHz** | derived, T4 alignment condition |
| **arm difference** | **ΔL = L_ring / 6** | derived, T4 with j = 0 |

**m is a choice, not a constant.** The four retrieved sources use m = 3, 4, 1 and 1. There is
no correct value to discover. We take the architecture reference's value because the frequency
plan is the thing that reference has standing over.

**Why m may be taken from Role A when a coupling gap may not be taken from Role B.** m is an
integer counting resonances. It carries no length and no material, so it is platform-agnostic:
three FSRs away is three FSRs away whether the film is 300 nm or 800 nm. A coupling gap is a
dimension, tied to how far the mode spreads on a particular film. Inside Role B the split is
between the *target* — over-coupled, escape efficiency ≈ 0.75, dimensionless, which we keep —
and the *geometry* that achieves it, which we must compute ourselves.

## 7. What L3 deliberately does not fix

The ring radius. It needs R = c / (2π · n_g · FSR), and we do not yet have n_g.

Every source we read used an 800 nm nitride film. Ours is 300 nm. A thinner core holds the
mode less tightly, so the group index differs, and so does the radius that gives 200 GHz. That
is L4's first job, and the die budget depends on the answer.

### Why 300 nm, given that the literature uses 800 nm

CORNERSTONE's silicon nitride process is 300 nm ± 15 nm, with no 800 nm option. Three reasons
that platform was chosen, in order of weight:

1. **L1's Role D gate was openly published design rules.** CORNERSTONE publishes a full
   design-rules PDF. The chips in Arrazola, Vaidya and Lei were made at Ligentec, whose design
   rules were not retrieved and whose public availability is unknown. Once CORNERSTONE met the
   gate, no alternatives were evaluated. Reopening the platform is a Role D decision.
2. **The project brief already names it**, and P6 is defined as porting P4 to `cspdk.sin300`.
3. An open MPW with published rules suits an architectural reproduction better than a foundry
   whose rules we would be guessing.

**What the thinner film costs**, to be recorded in L5's substitution table:

- lower group index → larger ring for the same FSR → more area
- larger minimum bend radius, since a loosely held mode radiates more easily → more area
- larger effective mode area → smaller nonlinear parameter → **a genuinely worse squeezer than
  an 800 nm film**, which is very likely why every GBS source chip in the literature uses the
  thicker film

None of this prevents the layout. It does mean the result is an architectural reproduction on
an available open platform, not a performance-equivalent copy.

---

## THE QUESTIONS

**Q1.** What is m for the architecture reference, and which sentence fixes it? Why may we take
m from Role A when we could not take a coupling gap from Role B?

> m = 3, the paper says the signal and idler sit three ring FSRs from the pump, "approximately
> 600 GHz". We are allowed to take m from Role A, as it is consistent with other stated
> physical parameters, and platform agnostic. We couldn't take the coupling gap from Role B
> because it doesn't mention the coupling regime, and it's also platform-specific.

*Reference.* m and the quote correct. "Platform agnostic" is the key reason and the right one.

One clause to fix: Role B **does** state the coupling regime — Borghi says over-coupled with
escape efficiency ≈ 0.75 — and that is exactly the part we keep, because it is dimensionless.
What does not transfer is the gap itself, for the second reason given: it is a dimension tied
to how far the mode spreads on that film.

**Q2.** With ring FSR 200 GHz and m = 3, give the filter period and the arm difference as a
fraction of the ring circumference. Then suppose L4 returns n_g = 1.75: give the circumference
and radius, and compare with the paper's 710 µm.

> Filter period = 2*3*200 GHz = 1200 GHz. The arm difference L_ring/6 (m=3, j=0). 857.14 um;
> the ring is bigger.

*Reference.* Filter period and arm difference correct. Circumference is **856.55 µm**, not
857.14 — the difference is c = 3 × 10⁸ again.

Radius not given, and it is the number the floorplan needs: 856.55 / 2π = **136.3 µm**.

Against the paper: 710.0 µm round, radius 113 µm, versus 856.55 µm round, radius 136.3 µm —
**21% larger in both**, for the same 200 GHz FSR. That is the thinner film showing up as area.

Two consequences to carry forward: a 136 µm radius ring is about 273 µm across and there are
four of them; and the arm difference becomes 856.55/6 = **142.8 µm**, which has to be folded
into the AMZI somewhere. Both move if n_g comes out differently.

**Q3.** CORNERSTONE publishes a measured refractive index curve for its nitride. Is that enough
to give us the group index? If not, what else must L4 do?

> I don't know if the curve is specific to a particular geometry or if it just considers bulk
> nitride. In the latter case, we do need the geometry of the waveguides from L4.

*Reference.* Right instinct, and it is the second case: the curve is the bulk material index of
the LPCVD film, n(λ). It says nothing about any waveguide.

What we need is the group index **of the mode**:

    n_g = n_eff − λ · (dn_eff/dλ)

built from n_eff, which depends on the geometry — width, the 300 nm thickness, and the
surrounding oxide. The material curve is an *input* to that calculation, not a substitute for
it. At each wavelength the cross-section is built using CORNERSTONE's measured nitride index
and a dispersion model for the silica cladding; the mode is solved; and n_eff is differentiated
numerically over a range around 1550 nm.

Two kinds of dispersion are in play and both must be present. The material contributes through
the curve. The geometry contributes its own, because the fraction of the mode sitting in the
core changes with wavelength — and on a thin film that second contribution is large. This is
exactly why n_g cannot be read off a material curve.

A practical warning for L4: because n_g involves a derivative, a small error in n_eff can
produce a much larger error in its slope and therefore in n_g. The solve must run over a
wavelength range with material dispersion included, never pinned at a single index value.

And nothing can be solved until a waveguide width is chosen, so that is where L4 starts.
