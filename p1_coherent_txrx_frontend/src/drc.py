"""
drc.py — DRC deck generation and execution for the P1 coherent transceiver.

Requires: gplugins[klayout], and a standalone KLayout install with a known
executable path (KLAYOUT_EXE below).
"""

import subprocess
from pathlib import Path

from gplugins.klayout.drc import write_drc
from gplugins.klayout.drc import count_drc

KLAYOUT_EXE = r"C:\Users\tuhin\AppData\Roaming\KLayout\klayout_app.exe"


def write_p1_drc_deck(filepath: str) -> str:
    """Writes the P1 DRC rules deck (WG and M3 width/space rules).

    The generated deck is GUI-oriented by default (no source/report wiring
    for batch mode). This function patches in batch-mode support so it can
    be run headlessly via run_drc().
    """
    rules = [
        write_drc.check_width(value=0.15, layer="WG"),
        write_drc.check_space(value=0.15, layer="WG"),
        write_drc.check_width(value=1.0, layer="M3"),
        write_drc.check_space(value=1.5, layer="M3"),
    ]

    from gdsfactory.gpdk import LAYER

    deck_path = write_drc.write_drc_deck_macro(
        rules=rules,
        layers=LAYER,
        name="p1_generic_drc",
        filepath=filepath,
    )

    # patch in batch-mode source/report wiring
    text = Path(deck_path).read_text()
    text = text.replace(
        'report("p1_generic_drc DRC")',
        'source($input)\nreport("p1_generic_drc DRC", $output)',
    )
    Path(deck_path).write_text(text)

    return deck_path


def run_drc(deck_path: str, gds_path: str, rdb_path: str) -> dict[str, int]:
    """Runs a DRC deck against a GDS in KLayout batch mode, returns violation counts."""
    cmd = [
        KLAYOUT_EXE, "-b", "-r", deck_path,
        "-rd", f"input={gds_path}",
        "-rd", f"output={rdb_path}",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"DRC run failed:\n{result.stdout}\n{result.stderr}")

    return count_drc.count_drc(rdb_path=rdb_path)