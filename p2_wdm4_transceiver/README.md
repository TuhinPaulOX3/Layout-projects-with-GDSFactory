# P2: 4-Channel WDM Transceiver (400GBASE-FR4)

A full-die layout of a four-lane O-band CWDM transceiver, built programmatically in
GDSFactory 9.45.0 on the generic PDK. Four modulators, a Mach-Zehnder lattice
multiplexer and demultiplexer, four germanium detectors, edge-coupled fibre I/O, DC and
RF pads, and a dicing frame, all generated from parametric Python cells.

![layout](docs/layout.png)  <!-- optional: add a screenshot of the final GDS -->

## Design at a glance

| | |
|---|---|
| Lane plan | 1271 / 1291 / 1311 / 1331 nm, 20 nm spacing, 53.125 GBd PAM4 per lane |
| Die | 4480 x 2830.2 um, single top cell `die_frame_M100` |
| Hierarchy | 268 cells, 67 exposed ports |
| Modulators | 4 Mach-Zehnder, pn-depletion arms (2000 um), thermal bias heater per arm, travelling-wave electrode geometry with GSG pads and on-chip termination |
| Mux / demux | Binary MZI lattice tree: one interleaver (FSR 40 nm) and two splitters (FSR 80 nm), a heater on every stage |
| Detectors | 4 germanium photodiodes |
| Optical I/O | Edge couplers, 127 um pitch (16 west, 2 east) |
| Pads | 96: 42 north and 42 south DC pads, 12 RF pads |

The group index (n_g = 4.3276 for a 400 x 220 nm strip at 1301 nm) comes from a
finite-element mode solve, not from the literature, because published values are for
C-band or nitride. Every path imbalance is derived from it:
`delta_L = wavelength^2 / (n_g * FSR)`.

## Architecture

```
TRANSMIT   4 edge couplers -> modulator bank (4 MZM) -> mux tree -> edge coupler
RECEIVE    edge coupler -> demux tree -> detector bank (4 Ge photodiodes)

mux tree   in -- interleaver (FSR 40 nm) --+-- splitter A (FSR 80 nm) -> ch1, ch3
                                           +-- splitter B (FSR 80 nm) -> ch2, ch4
```

## Repository layout

```
src/cells.py          every cell, from constants and cross-sections to the die frame
src/export_final.py   builds the die in a fresh process and writes gds/final_P2_WDM4.gds
src/verify.py         structural checks on the exported GDS
src/drc.py            design-rule check (KLayout batch mode)
src/lvs.py            netlist extraction and connectivity check
gds/                  final_P2_WDM4.gds (the file all checks read)
docs/                 reference document
```

## Rebuild and check

Requires the conda environment in the repository root (`environment.yml`: Python 3.11,
gdsfactory 9.45.0, gplugins, klayout). Run from `p2_wdm4_transceiver/`:

```
python src/export_final.py    # writes gds/final_P2_WDM4.gds, one top cell
python src/verify.py          # prints "verify(): all checks passed"
python src/drc.py             # needs KLayout's desktop executable; set KLAYOUT in the script
python src/lvs.py             # prints the circuit list, then the netlist assertion
```

The final GDS is written only by `export_final.py`, in a fresh process, so it always
reflects the committed `cells.py`. The three check scripts read that file with KLayout and
never import `cells.py`, so a mistake in a cell cannot hide inside a check.

## Verification results

| Check | Result |
|---|---|
| `verify.py` | Router error layer empty. Overlap only on the four layers where it is expected. 96 pads in 96 separate metal regions. 29 used pads reach 36 device terminals as designed. 20 waveguide regions, 4 closed modulator loops. 268 cells, 67 ports. |
| `drc.py` | 24 findings, all one rule (waveguide width 0.15 um): corner-angle artifacts on the inner ends of the 12 unused edge couplers (89.94 deg against a 90 deg limit; the waveguide there is 0.4 um wide). Accepted and asserted in code. 0 M3 violations. |
| `lvs.py` | 29 routing nets, exactly one pad each. 28 nets reach one terminal and one net (the shared modulator-heater return, DC_N25) reaches eight. |

**Scope.** The DRC deck uses generic-PDK values (waveguide 0.15 um width and space, M3
1.0 um width and 1.5 um space), not a foundry deck, and checks only those two layers. The
LVS check covers electrical connectivity only: it confirms the pattern of connections, not
which pad drives which device, and it does not check optical connectivity.

## Known limitations

- The travelling-wave electrode is geometry only: no impedance or velocity-match model.
- Coupler splitting ratios and MMI behaviour at 1301 nm are not simulated (3 dB assumed).
- Termination resistors use an assumed sheet resistance of 2.0 ohm/sq.
- Thirty-six metal-over-waveguide crossings exist; their loss is not quantified.
- Eight modulator heaters share one return pad; its current capacity is not checked.
- Monitor taps and test structures are not included.

Details, the cell-by-cell build, and a full build log are in
[`docs/P2_Reference_Document.docx`](docs/P2_Reference_Document.docx).

## References

- Horst et al., Opt. Express 21(10), 11652 (2013): cascaded MZI lattice filters
- Gao et al., Opt. Express 25(11), 12260 (2017): four-channel O-band (de)multiplexers
- El-Fiky et al., Opt. Express 27(7), 10258 (2019): 400 Gb/s O-band silicon transmitter
- IEEE 802.3cu / 400GBASE-FR4 lane plan