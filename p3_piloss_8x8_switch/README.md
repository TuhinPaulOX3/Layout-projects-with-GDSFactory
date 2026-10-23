# P3: 8 x 8 thermo-optic PILOSS switch matrix

A full-die layout of an 8 x 8 Mach-Zehnder switch fabric in GDSFactory 9.45.0 (generic PDK), rebuilt forward from zero and checked on the exported GDS. Topology after Suzuki et al. [R1]: 64 thermo-optic switch elements and 49 waveguide crossings, 16 inputs west, 16 outputs east, 80 DC pads.

## Design at a glance

| Item | Value |
|---|---|
| Final file | `gds/final_P3_PILOSS_8x8.gds`, one top cell `die_frame_FL300_MY250_SW100_DNP3_PILOSS_8x8_TS100` |
| Die | 5187.57 x 2665.5 um (13.83 mm2) |
| Matrix | 4187.57 x 753.75 um (3.16 mm2), 22.8 % of the die |
| Elements / crossings | 64 / 49 (8 stages, stage pitch 552.51 um) |
| Switch element | `mzi2x2_2x2_phase_shifter`, directional couplers (gap 0.236 um, length 20 um), `length_x` 200 um |
| Optical I/O | 32 edge couplers (16 per side) at 127 um pitch, 300 um fan-out |
| Electrical | 80 pads (40 north, 40 south), 64 signal nets, 8 ground nets, 128 heater terminals |
| Cells / ports | 84 cells, 624 stored ports |

## Architecture

`switch_element` and `crossing_cell` are tiled into `column` (8 elements, 7 crossings). `matrix` joins 7 columns and a bare 8th stage of elements. `optical_assembly` adds the two edge-coupler arrays and fan-out bundles. `metal_routing` places the pad rows outside the fan-out band and routes the heater nets (signals by `route_bundle`, grounds as a per-stage daisy chain). `die_frame` wraps the core in saw streets and the die name.

## Repository layout

```
p3_piloss_8x8_switch/
  src/     cells.py, export_final.py, verify.py, drc.py, lvs.py,
           p3_generic_drc.lydrc, p3_drc_results.rdb, klayout_tech/
  gds/     final_P3_PILOSS_8x8.gds
  docs/    P3_Reference_Document.docx
  notebooks/
```

## Rebuild

Run from a fresh process, inside `src/`, in the `photonics` environment:

```
python export_final.py
python verify.py
python drc.py
python lvs.py
```

`verify.py`, `drc.py` and `lvs.py` read the exported GDS and do not import `cells.py`. `drc.py` needs KLayout's desktop executable at the path set in the script.

## Results

| Check | Result |
|---|---|
| `export_final.py` | one top cell, 624 ports |
| `verify.py` | 8 chunks pass: layers, area overlap, 80 pads / 72 M3 regions, 128 terminals, optical regions, device counts, path graph, stored ports |
| `drc.py` | 0 violations on 6 generic rules (WG, M3, M2 width and space); each rule fires on a file built to fail |
| `lvs.py` | 64 signal nets (1 pad, 1 terminal), 8 ground nets (2 pads, 8 terminals); all 80 pads and 128 terminals connected |

## Scope of the claims

DRC uses generic-PDK values, not a foundry deck. LVS is electrical connectivity only, with no golden netlist and no optical LVS. `verify.py` checks are fingerprints of this design. A pass means the written assertions hold, not that the layout is correct. No loss, crosstalk or speed is simulated.

## Known limitations

1. Crossings per path are not uniform: of 4096 traced paths only 57.8 % see 7 crossings (outer-row straight links skip one).
2. Route-to-pad junctions abut edge to edge with zero overlap.
3. No monitor photodiodes, terminations or test structures; only the die name is drawn, no pad labels.
4. Zero drive is the cross state (8 vs 56 cells powered); static power not optimised.
5. 32 edge couplers against the prompt's 16.
6. 438 M3 route pieces cross waveguide; loss not quantified. M3 minimum spacing 6.93 um against 10 um planned lane spacing.
7. Text layer is a raw tuple `(66, 0)`.

The full list is in section 7 of the reference document.

## References

- [R1] K. Suzuki et al., Opt. Express 22(4), 3887-3894 (2014), doi:10.1364/OE.22.003887
- [R2] L. Chen, Y.-K. Chen, Opt. Express 20(17), 18977-18985 (2012), doi:10.1364/OE.20.018977
- [R5] M. Johnson et al., Opt. Express 28(9), 12498-12507 (2020), doi:10.1364/OE.381304
- [R6] N. C. Harris et al., Opt. Express 22(9), 10487-10493 (2014), doi:10.1364/OE.22.010487

Full set R1 to R7 in the reference document, section 2.1.
