from pathlib import Path
import gdsfactory as gf
import klayout.db as kdb
from gplugins.klayout.get_netlist import get_l2n

gf.gpdk.PDK.activate()

HERE = Path(__file__).resolve().parent
GDS  = HERE.parent / "gds" / "final_P2_WDM4.gds"
TECH_DIR = HERE / "klayout_tech"
TECH_DIR.mkdir(exist_ok=True)

pdk = gf.get_active_pdk()
pdk.klayout_technology.write_tech(TECH_DIR)

print(pdk.klayout_technology.connectivity)
print(sorted(p.name for p in TECH_DIR.rglob("*")))

# python %USERPROFILE%\Layout-Portfolio-with-GDSFactory\photonic-layout-portfolio\p2_wdm4_transceiver\src\lvs.py

l2n = get_l2n(
    gdspath = str(GDS),
    klayout_tech_path=str(TECH_DIR / "tech.lyt"),
    include_labels=True,
)

netlist = l2n.netlist()
print("circuits:", netlist.top_circuit_count())

for circuit in netlist.each_circuit():
    n_nets = sum(1 for _ in circuit.each_net())
    print(f"{circuit.name:40s} pins={circuit.pin_count():3d} nets={n_nets:3d}")

mr = netlist.circuit_by_name("metal_routing_YS200")
sizes = sorted(net.subcircuit_pin_count() for net in mr.each_net())
print(len(sizes), sizes)


from collections import Counter

big = None
for net in mr.each_net():
    if big is None or net.subcircuit_pin_count() > big.subcircuit_pin_count():
        big = net

kinds = Counter()
for ref in big.each_subcircuit_pin():
    kinds[ref.subcircuit().circuit_ref().name] += 1

for name, n in kinds.most_common():
    print(n, name)

pad_pins = []
opt_pins = []
for net in mr.each_net():
    p = 0
    o = 0
    for ref in net.each_subcircuit_pin():
        cname = ref.subcircuit().circuit_ref().name
        if cname.startswith("dc_pad_array"):
            p += 1
        elif cname.startswith("optical_assembly"):
            o += 1
    pad_pins.append(p)
    opt_pins.append(o)

print("pad pins per net:", sorted(set(pad_pins)))
print("optical pins per net:", sorted(opt_pins))

assert set(pad_pins) == {1}, "a net has zero or several pads"
assert sorted(opt_pins) == [1] * 28 + [8], "terminal pattern differs from design"
print("lvs(): pad-to-terminal pattern matches the design")