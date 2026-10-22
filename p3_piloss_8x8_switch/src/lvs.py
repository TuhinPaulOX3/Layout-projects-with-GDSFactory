"""lvs.py - electrical connectivity extraction of gds/final_P3_PILOSS_8x8.gds.

Scope: KLayout extracts nets from the exported polygons using the generic PDK's own
connectivity (doped contact -> M1 -> M2 -> M3 through named vias). Electrical only.
There is no golden netlist to compare against and no optical LVS: optical connectivity
is checked in verify.py by region counts and the path graph. A pass means the written
assertions hold, not that the layout is correct.
"""
from pathlib import Path

import gdsfactory as gf
from gplugins.klayout.get_netlist import get_l2n

gf.gpdk.PDK.activate()

HERE = Path(__file__).resolve().parent
GDS = HERE.parent / "gds" / "final_P3_PILOSS_8x8.gds"
TECH_DIR = HERE / "klayout_tech"
TECH_DIR.mkdir(exist_ok=True)

# ---- Chunk 1: technology files and extraction ----
pdk = gf.get_active_pdk()
pdk.klayout_technology.write_tech(TECH_DIR)
print("connectivity defined by the PDK (layer, via, layer):")
for connection in pdk.klayout_technology.connectivity:
    print("   ", connection)
print("technology files:", sorted(p.name for p in TECH_DIR.rglob("*") if p.is_file()))

l2n = get_l2n(
    gdspath=str(GDS),
    klayout_tech_path=str(TECH_DIR / "tech.lyt"),
    include_labels=True,
)
netlist = l2n.netlist()
circuit_count = sum(1 for _ in netlist.each_circuit())
print("circuits extracted:", circuit_count)
print("circuits with no parent (top circuits):", netlist.top_circuit_count())
assert circuit_count > 0, "extraction produced no circuits"
print("lvs chunk 1: technology written, extraction ran - OK")


# ---- Chunk 2: list the circuits and name the three top ones ----
MARKERS = ["optical_assembly", "metal_routing", "switch_element", "crossing_cell",
           "crossing45", "crossing", "edge_coupler", "pad_row", "matrix", "column",
           "straight", "bend_euler", "bezier", "taper", "coupler", "mzi", "pad",
           "text", "die"]
groups = {}
for circuit in netlist.each_circuit():
    prefix = circuit.name
    for marker in MARKERS:
        if circuit.name.startswith(marker):
            prefix = marker
            break
    entry = groups.setdefault(prefix, [0, 0, 0, 0])
    entry[0] += 1
    entry[1] += circuit.pin_count()
    entry[2] += sum(1 for _ in circuit.each_net())
    entry[3] += sum(1 for _ in circuit.each_subcircuit())
print(f"{'cell-name prefix':18s} {'circuits':>8s} {'pins':>6s} {'nets':>6s} {'subcircuits':>12s}")
for prefix in sorted(groups):
    e = groups[prefix]
    print(f"{prefix:18s} {e[0]:8d} {e[1]:6d} {e[2]:6d} {e[3]:12d}")
print()

parentless = []
for circuit in netlist.each_circuit():
    if not circuit.has_refs():
        parentless.append(circuit)
        print("no parent:", circuit.name[:60], " pins =", circuit.pin_count(),
              " nets =", sum(1 for _ in circuit.each_net()),
              " children =", sum(1 for _ in circuit.each_subcircuit()))
empty = [c.name for c in netlist.each_circuit() if sum(1 for _ in c.each_net()) == 0]
print("circuits with no nets:", empty)

parentless_prefixes = sorted(c.name.split("_")[0] for c in parentless)
assert parentless_prefixes == ["die", "metal", "text"], parentless_prefixes
assert not any(c.name.startswith("die_frame") for c in netlist.each_circuit()), \
    "the top cell has no shapes of its own, so it should have no circuit"
assert empty == [], empty
print("lvs chunk 2: three top circuits (metal_routing, die frame street cell, label text); "
      "die_frame itself has no circuit - OK")


# ---- Chunk 3: what the nets of metal_routing are made of ----
routing = netlist.circuit_by_name("metal_routing_FL300_PG50")
print("child instances of metal_routing, by circuit prefix:")
child_counts = {}
for sub in routing.each_subcircuit():
    kind = sub.circuit_ref().name.split("_")[0]
    if sub.circuit_ref().name.startswith("pad_row"):
        kind = "pad_row"
    if sub.circuit_ref().name.startswith("optical_assembly"):
        kind = "optical_assembly"
    child_counts[kind] = child_counts.get(kind, 0) + 1
for kind in sorted(child_counts):
    print(f"   {kind:18s} {child_counts[kind]}")


def kind_of(sub):
    name = sub.circuit_ref().name
    if name.startswith("pad_row"):
        return "pad_row"
    if name.startswith("optical_assembly"):
        return "optical_assembly"
    return "routing piece"


profiles = {}
for net in routing.each_net():
    tally = {"pad_row": 0, "optical_assembly": 0, "routing piece": 0}
    for pin in net.each_subcircuit_pin():
        tally[kind_of(pin.subcircuit())] += 1
    key = (net.subcircuit_pin_count(), tally["pad_row"], tally["optical_assembly"], tally["routing piece"])
    profiles[key] = profiles.get(key, 0) + 1
print()
print("nets by profile:  total pins | pad_row pins | optical_assembly pins | routing-piece pins")
for key in sorted(profiles):
    print(f"   {profiles[key]:3d} nets:  {key[0]:3d} | {key[1]} | {key[2]} | {key[3]}")
print("nets in metal_routing:", sum(profiles.values()))
print("lvs chunk 3: pin tally per net printed (nothing asserted yet)")

# ---- Chunk 4: assert the pad-to-terminal pattern ----
# Design constants typed here (from the 8x8 structure, not from cells.py):
#   64 elements -> 64 signal nets, each with one pad and one heater terminal;
#   8 stages    -> 8 ground nets, each with two pads (north and south) and the
#                  eight stage terminals that share the return.
signal_nets = 0
ground_nets = 0
pad_pins_total = 0
assembly_pins_total = 0
other = []
for key in profiles:
    total, pads, assembly, pieces = key
    count = profiles[key]
    pad_pins_total += pads * count
    assembly_pins_total += assembly * count
    if (pads, assembly) == (1, 1):
        signal_nets += count
    elif (pads, assembly) == (2, 8):
        ground_nets += count
    else:
        other.append(key)
print("signal nets (1 pad, 1 terminal pin):", signal_nets)
print("ground nets (2 pads, 8 terminal pins):", ground_nets)
print("pad pins in total:", pad_pins_total, " assembly pins in total:", assembly_pins_total)
assert other == [], f"nets with an unexpected pad/terminal pattern: {other}"
assert signal_nets == 64, signal_nets
assert ground_nets == 8, ground_nets
assert pad_pins_total == 80, "every one of the 80 pads must sit on a net"
assert assembly_pins_total == 128, "every one of the 128 heater terminals must sit on a net"
print("lvs: 72 extracted nets - 64 signal (1 pad, 1 terminal), 8 ground (2 pads, 8 terminals); "
      "80 pads and 128 terminals all connected. Electrical only; no golden netlist, no optical LVS.")