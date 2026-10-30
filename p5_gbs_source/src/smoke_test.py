import gdsfactory as gf

gf.gpdk.PDK.activate()
pdk = gf.get_active_pdk()
print("pdk:", pdk.name, "| gdsfactory:", gf.__version__)

from pathlib import Path

GDS_DIR = Path(__file__).resolve().parent.parent / "gds"


def report(name, c):
    print(f"{name:22s} {c.dxsize:8.3f} x {c.dysize:8.3f} um   ports: {len(c.ports)}")
    for p in c.ports:
        print(f"    {p.name:6s} {p.dcenter[0]:9.3f} {p.dcenter[1]:9.3f}  "
              f"{p.orientation:6.1f} deg  {p.layer_info.name}")
    path = GDS_DIR / f"smoke_{name}.gds"
    c.write_gds(path)
    print(f"    wrote {path}")


ring = gf.components.ring(radius=50.0, width=0.5, layer="WG")
report("ring", ring)

mmi = gf.components.mmi2x2(cross_section="strip")
report("mmi2x2", mmi)

heater = gf.components.straight_heater_metal(length=100.0)
report("heater", heater)

print("smoke test done")