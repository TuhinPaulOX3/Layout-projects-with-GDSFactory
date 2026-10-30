from pathlib import Path
import collections

import gdsfactory as gf
import klayout.db as kdb
from gplugins.klayout.get_netlist import get_l2n

gf.gpdk.PDK.activate()

HERE = Path(__file__).resolve().parent
GDS = HERE.parent / "gds" / "final_P4_Clements_8x8.gds"
TECH_DIR = HERE / "p4_klayout_tech"          # generated, do not commit
TECH_DIR.mkdir(exist_ok=True)

# ---- Chunk 1: write the tech file and extract the nets ----
pdk = gf.get_active_pdk()
pdk.klayout_technology.write_tech(TECH_DIR)
TECH_FILE = TECH_DIR / "tech.lyt"
assert TECH_FILE.exists(), "tech.lyt was not written"

print("connectivity used by the extractor (layer, via, layer):")
for connection in pdk.klayout_technology.connectivity:
    print("  ", connection)

l2n = get_l2n(GDS, klayout_tech_path=TECH_FILE, include_labels=False)
netlist = l2n.netlist()
circuit_names = [circuit.name for circuit in netlist.each_circuit()]
print()
print("circuits extracted:", len(circuit_names))
parentless = [circuit.name for circuit in netlist.each_circuit()
              if sum(1 for _ in circuit.each_ref()) == 0]
print("circuits with no parent:", len(parentless))
for name in parentless:
    print("  ", name[:40])
for layer_name in ("M2", "M3", "VIA1", "VIA2", "WG"):
    print("  layer", layer_name, "found:", l2n.layer_by_name(layer_name) is not None)
print("lvs chunk 1: extraction ran")


# ---- Chunk 2: pads and heater terminals per extracted net ----
layout = kdb.Layout()
layout.read(str(GDS))
top_cell = layout.top_cells()[0]
dbu = layout.dbu
PAD_SIZE = 80.0
STACK_SIZE = 11.0


def box_centres(layer, layer_datatype, size):
    region = kdb.Region(top_cell.begin_shapes_rec(layout.find_layer(layer, layer_datatype)))
    region.merged_semantics = False
    centres = []
    for polygon in region.each():
        box = polygon.bbox()
        if (polygon.is_box()
                and abs(box.width() * dbu - size) < 0.01
                and abs(box.height() * dbu - size) < 0.01):
            centres.append(box.center())
    return centres


pad_centres = box_centres(49, 0, PAD_SIZE)         # M3 pads
stack_centres_m3 = box_centres(49, 0, STACK_SIZE)  # M3 side of heater stacks
terminal_centres_m2 = box_centres(45, 0, STACK_SIZE)  # M2 side of heater stacks
print()
print("pads", len(pad_centres), " M3 stacks", len(stack_centres_m3),
      " M2 terminals", len(terminal_centres_m2))

M2_LAYER = l2n.layer_by_name("M2")
M3_LAYER = l2n.layer_by_name("M3")


def net_key(layer, point):
    net = l2n.probe_net(layer, point)
    if net is None:
        return None
    return (net.circuit().name, net.cluster_id)


stack_joined = 0
for centre in stack_centres_m3:
    if net_key(M3_LAYER, centre) == net_key(M2_LAYER, centre):
        stack_joined = stack_joined + 1
print("stacks where M2 and M3 are on the same net:", stack_joined, "of", len(stack_centres_m3))

per_net = collections.defaultdict(lambda: [0, 0])    # [pads, terminals]
for centre in pad_centres:
    per_net[net_key(M3_LAYER, centre)][0] += 1
for centre in stack_centres_m3:
    per_net[net_key(M3_LAYER, centre)][1] += 1

print("nets that touch a pad or a terminal:", len(per_net), " (None key present:", None in per_net, ")")
pattern = collections.Counter(tuple(counts) for counts in per_net.values())
print("(pads, terminals) per net : number of nets")
for counts in sorted(pattern):
    print("  ", counts, ":", pattern[counts])

# ---- Chunk 3: asserts and pass line ----
assert len(pad_centres) == 80 and len(stack_centres_m3) == 112 and len(terminal_centres_m2) == 112
assert stack_joined == 112, "an M2 terminal is not on the same net as its M3 stack"
assert None not in per_net, "a pad or terminal sits on no extracted net"
assert len(per_net) == 80, "expected 80 nets: " + str(len(per_net))
assert all(counts[0] == 1 for counts in per_net.values()), "a net has no pad or two pads (open or short)"
assert pattern[(1, 1)] == 56, "signal nets: " + str(pattern[(1, 1)])
assert pattern[(1, 3)] == 8 and pattern[(1, 4)] == 8, "ground chains changed"
assert pattern[(1, 0)] == 8, "spare pads changed"
total_terminals = sum(counts[1] for counts in per_net.values())
assert total_terminals == 112, "terminals not all on a pad net: " + str(total_terminals)
print()
print("lvs.py PASS: 80 nets extracted, every net has exactly one pad (no pad-to-pad short); "
      "56 signal nets with one terminal, 16 ground chains (8 x 3, 8 x 4 terminals), "
      "8 spare pads with no terminal; all 112 terminals sit on a pad net and each M2 terminal "
      "joins its M3 stack. "
      "NOT checked: pad-to-heater pairing against a golden netlist, current path through the "
      "heater layer (not in the extractor connectivity), optical connectivity, "
      "parasitics, foundry LVS rules.")