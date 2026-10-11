from pathlib import Path
import gdsfactory as gf
import klayout.db as kdb 

"""KLayout’s database module. It is a separate program from gdsfactory, 
with its own GDS reader. We use it at the end to open the finished file 
with a different tool than the one that wrote it. If KLayout can read it, 
the file really is a valid GDS."""

gf.gpdk.PDK.activate()

from cells import die_frame

OUT = Path(__file__).parent.parent / "gds" / "final_P2_WDM4.gds"
OUT.parent.mkdir(exist_ok=True)

die_frame().write_gds(OUT)

lay = kdb.Layout()
lay.read(str(OUT))
tops = lay.top_cells()
assert len(tops) == 1, [c.name for c in tops]

print("OK, one top cell:", tops[0].name, "| total cells:", lay.cells())