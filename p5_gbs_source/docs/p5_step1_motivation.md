# P5 — Step 1: Motivation

Xanadu X8-style Gaussian boson sampling source chip, N = 4 spatial modes.
GDSFactory 9.45, generic PDK, SiN platform parameters.

---

## 1. Why Gaussian boson sampling exists

Universal fault-tolerant quantum computing is a decade-scale engineering
problem. Boson sampling is the opposite bet: pick one task that is natural for
photons and hard for classical machines, and build only the hardware that task
needs — no qubits, no gates, no error correction. Aaronson and Arkhipov showed
in 2011 that sampling the output distribution of indistinguishable photons
through a linear interferometer is classically hard.

The flaw was the input. Plain boson sampling needs single photons on demand,
which is the hardest thing in the field. **Gaussian** boson sampling replaces
them with squeezed light, which a nonlinear waveguide emits on every pump pulse
— no heralding, no feed-forward, no photon source that has to succeed. The
classical hardness survives the swap: the output probabilities become hafnians
of a matrix built from the squeezing and the interferometer, and that is still
#P-hard.

GBS also has candidate applications, which plain boson sampling does not:
molecular vibronic spectra, dense-subgraph finding and graph similarity,
because a graph's adjacency matrix can be encoded in the squeezer and mesh
settings.

## 2. What this chip's job is

One bright pump pulse goes in. Four pairs of correlated quantum modes come out,
after passing through a linear interferometer, with the pump suppressed far
enough that a detector sees photon pairs rather than pump leakage.

Three jobs on one die — **make the light, clean the light, mix the light** —
which is why the architecture reads:

    pump splitter tree -> ring squeezers -> pump filters -> mesh -> output facets

Detection stays off-chip, in a cryostat.

## 3. Why this is the first project in the series that makes its own light

P1 to P4 were passive or thermo-optically tuned. Light arrived from a fibre and
the chip rearranged it; optical energy on the die never exceeded what came in
at the facet. P5 breaks that, and three consequences follow.

- Two optical powers differing by many orders of magnitude coexist on one die.
  Placement stops being a routing problem and becomes an **isolation** problem.
- A resonator's geometry now fixes a **frequency**. A length error is a spectral
  error, so the ring circumference and the filter arm difference must be right
  to a fraction of a micron — and if the group index behind those lengths is
  wrong, the chip stays perfectly self-consistent and is still wrong. No
  geometric check can see it. That is why a mode solve is in scope at Step 3.
- The filter is not an accessory. Without it the quantum signal is buried under
  the pump and the chip does nothing.

## 4. Where it sits against the target roles

| Target | Relation to this chip |
|---|---|
| **Xanadu** | This is their architecture. X8 was a chip of exactly this shape; Borealis and Aurora are its descendants. A layout engineer there works on these blocks. |
| **PsiQuantum** | A different route entirely (fusion-based, millions of components, a commercial CMOS line), but the same primitives: low-loss SiN waveguides, pump rejection, phase shifters, fibre attach at scale. |
| **Telecom — Ciena, Nokia, Marvell** | The ring, the AMZI lattice filter, the MZI mesh, the heater fan-out and the edge-coupler array are the same devices as a WDM transceiver. An AMZI chain is an interleaver; a ring is a channel filter. What transfers is the discipline: extinction ratio, path-length matching, crosstalk, facet pitch. |
