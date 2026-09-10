# Photonic Layout Portfolio

Silicon photonics IC layouts built in GDSFactory (v9.45, generic PDK),
reproducing published circuit architectures at layout level.

## Projects

| # | Circuit | Domain | Status |
|---|---------|--------|--------|
| 1 | Dual-polarization IQ coherent transceiver front-end | Telecom | in progress |

## Running

```bash
conda env create -f environment.yml
conda activate photonics
python p1_coherent_txrx_frontend/src/assembly.py
```

## Structure

Each project folder contains:

- `src/` — importable modules; the deliverable
- `notebooks/` — exploratory build work
- `gds/` — final die
- `docs/` — reference document