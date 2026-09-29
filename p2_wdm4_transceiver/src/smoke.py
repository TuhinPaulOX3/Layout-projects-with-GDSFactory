from pathlib import Path

import gdsfactory as gf

import p2_wdm4_transceiver.src as src

gf.gpdk.PDK.activate()
c = gf.components.straight(length=10)
print(gf.__version__, c.name, c.xsize)
print(len(gf.get_active_pdk().cells), "cells")

GDS_DIR = Path(src.__file__).parent.parent / "gds"
print("gds dir:", GDS_DIR, GDS_DIR.is_dir())