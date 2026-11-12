# Photonic Layout Portfolio

Silicon photonics IC layouts built in GDSFactory (v9.45, generic PDK),
reproducing published circuit architectures at layout level.

## Projects

| # | Circuit | Domain | Status |
|---|---------|--------|--------|
| 1 | Dual-polarization IQ coherent transceiver front-end | Telecom | Complete |
| 2 | 4-channel O-band WDM transceiver (400GBASE-FR4), full die | Telecom | Complete |
| 3 | 8 x 8 thermo-optic PILOSS switch matrix, full die | Telecom (Switching) | Complete |
| 4 | 8 x 8 Clements rectangular MZI mesh, full die | Quantum / linear optics | Complete |
| 5 | 4-mode Gaussian boson sampling source chip (ring squeezers, AMZI pump filters, Clements mesh), full die | Quantum/photonic source | Complete

## Running

```bash
conda env create -f environment.yml
conda activate photonics
python p1_coherent_txrx_frontend/src/assembly.py
python p2_wdm4_transceiver/src/export_final.py
python p3_piloss_8x8_switch/src/export_final.py
python p4_clements_mesh/src/export_final.py
python p5_gbs_source/src/export_final.py
```

## Structure

Each project folder contains:

- `src/` — importable modules; the deliverable
- `notebooks/` — exploratory build work
- `gds/` — final die
- `docs/` — reference document (for example `p2_wdm4_transceiver/docs/P2_Reference_Document.docx`)

P2 also has its own README with verification results and scope:
p2_wdm4_transceiver/README.md,
p3_piloss_8x8_switch/README.md
p4_clements_mesh/README.md
p5_gbs_source/README.md