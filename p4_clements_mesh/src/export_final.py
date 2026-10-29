from pathlib import Path

import klayout.db as kdb

from cells import die_frame

OUT_FILE = Path(__file__).resolve().parent.parent/ "gds" / "final_P4_Clements_8x8.gds"

def main() -> None:

    OUT_FILE.parent.mkdir(exist_ok=True)

    top = die_frame()
    top.write_gds(OUT_FILE)

    layout = kdb.Layout()
    layout.read(str(OUT_FILE))
    tops = layout.top_cells()
    assert len(tops) == 1, f"expected one top cell, found {len(tops)}"

    print("written "  , OUT_FILE)
    print("top_cell " , tops[0].name)
    print("size (um) ", round(top.xsize, 2), "x", round(top.ysize, 2))
    print("ports  "   , len(top.ports))

if __name__ == "__main__":
    main()
