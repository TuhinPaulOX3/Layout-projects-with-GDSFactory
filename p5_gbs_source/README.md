# Project 5: Xanadu X8-style Gaussian boson sampling source chip

N = 4 spatial modes (eight quantum modes), CORNERSTONE 300 nm silicon nitride
parameters, GDSFactory 9.45 generic PDK. Single die, 7978.712 x 2304.9 um.

## What is on the die

- 4 ring squeezers: width 0.90 um, group index 1.93398, FSR 200 GHz, R = 123.3556 um
- 4 AMZI pump filters of 3 stages each (delta L = L_ring / 6 = 129.178 um), all rejects terminated on chip
- a 1 x 4 pump splitter tree, a phase bank, and a 6-MZI Clements mesh
- 5 west and 13 east facet couplers (250 nm tips)
- 32 heaters, 77 pads (45 connected), one metal layer

## Running

From `p5_gbs_source/src`:

```bash
python export_final.py   # builds gds/final_P5_GBS_Source.gds from cells.py
python verify.py         # independent checks on the exported GDS
python drc.py            # self-check against CORNERSTONE MPW 9 numbers
python lvs.py            # connectivity against the design plan
```

Each check script reads the GDS only and prints PASS/FAIL lines, then a NOT CHECKED line.

## Verification results

| Script | Result |
|---|---|
| `verify.py` | 25 of 25 pass |
| `drc.py` | 7 checks pass; metal over waveguide and facet-to-edge distance are OPEN |
| `lvs.py` | 25 of 25 pass |

## Scope

- `drc.py` is a hand-written self-check against the CORNERSTONE MPW 9 design-rule numbers, applied to generic-PDK layers. The foundry deck was not run. This is not foundry sign-off.
- `lvs.py` is LVS-lite by geometric containment. There is no extracted netlist and no golden netlist.
- No optical performance is simulated. Mode solves (`src/mode_solve.py`) only set the design values.

## Known gaps

Facet-to-edge rule (ask the foundry); 85 metal-over-waveguide overlaps; zero-margin spots (M3 gap exactly 10 um, waveguide gap 250 nm at 63 MMI sites, 250 nm tips); terminator scatter at the 70 um taper unverified; ring-bus gap is a hand estimate; heater width and power unexamined; fourth phase heater kept (32 vs 31); AMZI delta L not independently measured. The full list is in section 7 of the reference document.

## Files

- `src/` cells.py, export_final.py, verify.py, drc.py, lvs.py, mode_solve.py
- `gds/final_P5_GBS_Source.gds` the final die
- `docs/P5_Reference_Document.docx` the reference document, plus the Step 1 to 3 notes and figures
