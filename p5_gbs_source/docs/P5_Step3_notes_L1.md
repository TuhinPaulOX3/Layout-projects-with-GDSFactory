# P5 — Step 3 — L1: Selection criteria, fixed before searching

Schematic: `p5_step3_L1.svg`

No paper is named in this chunk, by design. The criteria are fixed first so that the pick in
L2 follows from a table rather than from whatever the search happens to return. The earlier
P5's source selection is not reused: this runs fresh.

---

## 1. Four roles, because no single source is authoritative about everything

Splitting the roles is what stops a number being taken from a source that has no standing to
supply it. The common failure is quoting a dimension — a radius, a gap — from an architecture
paper built on a different platform. Those numbers are correct *for that process* and
meaningless for ours.

| role | what it may supply | what it may NOT supply |
|---|---|---|
| **A — Architecture** | topology, module order, mode count, element counts, on-chip vs off-chip split | any dimension |
| **B — Squeezer device** | coupling regime, Q class, escape-efficiency target | a gap in µm for our platform |
| **C — Filter** | stage-count candidate, extinction per stage, alignment method | the final stage count S |
| **D — Platform** (not a paper) | min width, min gap, metal width and space, layer thickness, die limits | n_eff, n_g, R_min, gap, tip |
| **OURS — mode solve** | n_eff, n_g, R_min, ring–bus gap, coupler tip width | — |

**No modal number comes from any paper.** A mode solve substitutes for a missing PDK entry; it
is not device simulation and it is not a performance claim.

## 2. Role-specific gates and weighted criteria

### Role A — Architecture

Role gate: integrated χ⁽³⁾ squeezed-light sources **and** a linear interferometer on the same
measured die, with the spatial mode count stated.

| criterion | weight |
|---|---|
| the whole chain shown, pump input to output facet | 3 |
| element counts stated or derivable: rings, filters, mesh MZIs, phases, input shifters | 3 |
| pump rejection described as part of the circuit, with numbers | 2 |
| a circuit figure of a quality we can put on screen | 2 |
| spatial mode count of 4, or cleanly reducible to 4 | 2 |

### Role B — Squeezer device

Role gate: a measured ring or microresonator SFWM pair source, stating at least two of
{radius or circumference, FSR, Q, coupling gap, escape efficiency} — at least two, so there is
something to cross-check.

| criterion | weight |
|---|---|
| coupling regime stated explicitly (over / critical / under) and escape efficiency given | 3 |
| the ring–bus gap given as a drawn dimension, with the platform it belongs to | 3 |
| FSR and radius both given, so the pair can be checked against each other | 2 |
| SiN or another low-contrast platform, rather than high-contrast SOI | 2 |
| tuning method on the ring described | 1 |

### Role C — Filter

Role gate: on-chip interferometric pump rejection with **measured extinction in dB**, and the
stage count stated.

| criterion | weight |
|---|---|
| measured extinction per stage, separated from the total | 3 |
| how the filter was aligned to the source's comb | 3 |
| stage count with a stated rationale | 2 |
| where the rejected light goes — routing or termination | 2 |
| pass-port insertion loss | 1 |

### Role D — Platform. Not a paper.

A published process with openly available design rules, scored differently because we are not
choosing between claims — we are choosing a rule set to obey. Requirements:

- SiN in the few-hundred-nanometre class
- published minimum waveguide width and gap, metal width and space, and die area
- MPW-accessible, so the rules are real rather than aspirational

Nothing to score: either the requirements are met or they are not.

## 3. Gates before weights

**Gates are pass/fail and come first.** A candidate that fails one is out *regardless of
score*.

| gate | statement |
|---|---|
| G1 | I can fetch the full text and its figures myself |
| G2 | peer-reviewed, and reports a FABRICATED, MEASURED device |
| G3 | the role's own subject matter is present (see each role above) |
| G4 | enough numbers stated to run an internal arithmetic check |
| G5 | χ⁽³⁾ SFWM, not χ⁽²⁾ (Roles A and B only) |

G1 is not a formality. A source I cannot open cannot be a reference, and I will say so rather
than describe it from memory.

**Weights apply to all survivors, not to the selected one.** The sequence is: gates filter →
weights rank the survivors → the top of the ranking *becomes* the primary. The weights are the
selection mechanism itself. This ordering makes score-trading impossible: no quantity of 2s can
buy a candidate past G2.

Scoring: each criterion 0 (absent), 1 (present but qualitative or only inferable), 2 (explicit,
with a locatable section or figure). Weight 3 decides the role, 2 is materially useful, 1
breaks ties.

## 4. The evidence rule

Every score is cited to a section or figure number in `docs/P5_Step3_L2_evidence.md`.
**An uncited score counts as 0.** All candidates appear in the L2 table, including those that
lose — a scoring table showing only the winner is not evidence of anything.

## 5. Tie-break order, fixed now

1. higher score on the weight-3 criteria alone
2. the source whose numbers survive L3's internal arithmetic check
3. the one whose platform is closer to SiN

**Recency is explicitly not a tie-break.** A 2018 paper with complete element counts outranks a
2024 one with a marketing figure.

---

## THE QUESTIONS

**Q1 (recall).** What is the difference in how a gate and a weight act on a candidate? And why
is Role D scored differently from A, B and C?

> Gates determine which references/candidates survive based on our selection criteria, and a
> weight applies only to the selected reference that gets filtered through the gates. Role D
> isn't weighted, as the set of rules is decided by us.

*Reference.* Right on the mechanism, with one ordering correction: weights apply to **all
survivors**, not to the selected one. Gates filter → weights rank the survivors → the top of
the ranking *becomes* the primary, so the weights are the selection mechanism rather than
something applied afterwards. That ordering is what makes score-trading impossible.

Role D differs because of what is being judged. A, B and C are competing **claims about
measured devices**, so what we assess is evidence quality and ranking is the right tool. Role D
is a **rule set to obey**: there is no claim to evaluate, only a requirements check. "Decided by
us" holds in the narrow sense that we choose which process to target.

**Q2 (application).** A candidate reports the complete architecture, every element count,
extinction in dB and the ring gap — but it is a design study with simulated results and no
fabricated device. What happens to it, and at which stage?

> All the gates talk about "measured" numbers. So, it indicates that the gates expect not only
> design studies but also fabricated and tested devices.

*Reference.* Correct — it fails G2 and is out. The "at which stage" half: disqualified **at the
gate, before any scoring happens**. It never receives a score. In the L2 table it appears as a
row reading *fails G2* with the score column empty — listed so the rejection is on the record,
but not ranked.

Why the ordering is enforced rather than merely noted: a design study can be perfectly
self-consistent and still describe something that does not survive fabrication. Its element
counts may be fine, but its Q, its extinction and its escape efficiency are **predictions**.
Adopting them would mean reproducing a simulation while believing we reproduce a device. The
measurement requirement is the only thing that puts real fabrication tolerance, sidewall
roughness and coupler imbalance behind a number.

**Q3 (bridge).** A candidate passes every gate and scores highest in its role, but one of its
numbers contradicts another number in the same paper. Does that disqualify it — and what
happens to the contradictory number?

> No, it doesn't disqualify. The contradictory number should be analyzed and be traced to the
> source of discrepancy.

*Reference.* Correct, and the right distinction: the role survives, the number does not. To
make it operational — the number is **quarantined**, not repaired by guesswork. Neither side of
the contradiction is adopted until L3's arithmetic shows which value is self-consistent with
the rest of the paper. If neither is, and we need that number, we derive it ourselves and record
the paper's figure as contradictory. The contradiction goes into the evidence file with its
resolution traced, and it costs the candidate only through tie-break 2.
