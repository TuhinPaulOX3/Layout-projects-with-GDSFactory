from pathlib import Path

import gdsfactory as gf
import kfactory as kf

from cells import die_frame

gf.gpdk.PDK.activate()

OUT = Path(__file__).resolve().parent.parent/ "gds" / "final_P3_PILOSS_8x8.gds"

chip = die_frame()
OUT.parent.mkdir(exist_ok=True)
chip.write_gds(OUT)

layout = kf.kdb.Layout()
layout.read(str(OUT))
tops = layout.top_cells()
assert len(tops) == 1, f"expected 1 top cell, found {len(tops)}"

print("wrote", OUT)
print("top cell:", tops[0].name)
print("size (um):", round(chip.xsize, 2), round(chip.ysize, 2))
print("ports:", len(chip.ports))
print("export_final: one top cell - OK")