"""verify.py - geometry and structure checks on the exported P3 chip.

Scope: reads gds/final_P3_PILOSS_8x8.gds only. It doesn't import 
cells.py or any build code. A pass means "none of the checks written here failed".
It does not mean the layout is correct."""

from pathlib import Path

import klayout.db as kdb

GDS = Path(__file__).resolve().parent.parent / "gds" / "final_P3_PILOSS_8x8.gds"

# ---- Chunk 1: open the file, list the layers, error layer must be empty ----
layout = kdb.Layout()
layout.read(str(GDS))
tops = layout.top_cells()
assert len(tops) == 1,  f"expected 1 top cell, found {len(tops)}"
top = tops[0]
print("file:", GDS.name)
print("top cell:", top.name)

print("layers (layer/datatype, shapes in the whole hierarchy):")
for index in layout.layer_indexes():
    info = layout.get_info(index)
    shapes = kdb.Region(top.begin_shapes_rec(index)).count()
    if shapes > 0:
        print("  ", f"{info.layer}/{info.datatype}", shapes)


ERROR_LAYER = (1000, 0)
error_index = layout.find_layer(*ERROR_LAYER)
if error_index is None:
    error_shapes = 0
else:
    error_shapes = kdb.Region(top.begin_shapes_rec(error_index)).count()

print("error_layer", ERROR_LAYER, "shapes:", error_shapes)
assert error_shapes == 0, "error layer is not empty"
print("verify chunk 1: error layer empty - OK")


# ---- Chunk 2: raw versus merged area per layer, every overlap named ----
DBU = layout.dbu  # micrometres per database unit (0.001)


def region_of(layer, datatype):
    index = layout.find_layer(layer, datatype)
    region = kdb.Region(top.begin_shapes_rec(index))
    region.merged_semantics = False
    return region


def area_um2(area_dbu2):
    return area_dbu2 * DBU * DBU


# Overlaps that are allowed, by layer. Anything else must be zero.
ALLOWED_OVERLAP_LAYERS = [(64, 0)]  # FLOORPLAN: streets drawn inside the outline

print("layer     shapes  raw (um2)        merged (um2)     overlap (um2)")
overlap_dbu2 = {}
for index in layout.layer_indexes():
    info = layout.get_info(index)
    key = (info.layer, info.datatype)
    region = region_of(info.layer, info.datatype)
    if region.count() == 0:
        continue
    raw = 0
    for polygon in region.each():
        raw += polygon.area()
    merged = 0
    for polygon in region.merged().each():
        merged += polygon.area()
    overlap_dbu2[key] = raw - merged
    print(f"{info.layer}/{info.datatype}".ljust(10), str(region.count()).rjust(6),
          f"{area_um2(raw):16.1f}", f"{area_um2(merged):16.1f}",
          f"{area_um2(raw - merged):16.1f}")

# FLOORPLAN: the die cell draws one outline and four corner streets on one layer.
floor = region_of(64, 0)
polygons = []
for polygon in floor.each():
    polygons.append(polygon)
polygons.sort(key=lambda p: p.area())
outline = polygons[-1]
streets = polygons[:-1]
print("FLOORPLAN shapes:", len(polygons), "streets:", len(streets))

outline_region = kdb.Region(outline)
streets_region = kdb.Region()
streets_raw = 0
for street in streets:
    streets_region.insert(street)
    streets_raw += street.area()
streets_region.merged_semantics = False

print("streets outside the outline (dbu2):", (streets_region - outline_region).area())
print("streets overlapping each other (dbu2):",
      streets_raw - sum(p.area() for p in streets_region.merged().each()))
print("streets area (dbu2):", streets_raw, "  FLOORPLAN overlap (dbu2):", overlap_dbu2[(64, 0)])

for key in overlap_dbu2:
    if key in ALLOWED_OVERLAP_LAYERS:
        continue
    assert overlap_dbu2[key] == 0, f"unexpected overlap on layer {key}: {overlap_dbu2[key]} dbu2"
assert (streets_region - outline_region).area() == 0, "a street lies outside the outline"
assert streets_raw == overlap_dbu2[(64, 0)], "FLOORPLAN overlap is not exactly the streets"
print("verify chunk 2: overlaps are zero except FLOORPLAN streets - OK")

# ---- Chunk 3: pads per connected M3 region, by geometric containment ----
M3 = (49, 0)
PAD_SIZE = 80.0  # um, the pad_small footprint measured from the file (80 x 80)

m3_raw = region_of(*M3)
pad_dbu = int(round(PAD_SIZE / DBU))
pad_centres = []
for polygon in m3_raw.each():
    box = polygon.bbox()
    if box.width() == pad_dbu and box.height() == pad_dbu:
        pad_centres.append(box.center())
print("M3 shapes that are 80 x 80 um:", len(pad_centres))

regions = []
for polygon in m3_raw.merged().each():
    regions.append(polygon)
print("connected M3 regions:", len(regions))

pads_in_region = []
for r in range(len(regions)):
    pads_in_region.append(0)
for centre in pad_centres:
    hits = 0
    for r in range(len(regions)):
        if regions[r].inside(centre):
            pads_in_region[r] += 1
            hits += 1
    assert hits == 1, f"pad at {centre} lies in {hits} regions"

histogram = {}
for count in pads_in_region:
    histogram[count] = histogram.get(count, 0) + 1
print("regions by number of pads they contain:", dict(sorted(histogram.items())))

assert len(pad_centres) == 80, "expected 80 pads"
assert len(regions) == 72, "expected 72 connected M3 regions"
assert histogram == {1: 64, 2: 8}, "expected 64 regions with 1 pad and 8 with 2"
print("verify chunk 3: 64 signal regions with 1 pad, 8 ground regions with 2 pads - OK")

# ---- Chunk 4: heater terminals and the pads they reach ----
M2 = (45, 0)  # the heater contact layer; one 11 x 11 um shape per terminal

m2_raw = region_of(*M2)
terminal_centres = []
sizes = {}
for polygon in m2_raw.each():
    box = polygon.bbox()
    terminal_centres.append(box.center())
    key = (round(box.width() * DBU, 3), round(box.height() * DBU, 3))
    sizes[key] = sizes.get(key, 0) + 1
print("M2 shapes (heater terminals):", len(terminal_centres), "sizes um:", sizes)

terminals_in_region = []
for r in range(len(regions)):
    terminals_in_region.append(0)
pad_count_of_terminal = {}
for centre in terminal_centres:
    hits = []
    for r in range(len(regions)):
        if regions[r].inside(centre):
            hits.append(r)
    assert len(hits) == 1, f"terminal at {centre} lies in {len(hits)} M3 regions"
    r = hits[0]
    terminals_in_region[r] += 1
    n = pads_in_region[r]
    pad_count_of_terminal[n] = pad_count_of_terminal.get(n, 0) + 1
print("terminals by number of pads their M3 region holds:", dict(sorted(pad_count_of_terminal.items())))

histogram_terminals = {}
for n in terminals_in_region:
    histogram_terminals[n] = histogram_terminals.get(n, 0) + 1
print("regions by number of terminals they contain:", dict(sorted(histogram_terminals.items())))

assert len(terminal_centres) == 128, "expected 128 heater terminals"
assert sizes == {(11.0, 11.0): 128}, "expected every terminal to be 11 x 11 um"
assert pad_count_of_terminal == {1: 64, 2: 64}, "unexpected pads per terminal"
assert histogram_terminals == {1: 64, 8: 8}, "unexpected terminals per region"
print("verify chunk 4: 64 signal terminals reach one pad, 64 ground terminals share 8 nets - OK")


# ---- Chunk 5: optical layer - connected regions, edge couplers, crossings ----
WG = (1, 0)
SLAB = (2, 0)  # SLAB150: one marker per crossing

wg_raw = region_of(*WG)
wg_regions = []
for polygon in wg_raw.merged().each():
    wg_regions.append(polygon)
wg_regions.sort(key=lambda p: p.bbox().bottom)
print("connected waveguide regions:", len(wg_regions))
for polygon in wg_regions:
    box = polygon.bbox()
    print("   x", round(box.left * DBU, 1), "to", round(box.right * DBU, 1),
          " y", round(box.bottom * DBU, 1), "to", round(box.top * DBU, 1),
          " holes", polygon.holes())


def region_index_at(x_um, y_um):
    point = kdb.Point(int(round(x_um / DBU)), int(round(y_um / DBU)))
    for n in range(len(wg_regions)):
        if wg_regions[n].inside(point):
            return n
    return None


# Edge couplers: 16 per side, 127 um pitch, centred on y = 0. The probe points sit
# 2.5 um inside each coupler's wide end; both x values are read from the file extent.
west_x = wg_regions[0].bbox().left * DBU + 100.0 - 2.5
east_x = wg_regions[0].bbox().right * DBU - 100.0 + 2.5
west_map = []
east_map = []
for k in range(16):
    y = (k - 7.5) * 127.0
    west_map.append(region_index_at(west_x, y))
    east_map.append(region_index_at(east_x, y))
print("west couplers -> region:", west_map)
print("east couplers -> region:", east_map)

slab_per_region = {}
for polygon in region_of(*SLAB).each():
    centre = polygon.bbox().center()
    n = region_index_at(centre.x * DBU, centre.y * DBU)
    slab_per_region[n] = slab_per_region.get(n, 0) + 1
print("crossing markers per region:", dict(sorted(slab_per_region.items())))

assert len(wg_regions) == 9, "expected 9 connected waveguide regions"
assert west_map == [0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8], "west coupler map"
assert east_map == west_map, "east coupler map differs from west"
assert slab_per_region == {1: 7, 2: 7, 3: 7, 4: 7, 5: 7, 6: 7, 7: 7}, "crossings per region"
print("verify chunk 5: 9 optical regions, 16+16 couplers placed, 7 crossings in each of 7 regions - OK")

# ---- Chunk 6: device counts and grid structure, from the cell hierarchy ----
KINDS = {
    "switch_element": "switch elements",
    "crossing_cell": "crossings",
    "straight_heater_metal_undercut": "heaters",
    "edge_coupler_silicon": "edge couplers",
    "pad_gdsfactory": "pads",
}
counts = {}
boxes = {}
for name in KINDS:
    counts[name] = 0
    boxes[name] = []


def walk(cell, trans):
    for inst in cell.each_inst():
        child = inst.cell
        t = trans * inst.trans
        for name in KINDS:
            if child.name.startswith(name):
                counts[name] += 1
                boxes[name].append(child.bbox().transformed(t))
        walk(child, t)


walk(top, kdb.ICplxTrans())
for name in KINDS:
    print(KINDS[name].ljust(16), counts[name])


def columns_of(name):
    found = {}
    for box in boxes[name]:
        found[box.left] = found.get(box.left, 0) + 1
    return found


element_columns = columns_of("switch_element")
crossing_columns = columns_of("crossing_cell")
print("switch elements per x column:", sorted(element_columns.values()), " columns:", len(element_columns))
print("crossings per x column:", sorted(crossing_columns.values()), " columns:", len(crossing_columns))

middle = (top.bbox().left + top.bbox().right) / 2
west = 0
east = 0
for box in boxes["edge_coupler_silicon"]:
    if box.center().x < middle:
        west += 1
    else:
        east += 1
print("edge couplers west / east:", west, east)

assert counts["switch_element"] == 64, "switch elements"
assert counts["crossing_cell"] == 49, "crossings"
assert counts["straight_heater_metal_undercut"] == 64, "heaters"
assert (west, east) == (16, 16), "edge couplers per side"
assert counts["pad_gdsfactory"] == 80, "pads"
assert sorted(element_columns.values()) == [8] * 8, "elements are not 8 columns of 8"
assert sorted(crossing_columns.values()) == [7] * 7, "crossings are not 7 columns of 7"
print("verify chunk 6: 64 elements (8x8), 49 crossings (7x7), 64 heaters, 16+16 couplers, 80 pads - OK")

# ---- Chunk 7: optical path structure - elements and crossings per path ----
# The optical graph is rebuilt from the file only: device edges and the route shapes
# between them. Design constants typed here, with their reason:
#   - a switch element joins each of its two left ports to both right ports
#     (a 2x2 coupler-MZI-coupler can send light either way);
#   - a crossing joins the lower-left port to the upper-right one and the upper-left
#     port to the lower-right one (a crossing is where two lines cross, so it cannot
#     join same-side neighbours);
#   - light travels left to right: west couplers are inputs, east couplers outputs.
WG_INDEX = layout.find_layer(1, 0)
device_list = []   # (kind, bounding box, waveguide shapes of the device)
route_shapes = kdb.Region()


def collect(cell, trans):
    for inst in cell.each_inst():
        child = inst.cell
        t = trans * inst.trans
        name = child.name
        if name.startswith("switch_element"):
            kind = "element"
        elif name.startswith("crossing_cell"):
            kind = "crossing"
        elif name.startswith("edge_coupler_silicon"):
            kind = "coupler"
        else:
            kind = None
        if kind is not None:
            shapes = kdb.Region(child.begin_shapes_rec(WG_INDEX)).transformed(t)
            device_list.append((kind, shapes.bbox(), shapes))
        elif name.startswith(("bend_euler", "straight", "taper")):
            route_shapes.insert(kdb.Region(child.begin_shapes_rec(WG_INDEX)).transformed(t))
        else:
            collect(child, t)


collect(top, kdb.ICplxTrans())
route_polygons = []
for polygon in route_shapes.merged().each():
    route_polygons.append(polygon)
print("devices:", len(device_list), " route pieces between them:", len(route_polygons))


def edge_ys(box, shapes, side):
    x = box.right if side == "R" else box.left
    strip = kdb.Region(kdb.Box(x - 1, box.bottom, x + 1, box.top))
    ys = []
    for polygon in (shapes & strip).merged().each():
        ys.append(polygon.bbox().center().y)
    return sorted(ys)


chip_middle = (top.bbox().left + top.bbox().right) / 2
ports = []   # (device number, side, y); side R = light leaves, L = light enters
for number in range(len(device_list)):
    kind, box, shapes = device_list[number]
    if kind == "coupler":
        side = "R" if box.center().x < chip_middle else "L"   # wide end faces the chip
        ports.append((number, side, edge_ys(box, shapes, side)[0]))
    else:
        for y in edge_ys(box, shapes, "L"):
            ports.append((number, "L", y))
        for y in edge_ys(box, shapes, "R"):
            ports.append((number, "R", y))
print("device ports:", len(ports))

touching = {}
for port in ports:
    number, side, y = port
    box = device_list[number][1]
    x = box.right + 1 if side == "R" else box.left - 1
    point = kdb.Point(x, y)
    found = []
    for r in range(len(route_polygons)):
        if route_polygons[r].inside(point):
            found.append(r)
    assert len(found) == 1, f"port {port} touches {len(found)} route pieces"
    touching.setdefault(found[0], []).append(port)
assert len(touching) == len(route_polygons), "a route piece touches no device"

next_input = {}   # output port -> the input port it feeds
for r in touching:
    pair = touching[r]
    assert len(pair) == 2, "a route piece must join exactly two ports"
    if pair[0][1] == "R" and pair[1][1] == "L":
        next_input[pair[0]] = pair[1]
    elif pair[0][1] == "L" and pair[1][1] == "R":
        next_input[pair[1]] = pair[0]
    else:
        raise AssertionError(f"route piece joins two ports on the same side: {pair}")
print("links (output -> input):", len(next_input))

device_ports = {}
for port in ports:
    device_ports.setdefault(port[0], []).append(port)


def leaving(input_port):
    number = input_port[0]
    kind = device_list[number][0]
    lefts = sorted([p for p in device_ports[number] if p[1] == "L"], key=lambda p: p[2])
    rights = sorted([p for p in device_ports[number] if p[1] == "R"], key=lambda p: p[2])
    if kind == "element":
        return rights, 1, 0
    return [rights[1 - lefts.index(input_port)]], 0, 1


histogram_paths = {}
element_counts = {}
total_paths = 0


def follow(output_port, elements, crossings):
    global total_paths
    input_port = next_input[output_port]
    kind = device_list[input_port[0]][0]
    if kind == "coupler":
        key = (elements, crossings)
        histogram_paths[key] = histogram_paths.get(key, 0) + 1
        element_counts[elements] = element_counts.get(elements, 0) + 1
        total_paths += 1
        return
    outputs, d_elements, d_crossings = leaving(input_port)
    for output in outputs:
        follow(output, elements + d_elements, crossings + d_crossings)


for port in ports:
    if device_list[port[0]][0] == "coupler" and port[1] == "R":
        follow(port, 0, 0)

print("paths from a west coupler to an east coupler:", total_paths)
print("elements per path:", dict(sorted(element_counts.items())))
by_crossings = {}
for key in histogram_paths:
    by_crossings[key[1]] = by_crossings.get(key[1], 0) + histogram_paths[key]
print("crossings per path:", dict(sorted(by_crossings.items())))
print("share of paths with 7 crossings:", round(by_crossings.get(7, 0) / total_paths, 3))

assert total_paths == 16 * 2 ** 8, "expected 16 inputs x 2^8 element choices"
assert element_counts == {8: total_paths}, "every path must cross exactly 8 elements"
MEASURED_CROSSINGS = {0: 8, 1: 16, 2: 72, 3: 128, 4: 296, 5: 464, 6: 744, 7: 2368}
assert by_crossings == MEASURED_CROSSINGS, "crossings-per-path fingerprint changed"
print("verify chunk 7: 8 elements on every path - OK;",
      "crossings per path match the measured fingerprint (NOT path-independent: see note)")


# ---- Chunk 8: top-cell summary, stored ports, final line ----
cell_count = layout.cells()
bbox = top.bbox()
print("cells in file:", cell_count)
print("top cell size um:", round(bbox.width() * layout.dbu, 2), "x", round(bbox.height() * layout.dbu, 2))
assert cell_count == 84, "cell count changed"

# kfactory stores each port of the top cell as meta info inside the GDS
port_names = []
for meta in top.each_meta_info():
    if meta.name.startswith("kfactory:ports:"):
        port_names.append(meta.value["name"])
electrical_matrix = []
optical_west = []
optical_east = []
pad_north = []
pad_south = []
for name in port_names:
    if name.startswith("w_"):
        optical_west.append(name)
    elif name.startswith("e_"):
        optical_east.append(name)
    elif name.startswith("pn_"):
        pad_north.append(name)
    elif name.startswith("ps_"):
        pad_south.append(name)
    else:
        electrical_matrix.append(name)
print("ports stored in the file:", len(port_names))
print("matrix electrical:", len(electrical_matrix), " optical west/east:",
      len(optical_west), len(optical_east), " pads north/south:", len(pad_north), len(pad_south))
assert len(port_names) == len(set(port_names)), "duplicate port names"
assert len(electrical_matrix) == 64 * 8, "expected 8 electrical ports on each of 64 elements"
assert (len(optical_west), len(optical_east)) == (16, 16)
assert (len(pad_north), len(pad_south)) == (40, 40)
assert len(port_names) == 624
print("verify: all written checks passed. Not checked: DRC rules, LVS, loss, "
      "crossings-per-path uniformity (see chunk 7).")