from pathlib import Path

import klayout.db as kdb

GDS_FILE = Path(__file__).resolve().parent.parent / "gds" / "final_P4_Clements_8x8.gds"
ERROR_LAYER = (1000, 0)

def load(path):
    layout = kdb.Layout()
    layout.read(str(path))
    tops = layout.top_cells()
    assert len(tops) == 1, f"expected one top cell, found {len(tops)}"
    return layout, tops[0]

def layer_region(layout, top, layer, datatype):
    index = layout.find_layer(layer, datatype)
    if index is None:
        return kdb.Region()
    return kdb.Region(top.begin_shapes_rec(index))

# ---- Chunk 1: load, layers present, error layer ----
layout, top = load(GDS_FILE)
dbu = layout.dbu
box = top.dbbox()
print("top cell :", top.name)
print("size (um):", round(box.width(), 2), "x", round(box.height(), 2))

print("layers present (layer, datatype, merged polygons):")
for index in layout.layer_indexes():
    info = layout.get_info(index)
    region = kdb.Region(top.begin_shapes_rec(index)).merged()
    print("  ", info.layer, info.datatype, region.count())

error_region = layer_region(layout, top, *ERROR_LAYER)
print("error layer", ERROR_LAYER, "polygons:", error_region.count())
assert error_region.is_empty(), "error layer is not empty: a route failed"

# ---- Chunk 2: raw versus merged area per layer
print()
print("layer      raw_polys  merged_polys   raw_area   merged_area   overlap")
raw_polygons = {}
for index in layout.layer_indexes():
    info = layout.get_info(index)
    raw = kdb.Region(top.begin_shapes_rec(index))
    raw.merged_semantics = False
    polygons = list(raw.each())
    raw_area = 0.0
    for polygon in polygons:
        raw_area = raw_area + polygon.area() * dbu * dbu
    merged = kdb.Region(top.begin_shapes_rec(index)).merged()
    merged_area = merged.area() * dbu * dbu
    key = (info.layer, info.datatype)
    raw_polygons[key] = polygons
    print(f"{info.layer:>4}/{info.datatype:<4} {len(polygons):>9} {merged.count():>13} "
          f"{raw_area:>11.1f} {merged_area:>12.1f} {raw_area - merged_area:>9.1f}")

# decompose the overlap on M3: every pair of raw polygons that share area
m3 = raw_polygons[(49, 0)]
pairs = []
for a in range(len(m3)):
    box_a = m3[a].bbox()
    for b in range(a + 1, len(m3)):
        if not box_a.overlaps(m3[b].bbox()):
            continue
        shared = kdb.Region(m3[a]) & kdb.Region(m3[b])
        if not shared.is_empty():
            pairs.append((a, b, shared.area() * dbu * dbu, shared.bbox()))

print()
print("M3 overlapping pairs:", len(pairs))
groups = {}
for a, b, area, box in pairs:
    key = (round(box.width() * dbu, 1), round(box.height() * dbu, 1), round(area, 1))
    groups[key] = groups.get(key, 0) + 1
print("shared piece (width x height, area) : count")
for key in sorted(groups):
    print("  ", key[0], "x", key[1], " area", key[2], ":", groups[key])


# ---- Chunk 3: pads per connected M3 net, and route-to-pad overlap
PAD_SIZE = 80.0   # um; pad_small is 80 x 80 (typed here, measured in the file below)
pad_size_dbu = int(round(PAD_SIZE / dbu))

pads = []
routes = []
for polygon in raw_polygons[(49, 0)]:
    box = polygon.bbox()
    is_pad = polygon.is_box() and box.width() == pad_size_dbu and box.height() == pad_size_dbu
    if is_pad:
        pads.append(polygon)
    else:
        routes.append(polygon)
print()
print("M3 raw polygons:", len(pads) + len(routes), " pad-sized boxes:", len(pads), " others:", len(routes))

m3_merged = kdb.Region(top.begin_shapes_rec(layout.find_layer(49, 0))).merged()
nets = list(m3_merged.each())
print("connected M3 nets:", len(nets))

pad_count_per_net = []
for net in nets:
    net_region = kdb.Region(net)
    count = 0
    for pad in pads:
        inside = kdb.Region(pad) - net_region
        if inside.is_empty():          # the whole pad lies inside this net
            count = count + 1
    pad_count_per_net.append(count)
histogram = {}
for count in pad_count_per_net:
    histogram[count] = histogram.get(count, 0) + 1
print("pads per net : number of nets ->", histogram)

route_region = kdb.Region()
for polygon in routes:
    route_region.insert(polygon)
overlap_areas = []
touching = 0
for pad in pads:
    pad_region = kdb.Region(pad)
    overlap = (pad_region & route_region).area() * dbu * dbu
    overlap_areas.append(overlap)
    grown = pad_region.sized(1)         # 1 nm: does any route reach the pad edge?
    if not (grown & route_region).is_empty():
        touching = touching + 1
print("pads whose edge a route reaches:", touching, "of", len(pads))
print("route area lying inside a pad: min", min(overlap_areas), " max", max(overlap_areas), "um2")


# ---- Chunk 4: heater terminals, signal nets, ground chains
STACK_SIZE = 11.0   # um; heater via-stack is 11 x 11 (typed here, measured below)
stack_dbu = int(round(STACK_SIZE / dbu))

terminals = raw_polygons[(45, 0)]          # one 45/0 square under every heater terminal
sizes = {}
for polygon in terminals:
    box = polygon.bbox()
    key = (round(box.width() * dbu, 1), round(box.height() * dbu, 1))
    sizes[key] = sizes.get(key, 0) + 1
print()
print("terminal squares on 45/0:", len(terminals), " sizes:", sizes)

stacks = []
wires = []
for polygon in routes:                     # routes = M3 polygons that are not pads (chunk 3)
    box = polygon.bbox()
    if polygon.is_box() and box.width() == stack_dbu and box.height() == stack_dbu:
        stacks.append(polygon)
    else:
        wires.append(polygon)
print("M3 stack boxes:", len(stacks), " M3 wires, tapers and corners:", len(wires))

terminals_per_net = [0] * len(nets)
terminal_net = []
for terminal in terminals:
    found = -1
    for n in range(len(nets)):
        if (kdb.Region(terminal) - kdb.Region(nets[n])).is_empty():
            found = n
    terminal_net.append(found)
    if found >= 0:
        terminals_per_net[found] = terminals_per_net[found] + 1
print("terminals not inside any net:", terminal_net.count(-1))

histogram = {}
for count in terminals_per_net:
    histogram[count] = histogram.get(count, 0) + 1
print("terminals per net : number of nets ->", histogram)

signal_ok = 0
for n in range(len(nets)):
    if terminals_per_net[n] == 1 and pad_count_per_net[n] == 1:
        signal_ok = signal_ok + 1
print("nets with exactly 1 terminal and 1 pad (signal):", signal_ok)
ground_nets = 0
ground_terminals = 0
for n in range(len(nets)):
    if terminals_per_net[n] > 1:
        ground_nets = ground_nets + 1
        ground_terminals = ground_terminals + terminals_per_net[n]
print("ground nets (more than 1 terminal):", ground_nets, " terminals on them:", ground_terminals)
print("nets with a pad and no terminal (spare pads):", terminals_per_net.count(0))

wire_region = kdb.Region()
for polygon in wires:
    wire_region.insert(polygon)
inside = []
for stack in stacks:
    inside.append((kdb.Region(stack) & wire_region).area() * dbu * dbu)
print("wire area lying inside a stack: min", min(inside), " max", max(inside), "um2")
overlap_histogram = {}
for value in inside:
    key = round(value, 1)
    overlap_histogram[key] = overlap_histogram.get(key, 0) + 1
print("stacks by wire overlap area (um2 : count):", overlap_histogram)

# ---- Chunk 5: assertions for chunks 2 to 4 (values measured in the runs above)
print()
# chunk 2: only M3 may overlap; the M3 overlap is the measured 48 pairs, all inside ground nets
for index in layout.layer_indexes():
    info = layout.get_info(index)
    if (info.layer, info.datatype) == (49, 0):
        continue
    raw = kdb.Region(top.begin_shapes_rec(index))
    raw.merged_semantics = False
    raw_area = 0.0
    for polygon in raw.each():
        raw_area = raw_area + polygon.area() * dbu * dbu
    merged_area = kdb.Region(top.begin_shapes_rec(index)).merged().area() * dbu * dbu
    assert abs(raw_area - merged_area) < 0.01, f"unexpected overlap on {info.layer}/{info.datatype}"
assert len(pairs) == 48, f"M3 overlapping pairs: {len(pairs)}"


def net_index(polygon):
    for n in range(len(nets)):
        if (kdb.Region(polygon) - kdb.Region(nets[n])).is_empty():
            return n
    return -1


for a, b, area, box in pairs:
    net_a = net_index(m3[a])
    net_b = net_index(m3[b])
    assert net_a == net_b and net_a >= 0, "M3 overlap between two different nets"
    assert terminals_per_net[net_a] > 1, "M3 overlap inside a signal net"
print("M3 overlap: 48 pairs, all inside ground chains, none between nets")

# chunk 3 and 4: nets, pads, terminals
assert len(pads) == 80
assert len(nets) == 80
assert pad_count_per_net.count(1) == 80, "a net holds more or fewer than one pad"
assert len(terminals) == 112
assert signal_ok == 56
assert ground_nets == 16 and ground_terminals == 56
assert terminals_per_net.count(0) == 8
assert terminal_net.count(-1) == 0
print("pads: 80, one per net | terminals: 112 | signal nets: 56 | ground chains: 16 (56 terminals) | spare pads: 8")

# known gap: junctions are edge contact, not overlap (recorded, not fixed)
assert touching == 72
assert max(overlap_areas) == 0.0, "route-to-pad overlap changed: update the known-gap record"
assert overlap_histogram == {0.0: 100, 110.0: 12}, "route-to-stack overlap changed: update the known-gap record"
print("KNOWN GAP (recorded, not fixed): 72 pad ends and 100 terminal ends are edge contact only (0.0 um2 overlap); 12 terminal ends overlap by 110 um2")


# ---- Chunk 6: optical layer, one connected region and the fibre faces
wg_region = kdb.Region(top.begin_shapes_rec(layout.find_layer(1, 0))).merged()
print()
print("waveguide connected regions:", wg_region.count())
wg_box = wg_region.bbox()
print("waveguide extent x (um):", wg_box.left * dbu, "to", wg_box.right * dbu)

strip = int(round(1.0 / dbu))              # 1 um strip at each end of the waveguide extent
faces = {}
faces["west"] = kdb.Box(wg_box.left, wg_box.bottom, wg_box.left + strip, wg_box.top)
faces["east"] = kdb.Box(wg_box.right - strip, wg_box.bottom, wg_box.right, wg_box.top)
face_y = {}
for name in ("west", "east"):
    pieces = wg_region & kdb.Region(faces[name])
    centres = []
    for piece in pieces.each():
        box = piece.bbox()
        centres.append(round((box.bottom + box.top) / 2 * dbu, 3))
    centres.sort()
    face_y[name] = centres
    print(name, "face: pieces", len(centres), " y (um):", centres)
    if len(centres) > 1:
        gaps = []
        for i in range(len(centres) - 1):
            gaps.append(round(centres[i + 1] - centres[i], 3))
        print("   pitch between fibre positions (um):", sorted(set(gaps)))


# ---- Chunk 7: device counts from the hierarchy, column occupancy, path graph
NAME_PREFIXES = ["unit_cell", "coupler2x2", "heater_section", "edge_coupler_silicon", "crossing"]
UNIT_HALF_ARM = 63.5     # um; the two arms of a unit sit +-63.5 um from the unit origin (127 um apart)

device_count = {}
unit_origins = []


def walk(cell, transform):
    for instance in cell.each_inst():
        placed = transform * instance.trans
        name = instance.cell.name
        for prefix in NAME_PREFIXES:
            if name.startswith(prefix):
                device_count[prefix] = device_count.get(prefix, 0) + 1
                if prefix == "unit_cell":
                    unit_origins.append((placed.disp.x * dbu, placed.disp.y * dbu))
        walk(instance.cell, placed)


walk(top, kdb.ICplxTrans())
print()
print("devices by hierarchy name:", {p: device_count.get(p, 0) for p in NAME_PREFIXES})

column_x = []
for x, y in unit_origins:
    known = False
    for value in column_x:
        if abs(value - x) < 1.0:
            known = True
    if not known:
        column_x.append(x)
column_x.sort()
print("columns (x of unit origins):", [round(v, 1) for v in column_x])

wire_y = face_y["west"]                      # measured in chunk 6: wire k is at wire_y[k-1]
occupancy = []
lower_wires = []
for cx in column_x:
    wires_here = []
    for x, y in unit_origins:
        if abs(x - cx) < 1.0:
            target = y - UNIT_HALF_ARM
            best = 0
            for k in range(len(wire_y)):
                if abs(wire_y[k] - target) < abs(wire_y[best] - target):
                    best = k
            wires_here.append(best + 1)
    wires_here.sort()
    occupancy.append(len(wires_here))
    lower_wires.append(wires_here)
print("occupancy per column:", occupancy, " total:", sum(occupancy))
print("lower wire of each unit, per column:", lower_wires)

# path graph: walk every input wire through the columns, counting units passed
n_wires = len(wire_y)
path_min = {}
path_max = {}
reach_all = True
for start in range(1, n_wires + 1):
    state = {start: [0]}
    for wires_here in lower_wires:
        new_state = {}
        for wire in state:
            counts = state[wire]
            lower = 0
            for w in wires_here:
                if wire == w or wire == w + 1:
                    lower = w
            if lower > 0:
                for out in (lower, lower + 1):
                    if out not in new_state:
                        new_state[out] = []
                    for c in counts:
                        new_state[out].append(c + 1)
            else:
                if wire not in new_state:
                    new_state[wire] = []
                for c in counts:
                    new_state[wire].append(c)
        state = new_state
    lows = []
    highs = []
    for wire in state:
        lows.append(min(state[wire]))
        highs.append(max(state[wire]))
    path_min[start] = min(lows)
    path_max[start] = max(highs)
    if len(state) != n_wires:
        reach_all = False
print("units per path, min by input wire:", path_min)
print("units per path, max by input wire:", path_max)
print("every input reaches every output:", reach_all)


# ---- Chunk 8: assertions for chunks 6 and 7, and the pass line
N = 8                                    # number of optical modes; the expected counts below follow from it
FIBRE_PITCH = 127.0                      # um, standard fibre array pitch

assert wg_region.count() == 1, "waveguide is not one connected region"
for name in ("west", "east"):
    assert len(face_y[name]) == N, f"{name} face has {len(face_y[name])} fibre positions"
    for i in range(N - 1):
        assert abs((face_y[name][i + 1] - face_y[name][i]) - FIBRE_PITCH) < 0.01, f"{name} pitch is not {FIBRE_PITCH}"

assert device_count["unit_cell"] == N * (N - 1) // 2
assert device_count["coupler2x2"] == N * (N - 1)
assert device_count["heater_section"] == N * (N - 1)
assert device_count["edge_coupler_silicon"] == 2 * N
assert device_count.get("crossing", 0) == 0

assert len(column_x) == N, "number of columns is not N"
expected_occupancy = []
for column in range(N):
    if column % 2 == 0:
        expected_occupancy.append(N // 2)
    else:
        expected_occupancy.append((N - 1) // 2)
assert occupancy == expected_occupancy, f"occupancy {occupancy}"

assert reach_all
assert min(path_min.values()) == N // 2
assert max(path_max.values()) == N
print()
print("verify.py PASS: no error layer; overlaps only inside ground chains; 80 pads, one per net; "
      "56 signal nets and 16 ground chains; one waveguide region with 8 fibre faces per side at 127 um; "
      "28 units in the 4,3 pattern; paths of 4 to 8 units. "
      "NOT checked: design rules (drc.py), electrical connectivity extraction (lvs.py), "
      "pad-to-heater pairing, optical loss or phase, junction overlap (known gap: edge contact only).")