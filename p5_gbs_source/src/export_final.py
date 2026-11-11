from pathlib import Path

import kfactory as kf

import cells

OUT = Path(__file__).resolve().parent.parent / "gds" / "final_P5_GBS_Source.gds"


def main():
    top = cells.die_frame()
    OUT.parent.mkdir(exist_ok=True)
    top.write_gds(str(OUT))

    # Read the file back, so the numbers below come from the file and not from memory.
    layout = kf.KCLayout("readback")
    layout.read(str(OUT))
    tops = list(layout.top_cells())
    assert len(tops) == 1, f"expected one top cell, found {len(tops)}: {[t.name for t in tops]}"

    box = tops[0].dbbox()
    print("file      :", OUT)
    print("top cell  :", tops[0].name)
    print("size (um) :", round(box.width(), 3), "x", round(box.height(), 3))
    print("ports     :", len(top.ports), "(counted on the built cell; the GDS file does not store ports)")


if __name__ == "__main__":
    main()