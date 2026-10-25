import gdsfactory as gf

gf.gpdk.PDK.activate()
print("gdsfactory", gf.__version__)
print("pdk       ", gf.get_active_pdk().name)

c = gf.components.mmi2x2()
print("mmi2x2    ", c.xsize, "x", c.ysize, "um")
c.pprint_ports()

c = gf.components.straight_heater_metal()
print("heater_metal    ", c.xsize, "x", c.ysize, "um")
c.pprint_ports()

LAYER = gf.get_active_pdk().layers
print("\nlayer map  ", type(LAYER).__name__)

for name in sorted(dir(LAYER)):
    if name.startswith("_"):
        continue
    if "TEXT" in name.upper() or "LABEL" in name.upper():
        m = getattr(LAYER, name)
        print("  ", name, "->", repr(m),
              "| layer:", getattr(m, "layer", "?"),
              "| datatype:", getattr(m, "datatype", "?"))