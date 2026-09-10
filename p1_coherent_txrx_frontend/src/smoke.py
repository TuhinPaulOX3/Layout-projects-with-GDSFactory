import gdsfactory as gf

gf.gpdk.PDK.activate()

c = gf.components.straight(length=10)
print("gdsfactory", gf.__version__)
print("cell:", c.name)
print("size:", c.xsize, "x", c.ysize)