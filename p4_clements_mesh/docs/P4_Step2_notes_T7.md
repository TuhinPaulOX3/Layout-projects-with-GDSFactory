## Step 2 — T7: the thermo-optic phase shifter, and why the wiring sets the die

Schematic: `p4_step2_T7.svg` (to be placed in `docs/figures/`).

### Theory

**The heater.** A metal strip above the waveguide warms it. Silicon's refractive index rises with temperature, so the light picks up phase: Δφ = 2π · (dn/dT) · ΔT · L / λ. A full 2π needs **ΔT · L = λ / (dn/dT) ≈ 1.55 µm / 1.8×10⁻⁴ K⁻¹ ≈ 8600 µm·K**. dn/dT ≈ 1.8×10⁻⁴ K⁻¹ is an approximate textbook value for silicon near 1550 nm; the generic PDK draws the heater but does not model heat, so the number is not in the GDS.

| heater length L | 100 µm | 150 µm | 200 µm | 300 µm | 400 µm |
|---|---|---|---|---|---|
| ΔT for 2π | 86 K | 57 K | 43 K | 29 K | 22 K |
| ΔT for π | 43 K | 29 K | 22 K | 14 K | 11 K |

To first order the electrical power for a π shift does not depend on L: a longer heater needs a lower ΔT but loses more heat. The heater length is a Step 4 decision.

**Thermal crosstalk.** Heat does not stop at the edge of the heater. With heater A on and heater B off, waveguide B still warms, so its phase moves though nothing touched it. Closer rows: more crosstalk. Farther rows: less crosstalk, more area. The effect is linear, so a real chip measures it as a matrix and corrects in software (calibration, not layout).

**Why the wiring sets the die.**

- At N = 8: 64 heaters (56 in the MZIs, 8 in D). 2 × 64 = 128 terminals if nothing is shared; 65 or more pads if returns are shared; 57 to 112 if D is not built.
- Pads grow as N², the edge available for them as N. There is always a crossover N beyond which pads, not optics, set the die.
- On one metal layer two leads cannot cross: overlap is connection. Every net passing a column needs its own lane, so lanes widen the columns and the pads fill the edge.
- Chain: two phases per MZI → every phase is a heater → every heater needs its own signal net → one metal layer, nets cannot cross, each gets a lane → lanes widen the columns, pads fill the edge.

Whether the wiring or the optics sets the die at N = 8 is a measurement (Step 4). Pad pitch and column pitch are not chosen here.

### Questions, my answers, reference answers

**Q1 (recall).** What ΔT · L does a 2π shift need, and to first order how does the power for a π shift change when you make the heater longer?

My answer: A full 2π needs ΔT · L ≈ 8600 µm·K. To first order the electrical power for a π shift does not depend on L, since a longer heater loses more heat.

Reference: ΔT · L ≈ 8600 µm·K. Power for π is independent of L to first order.

**Q2 (application).** 200 µm heater: ΔT for π? If doubled to 400 µm: ΔT for π, and the electrical power to first order?

My answer: "43 K, 21.5 K, unchanged." After a prompt about which values belonged where and the missing 400 µm number: "10.75K".

Reference: 8600 / (2 × 200) = 21.5 K for π at 200 µm (43 K is the 2π figure). At 400 µm: 10.75 K, since doubling L halves ΔT. Power unchanged to first order.

**Q3 (bridge).** Pads grow as N², the edge as N. At N = 8, 64 heaters. Name the two lengths to measure to decide whether the optics or the wiring sets the die.

My answer: The optics sets the length, the wiring sets the fanout region and hence the height.

Reference: Partly right. The optics sets the mesh length and the fan-out takes height, but the wiring also competes for the length when pads sit along the edges parallel to the light. The two lengths: (1) the edge length available, i.e. the mesh length = columns × column pitch; (2) the pad row length needed = number of pads × pad pitch. If (2) exceeds (1) the wiring sets the die length; otherwise the optics does and the fan-out only adds height. Assumes pads on those edges, a Step 4 decision.
