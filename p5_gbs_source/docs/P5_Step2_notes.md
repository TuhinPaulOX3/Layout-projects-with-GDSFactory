# P5 — Step 2: Theory

Xanadu X8-style GBS source chip, N = 4 spatial modes.
Seven chunks, each gated on three questions. Schematics: `p5_step2_T1.svg` … `p5_step2_T7.svg`.

Deliberately NOT fixed in Step 2: the filter stage count S, and the integer m.
Both wait on Step 3 and on the reject-port arithmetic at Step 4.

**Amendments made after Step 3** (each is also marked *Amended* where it occurs):

1. T6: the input phase bank does not complete U(4). It sets the squeezers' relative phases, and there
   are three independent ones, not four.
2. The counts that follow: phases = 19 + 4S and terminals = 38 + 8S (was 20 + 4S and 40 + 8S). For
   S = 2: 27 phases, 54 terminals, 28 pads.
3. T3: the hafnian becomes the permanent of C on this chip, because A is bipartite.

---

# PART I — THEORY

## T1 — The chip as a block diagram, and SFWM in a χ⁽³⁾ waveguide

Schematic: `p5_step2_T1.svg`

**Architecture, west to east:** pump edge coupler → pump splitter tree (1→4, path-length
matched) → four ring squeezers → four AMZI pump filters (with reject ports) → input phase
bank → Clements mesh, N = 4 → four output facets. Heaters fan out to pad frames north and
south. Detection is off-chip: wavelength demultiplex, then SNSPDs in a cryostat.

**The nonlinearity we are allowed to use.** Silicon nitride is amorphous, so χ⁽²⁾ vanishes by
symmetry. Parametric down-conversion is unavailable without changing material. The lowest
available nonlinearity is χ⁽³⁾, and the pair-generation process it supports is spontaneous
four-wave mixing: two pump photons are annihilated, one signal and one idler photon created.

Two governing conditions:

- **Energy:** 2ω_p = ω_s + ω_i. The pair is symmetric about the pump *in frequency*. Since
  λ = c/ν, that is not symmetric in wavelength.
- **Phase matching:** 2k_p = k_s + k_i, plus a small nonlinear correction. A straight
  waveguide must engineer dispersion to satisfy this over a band. A ring does not: only its
  own resonances exist inside it, so the comb does the selecting.

**Why this makes rejection the hard problem.** In χ⁽²⁾ down-conversion the pump is at roughly
half the pair wavelength (775 nm vs 1550 nm) and an edge filter removes it. In degenerate-pump
SFWM the pump sits *between* signal and idler, a few FSRs away — a few nanometres. No
broadband filter separates them. Rejection must be narrowband and on-chip, next to the source.
That single consequence is why the chip has a filter block at all.

**Why SiN rather than silicon.**

- Silicon's bandgap is ~1.1 eV, so two 1550 nm photons can be absorbed together. Two-photon
  absorption scales with the square of intensity — exactly where a pump-driven source works —
  and the free carriers it generates absorb further and add noise.
- SiN's bandgap is ~5 eV: TPA at 1550 nm is negligible, and the pump can be driven hard.
- Loss is the direct enemy of squeezing; every photon lost from a pair turns a two-mode
  squeezed state into noise. SiN reaches losses an order of magnitude below silicon's.
- The price: SiN's n₂ is roughly ten times smaller. The architecture buys that back with a
  resonator rather than with power or length.

## T2 — The ring resonator

Schematic: `p5_step2_T2.svg`

**Resonance and the two indices.** Light returns in phase when the round-trip phase is a whole
number of cycles, β·L = 2πm with β = 2πn_eff/λ.

- **n_eff decides where a resonance sits** in absolute frequency: n_eff·L = mλ.
- **n_g decides the spacing:** **FSR = c / (n_g·L)**.

They fail differently, and this asymmetry justifies the whole mode solve:

| wrong parameter | consequence | recoverable? |
|---|---|---|
| n_eff | every resonance shifts together | yes — that is what the ring heater is for |
| n_g | the *spacing* is wrong, so the radius computed from a target FSR is wrong, and the filter aligned to that FSR is wrong in the same direction | no, and no geometric check can see it |

Design equations: **L = c / (n_g · FSR)**, and **R = L / 2π**.

**Why a ring, two services from one structure.**

1. *It enhances the pump.* On resonance the circulating field builds up roughly in proportion
   to the finesse F = FSR/δν. FWM consumes two pump photons, so the pair rate goes as the
   square of the intracavity intensity, and signal and idler are themselves emitted into
   resonances. The net scaling with Q is steep — often quoted as Q³ for the triply-resonant
   case; treat that exponent as a mechanism, not a verified number.
2. *It selects the pair.* Only comb frequencies exist inside, so the detuning is quantised to
   m × FSR. Phase matching is then automatic to within a linewidth. *Nearly* automatic:
   dispersion makes the FSR drift slowly with frequency, so at large m the comb walks away
   from perfect symmetry. That drift caps how far out the pair can be placed.

**The gap, and why a source is over-coupled.** The bus–ring gap sets κ exponentially. Compare
κ² with the round-trip loss:

| regime | condition | behaviour |
|---|---|---|
| under-coupled | κ² < loss | photons more likely absorbed than escaping |
| critically coupled | κ² = loss | on-resonance transmission → 0; the textbook case |
| over-coupled | κ² > loss | photons leave quickly |

A **source wants over-coupling**, not critical coupling. The figure of merit is escape
efficiency η = Q_L/Q_c = Q_i/(Q_i + Q_c) — the fraction of generated photons reaching the bus.
A pair created inside the ring and absorbed inside it is worse than useless: it is loss on a
quantum state, which destroys correlation rather than merely attenuating.

Two practical consequences: higher finesse raises generation and lowers escape, so the gap is
where the trade is made; and a dip's **depth cannot tell you which side of critical you are
on** — under- and over-coupled give identical depth. Distinguishing them needs the phase
response, or watching the dip while heating the ring.

## T3 — Two-mode squeezed vacuum, and what GBS samples

Schematic: `p5_step2_T3.svg`

**The state.** At low gain, SFWM across a signal and an idler resonance produces

    |TMSV⟩ = (1/cosh r) Σₙ (tanh r)ⁿ |n⟩_s |n⟩_i

One parameter r, set by pump power × nonlinearity × resonance enhancement. ⟨n⟩ = sinh²r per
mode. Amplitude sits only on terms with equal photon number in both arms: no |1,0⟩, no |2,1⟩.

**One arm alone is thermal.** Trace out the idler and the signal arm's statistics are

    P(n) = (1 − λ)λⁿ,   λ = tanh²r

a geometric (Bose–Einstein) distribution — a thermal state, g⁽²⁾(0) = 2, super-Poissonian,
twice a laser's variance at the same mean. For reference: g⁽²⁾(0) = 0 is a single-photon
source (antibunched), 1 is coherent/laser, 2 is thermal (bunched). One arm of a TMSV is
maximally bunched, not antibunched.

**The resource is the correlation, not either arm.** The joint distribution is strictly
diagonal: n_s = n_i, always. The measurable fingerprint is the cross-correlation
g⁽²⁾_si = 1 + 1/⟨n⟩, which grows without bound as the squeezing is turned down. This is also
why loss is the enemy: losing one photon of a pair destroys the correlation, whereas
attenuating a laser leaves a perfectly good dimmer laser.

**Why "Gaussian".** The Wigner function is a Gaussian; the covariance matrix describes the
state completely. Every operation the chip performs is linear, and linear operations map
Gaussian states to Gaussian states. **Detection is the only non-Gaussian step**, which is
where the computational hardness has to live.

**What gets sampled.** Four squeezers feed the interferometer U; each run gives a pattern of
counts.

- Photon-number-resolving detectors: P(pattern) ∝ |Haf(A)|², A built from U and the squeezings.
  The hafnian is #P-hard. *Amended:* on this chip A is bipartite (T5), A = [[0, C], [Cᵀ, 0]] with
  C = U·diag(tanh r)·Uᵀ, and the hafnian of such a matrix equals the permanent of C restricted to
  the pattern. So Haf → Per[C]. It is still #P-hard, and the permanent is the quantity used from
  here on.
- Threshold detectors (click / no click — what an SNSPD natively gives): the matrix function
  becomes the **Torontonian**. Also hard.

**Two layout consequences.**

1. **No local oscillator anywhere.** The measurement is counting, not homodyne. A phase applied
   to an output mode after all mixing is unobservable — the permission slip for dropping the
   mesh's output phase column.
2. **A leaked pump photon is indistinguishable from a signal photon** at a threshold detector.
   It is just a click, and no post-processing separates them. Rejection is a requirement, not a
   performance nicety.

## T4 — The AMZI pump filter

Schematic: `p5_step2_T4.svg`

**Why the ring cannot do its own rejection.** The pump must be *on* a ring resonance — that is
the enhancement. So the ring's through port necessarily carries the pump out with the pair.
Rejection must come from a separate element after it.

**Transfer function and period.** Split, delay one arm by ΔL, recombine:

    Δφ(ν) = (2πν/c)·n_eff·ΔL
    d(Δφ)/dν = (2π/c)·n_g·ΔL     ⟹   FSR_f = c / (n_g·ΔL)

Identical in form to the ring's FSR. The two outputs are complementary sinusoids: when one is
a null the other is a peak.

**The alignment condition.** Require a null at the pump and peaks m combs either side. The
period must be 2m·FSR_ring, or an odd submultiple of it:

    c/(n_g·ΔL) = 2m·c/((2j+1)·n_g·L_ring)   ⟹   ΔL = (2j+1)·L_ring / (2m)

The **2m** denominator places the peaks m combs out; the **odd numerator** keeps the pump on a
null. An even numerator would invert the filter — pump on a peak, pair on nulls.

**n_g cancels, and what that hides.** n_g appears on both sides of the alignment condition and
drops out: the ring-to-filter alignment is purely geometric. Convenient and dangerous in equal
measure, because the filter stays perfectly aligned to the ring *even if n_g is completely
wrong*. Both scale by the same factor and their ratio is untouched. With a bad n_g you get a
null exactly on the pump resonance, peaks exactly on the pair, every drawn dimension in exact
agreement — and an **absolute** FSR that is wrong, so the comb does not land where the pump
laser and the off-chip demux expect it. Nothing on the chip can detect this. It surfaces only
when the chip meets external hardware.

**Cascading identical stages.** N stages multiply: T = sin²ᴺ(πδ/FSR_f). Stopband width at a
30 dB threshold, in units of FSR_f:

| N | width |
|---|---|
| 1 | 0.020 |
| 2 | 0.114 |
| 3 | 0.205 |

So cascading **both deepens and widens** the stopband. (The P5 planning note that it "deepens
a null but does not widen it" is not what the theory shows; recorded here rather than allowed
to drive a stage-count decision.)

What cascading genuinely cannot do:

- **Change the period.** Pass windows recur every FSR_f indefinitely. More stages never create
  a free spectral range.
- **Average out errors.** Identical stages share one null location, so a ΔL error or thermal
  drift moves every null the same way. Errors add.
- It also **sharpens the passband peaks**, so the pair sits on a narrower peak — tighter
  wavelength tolerance, more drift sensitivity. A real cost, paid for depth.

Unequal ΔL per stage (ΔL, 2ΔL, 4ΔL) buys a flat-topped stopband instead: a different filter.

**The heater needs a full π.** The arm heater adds a static φ to Δφ, trimming the null onto the
pump against fabrication error. Because the outputs are complementary, adding π exchanges them:
the pass port becomes the reject port. So the heater must cover at least π, and which physical
port carries the pair is a tuned state, not a geometric fact. That matters when the reject
ports are routed.

## T5 — The Clements mesh at N = 4

Schematic: `p5_step2_T5.svg`

**U ⊕ U.** Signal and idler travel in the same four waveguides, separated only in wavelength.
The mesh is passive and acts on whatever is in those waveguides, so it applies the same 4×4
unitary U to the signal modes and — to the extent the couplers and phases are flat across the
signal-to-idler separation — the same U to the idler modes. On the eight modes together the
transformation is **block diagonal, U ⊕ U**, with nothing connecting a signal mode to an idler
mode.

**What that restricts, stated carefully.** Under a linear network the GBS matrix transforms as
**A → U A Uᵀ** (transpose, not dagger). With TMSV pairs linking signal j to idler j, the only
nonzero part of A is the signal–idler block, C = diag(tanh r_j), which becomes **U C Uᵀ**.

By the Autonne–Takagi factorisation, *any* complex symmetric matrix can be written U C Uᵀ with
U unitary and C diagonal non-negative. So sharing one U between the subspaces costs nothing in
what that block can be. **The real restriction is structural: the eight-mode graph is
bipartite.** There are no signal–signal and no idler–idler edges, because nothing on the chip
couples modes within one subspace. Breaking that needs a nonlinearity or a wavelength-mixing
element, neither of which is present.

Two secondary limits: the four squeezings are set by how the pump tree divides power, so they
are not freely independent; and U_s ≠ U_i exactly, since couplers and heaters are dispersive —
the block structure is an approximation whose quality degrades as m·FSR grows.

**Counts.** N(N−1)/2 = 6 MZIs at N = 4, in four columns:

    col 1: (1,2) (3,4)
    col 2: (2,3)
    col 3: (1,2) (3,4)
    col 4: (2,3)

Each MZI carries an internal θ and an external φ, so N(N−1) = **12 phases**. The output
diagonal D adds N = 4:

    12 + 4 = 16 = dim U(4)
    12 + 3 = 15 = dim SU(4)   (dropping the global phase)

16 is the number of real parameters needed to specify an arbitrary 4×4 unitary. The 12 mesh
phases alone **cannot** reach every U(4); they fall four short. Clements' construction is the
statement that 12 + 4 is sufficient and minimal.

**Why D can be thrown away.** A phase on an output mode acts after all mixing. Count
probabilities depend on |amplitude|², and a unit-modulus factor per output leaves each one
unchanged — formally, Haf of the pattern submatrix of DAD picks up ∏dᵢ^{nᵢ}, of modulus 1. The
samples from U and from DU are identical. With no local oscillator on this chip, D is not
merely hard to measure; it is not a physical degree of freedom of the experiment.

It stops being free the moment anything downstream is phase-sensitive: homodyne readout, a
second interferometer after this one, or interfering a channel's signal against its own idler.

**Layout consequences.**

- 12 phases × 2 terminals = **24 electrical terminals** from the mesh alone.
- **Rails 1 and 4 cross two MZIs; rails 2 and 3 cross four.** Unequal loss, and unequal
  physical length unless the bypass sections are padded deliberately. Crossing-free does not
  mean path-uniform.
- Phases scale as N(N−1), so terminals scale as 2N(N−1): 24 at N = 4, **112 at N = 8**.

## T6 — Phase control

Schematic: `p5_step2_T6.svg`

**The diagonal is not symmetric about the mesh.**

| placement | effect | verdict |
|---|---|---|
| D *after* the mesh | each output amplitude gains a unit-modulus factor; every count probability unchanged | unobservable — drop it |
| D *before* the mesh | the squeezing block becomes D C D = diag(tanh r_j · e^{2iφ_j}), which the mesh then mixes into the output | observable — keep it |

So the **input phase bank is not the output diagonal moved to the other side**. It sets the
relative phases of the four squeezers: an input phase leaves U alone and changes C, turning
tanh r into tanh r · e^{2iφ}, which is a separate, observable quantity. Four squeezers have four
phases, one of which is global and undetectable, leaving **three** independent relative phases
(one mode is the reference and stays bare). *Amended:* the first version of this note said the
input phases are the four phases that complete U(4). That was wrong. The 12 mesh phases are
already as complete as the measurement allows: SU(4) has 15 parameters, the mesh supplies 12,
and the other three are output phases that a photon counter cannot see.

Its second role is practical: the pump tree, rings, filters and fan-in routing deliver unknown
relative phases, and these shifters absorb them. In practice both roles share one knob —
calibrate the offsets first, then program on top.

**The thermo-optic shifter.**

    Δφ = (2π/λ)·(dn/dT)·ΔT·L_heater

Three competing dimensions, all of which the cell must expose as parameters:

- **heater length** — longer gives lower power-per-π, costs area and a little loss
- **oxide thickness above the core** — thicker keeps the mode off the lossy metal, but weakens
  thermal coupling and raises power-per-π
- **heater width** — sets resistance, hence drive voltage at a given power

Two platform facts: SiN's thermo-optic coefficient is roughly an order of magnitude below
silicon's, so SiN heaters need more power or more length for the same π (the number is a Step 3
item, not asserted here); and heat diffuses, so **adjacent heaters crosstalk** — a shifter's
phase depends on its neighbours' settings, making heater spacing a design rule.

**The fan-out.** Every phase needs two terminals. With S filter stages per channel:

| | count |
|---|---|
| ring heaters | 4 |
| filter heaters | 4S |
| input phase bank | 3 |
| mesh phases | 12 |
| **phases** | **19 + 4S** |
| **terminals, no ground sharing** | **38 + 8S** |

S is left symbolic: it is a floorplan decision, and the reject-port arithmetic is checked
before any filter cell is built.

Sharing a ground rail roughly halves the pad count but creates multi-device nets. One rail
carrying 27 heaters' return current (S = 2) also has IR drop along it, so each heater's ΔT depends on
which others are on — a second crosstalk channel on top of the thermal one. Real designs
distribute several ground pads. The resulting LVS pattern is asymmetric by design: every
*signal* net contains exactly one pad and one heater; the ground net contains one-or-more pads
and many heaters, whose multiplicity is **measured and then asserted**.

**On one metal layer, overlap is connection** — no error, no warning, no DRC. Four failure
modes, all placement mistakes that look like valid layout:

1. a riser climbing through its own stack column
2. a riser landing on a foreign via stack (the device and pad grids are incommensurate, so no
   global pad shift fixes it)
3. two nets sharing one horizontal lane
4. a riser crossing a lane still carrying traffic (the furthest destination needs the outermost
   lane)

**Why the input bank sits apart from the mesh:** it supplies parameters the mesh cannot; it
calibrates separately (upstream offsets first, then U); and it gets its own rails and spacing,
because adjacent heaters in one dense bank short together and thermal crosstalk is a spacing
rule.

## T7 — Pump rejection as a placement rule

Schematic: `p5_step2_T7.svg`

**The size of the problem.** A milliwatt of pump at 1550 nm is about 10¹⁶ photons per second.
A detector's dark-count floor is of order 10² per second. Leaked pump must land below that
floor, so the required suppression is of order **10¹⁴ — roughly 140 dB**. Order of magnitude,
not a specification.

A single AMZI stage realistically delivers 20–30 dB. The limit is **not** the sinusoid, which
is infinitely deep at the exact null, but coupler imbalance, which leaves a finite floor. With
both couplers at power ratio (0.5 + δ) : (0.5 − δ):

    T_min = (2δ)²

| splitting ratio | δ | best extinction |
|---|---|---|
| 50.5 : 49.5 | 0.005 | 40 dB |
| 51.5 : 48.5 | 0.015 | 30 dB |
| 55 : 45 | 0.05 | 26 dB |

An arm *loss* imbalance does exactly the same thing. Both are wavelength-dependent, so the
quoted extinction holds over a limited band — another reason the pair must sit near the peak.

Cascading multiplies the floor, and the remainder is supplied off-chip. **On-chip filtering is
partial by design:** its job is to bring the pump low enough that the off-chip stage is not
saturated, not to finish the job.

**The governing statement.**

    achieved isolation = min( filter extinction, bypass isolation )

A 60 dB filter gives 60 dB only if there is no route around it. Both routes exist at once, so
the leakier dominates: a 55 dB chain with a 35 dB bypass achieves 35 dB. Placement sets a floor
no filter quality can lift. **Find which term is the minimum before spending anything** — the
two fixes cost wildly different amounts and only one of them helps.

**Four bypass routes, with the filter working perfectly.**

1. **Evanescent coupling.** Wherever the reject waveguide runs parallel to a quantum waveguide
   it is a directional coupler. Coupling is exponential in the gap and grows with the parallel
   length, so a long run at a comfortable-looking spacing is worse than a short run at a tight
   one.
2. **Crossings.** Every crossing leaks a measurable fraction. Crossings get counted and
   budgeted, never assumed negligible.
3. **Scatter into the slab.** Light scattered from sidewall roughness, bends and terminations
   propagates in the cladding and substrate, ignoring waveguides altogether, and can reach the
   output facet or a detector directly. Only distance, trenches and absorbers help.
4. **A shared facet.** If the reject waveguide terminates anywhere inside the output fibre
   array's pitch, the fibre collects it and the filter is irrelevant.

**Floorplan rules that follow.**

- an **isolation corridor** as an explicit line item in the size budget, with a stated width —
  not whatever space happens to be left over
- **no parallel runs** between reject and quantum paths inside the coupling-free spacing, at
  any length
- reject light **terminated away from the output facet**, and every crossing counted
- pump input and quantum output on **opposite edges** where the architecture allows it

**The honest limit.** `verify.py` can measure polygon spacing, count crossings and prove where
a guide terminates. It **cannot** predict scattered-light coupling, slab modes, or achieved
extinction in dB. Isolation enters this project as a recorded design rule plus a declared known
gap — not as something a check will certify.

---

# PART II — THE QUESTIONS, IN ORDER

Format: question, my answer as given, then the short reference answer.

## T1

**Q1 (recall).** Write the energy condition for degenerate-pump SFWM, and state what it fixes
about where the signal and idler sit relative to the pump.

> 2ω_p = ω_s + ω_i. The pair is placed symmetrically about the pump in frequency. The physical
> process which generates the single photons, depending on whether it is parametric down
> conversion for χ₂ or spontaneous four wave mixing for χ₃, dictates where the signal and idler
> sit relative to the pump.

*Reference.* The condition is right. Precision point: the energy condition fixes the **sum**,
not the **separation** — any pair with equal and opposite detuning satisfies it, so it
constrains one degree of freedom, not two, and cannot by itself say which pair comes out. What
the *process* decides is the **form** of the condition, and hence the pump's gross position:
SPDC gives ω_p = ω_s + ω_i with the pump at roughly half the pair wavelength; SFWM gives
2ω_p = ω_s + ω_i with the pump between the pair. The process sets far-vs-between; the comb
sets how far apart.

**Q2 (application).** The pump is at 1550.0 nm and the signal emerges at 1545.0 nm. Is the
idler at 1555.0 nm?

> Yes, I expect the idler to be at 1555.0 nm, so that the pump sits symmetrically between the
> signal and the idler.

*Reference.* No. The condition is on frequencies. ν_p = 193.41449 THz, ν_s = 194.04043 THz,
so Δ = 625.94 GHz, ν_i = 192.78855 THz and **λ_i = 1555.032 nm** — 32 pm beyond 1555.0, on the
long-wavelength side. Closed form: **1/λ_i = 2/λ_p − 1/λ_s**. Reason it skews long:
dλ = −(λ²/c)dν, so the wavelength step produced by a fixed frequency step grows as λ². In
frequency terms the naive guess is about **4 GHz** off, which can exceed a high-Q resonance
linewidth — not a rounding error.

**Q3 (bridge).** SiN's n₂ is about ten times smaller than silicon's, yet the chip must produce
useful pair rates from a modest pump. Name the structural fix, and the property of that
structure that decides which pair comes out.

> A ring resonator which allows build up of electrical field at resonance frequencies. The
> property that decides which signal/idler comes out is the free spectral range.

*Reference.* Correct. Refinement: the FSR sets the **grid**, not the choice. Only comb
frequencies exist inside, so the detuning is *quantised* to m × FSR; which integer m is then
settled by the gain envelope and the downstream filter. FSR fixes the spacing of the options;
m picks one.

## T2

**Q1 (recall).** In FSR = c/(n_g L), which index sets absolute position and which sets spacing?
Name the kind of error each produces.

> Effective index sets the absolute position of the resonance while the group index sets the
> spacing. When the effective index is not what we expect, every resonance shifts together.
> When the group index is not what we expect, the spacing is wrong.

*Reference.* Correct. The half that makes it actionable is the cost: an n_eff error is a common
shift and is **recoverable** — that is what the ring heater is for. An n_g error makes the
radius wrong *and* the filter arm difference wrong in the same direction, with nothing to tune
out and no geometric check able to see it, because every drawn dimension agrees with every
other. One tunable, one silent.

**Q2 (application).** n_g = 1.80, target ring FSR 150 GHz. Give circumference and radius.

> 1111.11, radius 176.83 (back of the hand calculation)

*Reference.* Method right; units are µm, not mm. With exact c = 2.99792458 × 10⁸ m/s:
**L = 1110.34 µm, R = 176.72 µm.** Using c = 3 × 10⁸ gives 1111.11 and 176.83 — off by
0.77 µm, or 6.9 × 10⁻⁴. Translated back to frequency that is **104 MHz per FSR**, against a
~193 MHz linewidth at Q = 10⁶: half a linewidth at one FSR, and it accumulates linearly with
m. Rule for the cell: exact c, always.

**Q3 (bridge).** A detector watches only the signal output and ignores the idler. What
photon-number statistics would you expect, and how would it differ from a laser's?

> For the signal, I'd expect the photon-number statistics of squeezed states (forgot the name
> of the distribution); for lasers it is coherent states (Poissonian statistics).

*Reference.* Right that it is not Poissonian. The name is **thermal** — a geometric
(Bose–Einstein) distribution, P(n) = (1 − λ)λⁿ with λ = tanh²r, and g⁽²⁾(0) = 2.

## T3

**Q1 (recall, cumulative).** Distribution of one arm of a TMSV with the other ignored, its
g⁽²⁾(0), and (from T2) which index sets that arm's resonance spacing.

> Geometric distribution with g⁽²⁾(0) = 0. Group index.

*Reference.* Geometric and group index correct. **g⁽²⁾(0) = 2, not 0** — and 0 is the opposite
physical situation: 0 is a perfectly antibunched single-photon source, 1 is coherent/laser, 2
is thermal and bunched. One arm of a TMSV is maximally bunched. The quantity that *is* enormous
is the cross-correlation g⁽²⁾_si = 1 + 1/⟨n⟩: each arm looks thermal alone, but the two are
violently correlated.

**Q2 (application).** r = 0.6. Give ⟨n⟩ per mode and P(0) on the signal arm.

> 0.405328 is ⟨n⟩ per mode; the probability … is 0.7116 (approx) [labelled as P(1)]

*Reference.* Both numbers exact; the label slipped. λ = tanh²(0.6) = 0.28842,
**P(0) = 1 − λ = 0.7116**, **P(1) = (1 − λ)λ = 0.2052**. Cross-check that ties it together:
⟨n⟩ = λ/(1 − λ) = 0.4053 = sinh²r. Note that 71% of pulses produce nothing — which drives both
the high pump repetition rate and the intolerance of loss.

**Q3 (bridge).** The pump sits m FSRs from each of signal and idler. What must be true of the
filter's **period**?

> The period of the filter must be 2 × FSR

*Reference.* Right form, wrong factor — that is the m = 1 case. The null must land on the pump
and the peaks m combs out, so the period is **2m × FSR_ring** (or an odd submultiple).

## T4

**Q1 (recall).** FSR_f in terms of ΔL; the alignment condition relating ΔL to the ring
circumference; which material parameter appears in the first and not the second.

> FSR_f = c/(n_g·ΔL); the alignment condition: the arm difference ΔL needs to be set as a
> fraction of the ring's circumference L_ring

*Reference.* FSR_f correct. The fraction must be explicit:
**ΔL = (2j+1)·L_ring/(2m)**, j = 0, 1, 2, … The **2m** denominator places the peaks m combs
out; the **odd numerator** keeps the pump on a null — an even numerator inverts the filter,
passing exactly what you meant to kill. The parameter is **n_g**: present in
FSR_f = c/(n_g·ΔL), absent from the alignment condition. That absence is the whole second half
of T4 — alignment survives a wrong n_g, absolute frequency does not.

**Q2 (application).** Ring circumference 1110 µm, pair 3 FSRs either side. Smallest ΔL, and the
filter period as a multiple of the ring FSR.

> 1110/(2*3) = 180 µm (smallest arm difference). Filter's period is 6*FSR

*Reference.* Period 6 × FSR_ring correct, j = 0 is the right branch. Arithmetic:
1110/6 = **185 µm**. Check it the way `verify.py` must, by ratio:
FSR_f/FSR_ring = L_ring/ΔL = 1110/185 = 6. With 180 you would get 6.167 and the pair would sit
off the peaks. Both FSRs carry the same c/n_g factor, so the ratio is pure geometry — the one
length check on this chip a bad n_g cannot fool.

**Q3 (bridge).** Both signal and idler pass through the same mesh. If the mesh applies U to the
four spatial modes, what does it apply to the eight modes together, and what does that prevent?

> I don't have a clue about this.

*Reference.* **U ⊕ U** — block diagonal, the same U twice, nothing connecting a signal mode to
an idler mode. The restriction is not the shared U (by Autonne–Takagi, U C Uᵀ already reaches
every complex symmetric block) but the **bipartite** structure: no signal–signal or
idler–idler edges are reachable. See T5.

## T5

**Q1 (recall).** How many MZIs and phases at N = 4, and what does 12 + 4 = 16 count?

> N(N−1)/2 = 6 MZIs; N(N−1) = 12 phases. 12 + 4 = 16 count refers to an additional column of
> phase shifters just before the output.

*Reference.* 6 and 12 correct. The last part describes what the **4** is, not what **16**
counts: 16 is **dim U(4)**, the number of real parameters specifying an arbitrary 4×4 unitary.
The 12 mesh phases alone cannot reach every U(4) — they fall four short. Clements'
construction is the statement that 12 + 4 is sufficient and minimal, so dropping D is
deliberately surrendering the last four parameters because the measurement cannot see them.

**Q2 (application).** At N = 6: MZIs, mesh phases, size of D, checked against dim U(6).

> 15, 30, 6, dim U(6) = 36 = 30 + 6 checks out.

*Reference.* All correct. Scaling note: terminals = 2N(N−1), so 24 at N = 4 and **112 at
N = 8** — which is what made P4's fan-out the dominant layout problem.

**Q3 (bridge).** Given the mesh already spans SU(4), what can the input phases be for?

> All I can think of them as compensating phase shifter which compensate for any undesired
> phase mismatch among the modes.

*Reference.* Right, and that is one of two reasons — the pump tree, rings, filters and fan-in
routing give unknown relative phases, and the bank zeroes them. *Amended:* the original text
gave a "deeper reason" here, that the input phases are the missing four phases of U(4). That was
wrong. The input bank sets the squeezers' relative phases (three independent ones), not the
unitary. See T6.

## T6

**Q1 (recall).** Why is a phase column after the mesh droppable while the same column before it
is not?

> A phase column after the mesh adds a phase factor to the output amplitudes. In a
> magnitude-squared detector, it's unobservable. Therefore, it is droppable in the sense that
> its presence or absence doesn't affect the count probability. On the other hand, a phase
> column before the mesh controls how the modes in the mesh will interfere with each other and
> hence the output that we see at the end. This leads to an observable consequence.

*Reference.* Fully correct, and in the right order: the output column acts after all
interference, so it only decorates amplitudes; the input column acts before it, so the mesh
converts those phases into a different interference pattern and therefore different counts.

**Q2 (application).** S = 2: total phases, terminals with no ground sharing, pads with one
common ground rail.

> 28 phases; 56 terminals; 28 + 1 = 29.

*Reference.* Correct for the count as it stood then (four input shifters). *Amended:* with three
input shifters (T6), S = 2 gives **27 phases, 54 terminals, 27 + 1 = 28 pads**. Two caveats, both
of which become `lvs.py`'s business: 28 is a floor, since one rail carrying 27 heaters' return
current has IR drop and real designs distribute
several ground pads; and the ground rail is a multi-device net, so the LVS pattern is
asymmetric — one pad and one heater per signal net, measured-then-asserted multiplicity on the
ground net.

**Q3 (bridge).** Name two distinct ways rejected pump light can still reach a detector with the
filter working perfectly.

> One could be scattering, I don't know the other one.

*Reference.* Scattering into the slab is one, and the hardest to control. The full set is four:
evanescent coupling along a parallel run, crossings, slab scatter, and a reject guide
terminating inside the output fibre array's pitch. See T7.

## T7

**Q1 (recall).** What limits a single AMZI stage to 20–30 dB, given that an ideal sinusoid has
an infinitely deep null?

> The coupler imbalance is not perfectly 50:50.

*Reference.* Correct. Quantitatively, with both couplers at (0.5 + δ) : (0.5 − δ),
**T_min = (2δ)²** — 40 dB at 50.5:49.5, 30 dB at 51.5:48.5, 26 dB at 55:45. An arm *loss*
imbalance does the same, and both are wavelength-dependent, so the quoted extinction holds only
over a limited band.

**Q2 (application).** A 55 dB filter chain with a reject waveguide running parallel closely
enough to give 35 dB. What does the channel achieve, and what is the cheapest fix?

> It achieves zero isolation; no parallel runs between the reject and quantum paths within the
> coupling-free spacing, at any length.

*Reference.* The rule is right; the arithmetic is min(·), not zero. Both routes exist at once,
so 10^(−5.5) + 10^(−3.5) ≈ 10^(−3.5): the channel achieves **35 dB**. The cheapest fix is the
**routing** — widen the gap, since coupling falls exponentially with separation, so a couple of
microns can be worth 20 dB. Adding filter stages buys **nothing** while the 35 dB bypass
exists, and costs a block of die. Find which term is the minimum before spending anything.

**Q3 (bridge, closing).** Name the one platform number that, if wrong, leaves every geometric
check passing and the chip unusable — and the one *ratio* measurable from the drawn polygons
without knowing that number.

> Group index number

*Reference.* Group index correct. The ratio is
**FSR_f / FSR_ring = L_ring / ΔL = 2m/(2j+1)**. Both FSRs carry the same c/n_g factor, so it
cancels in the quotient, making the ratio pure geometry — ring circumference over AMZI arm
difference, both measurable off the drawn polygons. It is what `verify.py` tests, instead of
either FSR.

---

# CONDENSED SUMMARY OF STEP 2

| | what it settled | what it hands to Step 4 |
|---|---|---|
| T1 | χ⁽³⁾ forces SFWM; 2ω_p = ω_s + ω_i; SiN over SOI for TPA and loss | the pump sits *between* the pair → rejection must be narrowband and on-chip |
| T2 | FSR = c/(n_g L); over-coupling, not critical coupling | R = c/(2π·n_g·FSR); the gap is the escape-vs-finesse trade |
| T3 | TMSV; one arm is thermal, g⁽²⁾(0) = 2; hafnian / Torontonian | counting with no local oscillator → output phases unobservable |
| T4 | FSR_f = c/(n_g·ΔL); ΔL = (2j+1)L_ring/(2m), n_g cancels | cascading deepens **and** widens the stopband; errors add; period never changes |
| T5 | 6 MZIs, 12 phases; 12 + 4 = dim U(4); U ⊕ U is bipartite | 24 mesh terminals; rails 1,4 cross 2 MZIs, rails 2,3 cross 4 |
| T6 | the diagonal is unobservable after the mesh, observable before it | phases = 19 + 4S; terminals = 38 + 8S |
| T7 | isolation = min(filter, bypass); ~140 dB needed, on-chip is partial | isolation corridor as an explicit budget line; four bypass routes to design out |

**Open decisions carried forward, deliberately not fixed in Step 2:** the filter stage count S,
and the integer m.
