## Step 2 — T6: the couplers, and an error that phase cannot repair

Schematic: `p4_step2_T6.svg` (to be placed in `docs/figures/`).

### Theory

**Two ways to make a 50:50 2×2 coupler.**

- *Directional coupler:* two waveguides run close together; light leaks across over a length L. The ratio depends on the gap g, L and the wavelength.
- *MMI 2×2:* light passes through a wide multimode section; the input field repeats itself as an image at the output. Width W and length L set the ratio. Generic PDK `mmi2x2`: 25.5 × 2.5 µm (Step 0).
- Qualitatively, the directional coupler is more sensitive to fabrication error and to wavelength; the MMI is less sensitive, with a small excess loss. Which one this chip uses is a Step 4 decision.

**The error.** Both couplers of an MZI split 50+δ : 50−δ (δ as a fraction, 0.05 = 55:45). In the all-cross state (θ = 0) the unwanted (bar) port keeps a **leakage floor of 4δ²**, for two identical couplers, however θ is set. The all-bar state still reaches 1. Verified numerically against the matrix product C · diag(e^{iθ}, 1) · C.

| split | δ | floor 4δ² | in dB |
|---|---|---|---|
| 51 : 49 | 0.01 | 0.0004 | −34 |
| 52 : 48 | 0.02 | 0.0016 | −28 |
| 55 : 45 | 0.05 | 0.0100 | −20 |
| 60 : 40 | 0.10 | 0.0400 | −14 |

dB = 10 · log₁₀(power fraction). The more negative number is the better one, because it means less leakage.

**Why θ and φ cannot repair it.** They add a phase to a signal; they never change how much power a coupler sends down each path. The error is in the amplitude, so no phase setting reaches below the floor. Every block has this limit, so some unitaries fall outside what the chip can reach. T3's count assumed each block could reach the full range 0 to 1.

**What the layout can and cannot do.** The imbalance is a fabrication outcome. The GDS holds only the geometry that sets it (coupler type, gap or width, length). The layout's control is that choice and keeping the two couplers of an MZI identical. The mesh-level effect of many such blocks comes from the literature (Step 3).

### Questions, my answers, reference answers

**Q1 (recall).** In the all-cross state, what sets the lowest power the unwanted port can reach? Why can neither θ nor φ lower it?

My answer: In the all-cross state, the uneven splitting ratio (δ) of the coupler sets the lowest power the unwanted port can reach. The unwanted port keeps a leakage floor of 4δ². θ and φ add a phase to a signal. They never change how much power a coupler sends down each path. The error is in the amplitude, so no phase setting gets below the floor.

Reference: The splitting-ratio error δ of the couplers sets a floor of 4δ² (two identical couplers). Phase shifters change phase, not amplitude, so they cannot lower it.

**Q2 (application).** Couplers split 53:47 (δ = 0.03). Leakage fraction and dB? Better or worse than 52:48?

My answer: 4 × (0.03)² = 0.0036, −24.4369749923 dB, approximately −25 dB, better than 52:48 split. (After a hint on the conversion: dB = 10 · log₁₀ of the power fraction.)

Reference: 4δ² = 0.0036, i.e. 0.36 % leakage, 10 · log₁₀(0.0036) = −24.4 dB (rounds to −24, not −25). It is **worse** than 52:48 (0.0016, −28 dB): a larger imbalance gives a higher floor, and a floor of −24 dB is more leakage than −28 dB. Correction made after grading: the first reading of "better" was wrong.

**Q3 (bridge).** A heater warms the waveguide and changes the phase of the light in it. Two heaters sit side by side. What do you expect a heater to do to the phase in its neighbour's waveguide?

My answer: It'll affect its operation via unwanted thermal crosstalk.

Reference: Heat spreads sideways, so a heater shifts the phase of neighbouring waveguides a little as well. Phases then interact: setting one changes the others, and the chip cannot be programmed one phase at a time without allowing for it. Size, dependence and layout consequence are T7.
