# Project 4: 8 x 8 Clements Rectangular MZI Mesh

A full-die layout of an 8-mode universal linear optical processor: a rectangular, nearest-neighbour mesh of Mach-Zehnder interferometers (MZIs), built in GDSFactory 9.45 on the generic PDK. Edge-coupled on a 127 µm fibre pitch, with thermo-optic heaters fanned out to 80 pads.

Full write-up: `docs/P4_Reference_Document.docx`.

## Design at a glance

| Item | Value |
|---|---|
| Architecture | Clements rectangular mesh, N = 8 |
| MZIs / couplers / heaters | 28 / 56 / 56 (θ and φ in every MZI; no D column) |
| Columns | 8, with 4, 3, 4, 3, 4, 3, 4, 3 MZIs |
| Waveguide crossings | 0 |
| Optical paths | 4 to 8 MZIs per path (not uniform) |
| Wire pitch | 127 µm (fibre pitch), arms ±63.5 µm |
| Column pitch | 994.55 µm |
| Matrix | 7972.3 x 900 µm (7.18 mm², 44.5 % of die) |
| Die | 8572.3 x 1880 µm (16.1 mm²) |
| Optical I/O | 8 edge couplers west, 8 east |
| Electrical | 80 pads (40 north, 40 south), 56 signal nets, 16 ground chains, 112 heater terminals |

## Architecture

- `coupler2x2`: PDK MMI 2x2 with exposed geometry (25.5 x 2.5 µm).
- `heater_section`: waveguide with metal heater, length 200 µm in the MZI.
- `unit_cell`: one MZI, θ heater on the top arm, φ heater on the bottom output (789.1 x 138 µm).
- `single_column`: 4 or 3 units on the 127 µm wire pitch.
- `matrix`: 8 columns tiled port to port.
- `optical_io`, `pad_row`: edge couplers and pad rows.
- `assembly`: matrix, edge couplers and pad rows.
- `electrical_routing`: M3 fan-out from heater terminals to pads.
- `die_frame`: street, margin, die name.

## Repository layout

```
p4_clements_mesh/
  src/       cells.py, export_final.py, verify.py, drc.py, lvs.py,
             p4_generic_drc.lydrc, p4_drc_results.rdb
  gds/       final_P4_Clements_8x8.gds
  notebooks/ step-by-step build notebook
  docs/      P4_Reference_Document.docx, P4_Step2_notes.md
```

## Rebuild and check

```bash
cd p4_clements_mesh
python src/export_final.py   # writes gds/final_P4_Clements_8x8.gds
python src/verify.py         # geometry and structure checks
python src/drc.py            # generic-PDK DRC (needs KLayout desktop executable)
python src/lvs.py            # electrical connectivity extraction
```

`verify.py`, `drc.py` and `lvs.py` read the exported GDS only.

## Results

| Check | Result |
|---|---|
| export_final.py | One top cell, 8572.3 x 1880 µm, 24 ports |
| verify.py (8 chunks) | All pass: 28 units in the 4,3 pattern, one waveguide region with 8 fibre positions per face, overlaps only inside ground chains, paths of 4 to 8 MZIs |
| drc.py (7 chunks) | 0 violations on 6 generic rules; self-test fires each rule once |
| lvs.py (3 chunks) | 80 nets; 56 signal nets (1 pad, 1 terminal), 16 ground chains, 8 spare pads |

A pass means no violation of the checks as written.

## Scope

- DRC uses generic values (waveguide width/space 0.15 µm; M2 and M3 width 1.0 µm, space 1.5 µm). It is not a foundry deck.
- LVS is electrical only, with no golden netlist and no optical check.
- Loss, fidelity and phase accuracy are not simulated.

## Known limitations

- Route-to-pad and route-to-terminal junctions are edge contacts (72 pad ends and 100 terminal ends at 0.0 µm² overlap; 12 terminal ends at 110 µm²). A patch was tested and not applied.
- M3 lies over waveguide: 112 terminal stacks (616 µm²), 204 crossings, 36 runs along the waveguide (2466.1 µm). Not quantified.
- No thermal isolation.
- N = 8 is fixed in `matrix`, `optical_io` and `electrical_routing`.
- Parameters are not forwarded from `unit_cell` up to `assembly` (heater length cannot be set from the top).
- No D column, delay compensation or test structures; no pad or port labels.
- Heater length 200 µm against a PDK default of 320 µm is an open decision.

See section 7 of the reference document for the full list.

## References

- Taballione et al., Mater. Quantum Technol. 1, 035002 (2021): primary reference (12-mode mesh).
- Clements et al., Optica 3, 1460 (2016): rectangular mesh design.
- Reck et al., Phys. Rev. Lett. 73, 58 (1994): triangular mesh.
