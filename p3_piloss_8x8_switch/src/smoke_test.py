import gdsfactory as gf

gf.gpdk.PDK.activate()
print("gdsfactory", gf.__version__)
print("pdk       ", gf.get_active_pdk().name)

c = gf.components.mmi2x2()
print("mmi2x2    ", c.xsize, "x", c.ysize, "um")
c.pprint_ports()