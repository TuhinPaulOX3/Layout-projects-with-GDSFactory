# Item 1 Load the file and the top cell

import klayout.db as kdb
from pathlib import Path
import collections

GDS = Path(__file__).parent.parent / "gds" / "final_P2_WDM4.gds"
# builds the address of final_P2_WDM4.gds
ly = kdb.Layout()
ly.read(str(GDS))
# make an empty KLayout layout and load the GDS into it
top = ly.top_cell()  # returns the single top cell
dbu = ly.dbu
# the database unit, the size in micrometres of one integer step in the file (0.001 µm for this PDK).

# Item 2 Confirming the error layer (1000/0) is empty
ERR = ly.find_layer(1000,0)
n_err = 0 if ERR is None else kdb.Region(top.begin_shapes_rec(ERR)).count()
assert n_err == 0, f"{n_err} shapes on error layer 1000/0"
print("error layer 1000/0: empty")
# begin_shapes_rec (“begin shapes, recursive”) starts an iterator that dives into every referenced cell...
# to look at shapes in ERR layer. The result is a stream of shapes, with nothing stored yet.
# kdb.Region(...) collects that stream into one object. .count() counts the polygons in the region.


# Item 3 Compare raw area with merged area per layer
dbu2 = dbu*dbu

print(f"{'layer':>8} {'shapes':.7} {'raw um2':>13} {'merged um2':>13} {'overlap um2':>12}")
overlap = {}
for li in ly.layer_indexes(): # lists every layer that has shapes in the file, and the loop goes through them one by one.
    info = ly.get_info(li) # gives that layer’s number and datatype, such as 49/0, for the printout.
    r = kdb.Region(top.begin_shapes_rec(li))
    # This line collects all shapes on the iterating layer, from every cell, into one region.
    raw = sum(p.area() for p in r.each()) * dbu2 # adds up the area of each polygon separately.
    # r.each() hands back the polygons exactly as stored, without merging them.
    merged = r.merged().area() * dbu2
    # fuses the overlaps first and then measures. That is the merged area.
    print(f"{info.layer:>4}/{info.datatype:<3} {r.count():>7} {raw:>13.1f} {merged:>13.1f} {raw - merged:>12.1f}")
    # This prints one row per layer in the file and shows where shapes overlap each other.
    overlap[(info.layer, info.datatype)] = raw - merged   # last line inside the loop

ALLOW_OVERLAP = {(3, 0), (47, 0), (49, 0), (64, 0)}   # slab strips, heater contacts, M3 joins, die outline
# a set of (layer, datatype) pairs where overlap is expected.
bad = {k: v for k,v in overlap.items() if k not in ALLOW_OVERLAP and v > 0.01}
# This list comprehension keeps every layer whose overlap is above 0.01 µm² and which isn’t on the allowed list.
# it says that overlap on these four layers is fine, and that overlap on any other layer is a defect.
assert not bad, f"unexpected overlap on layers {bad}"
# An empty dictionary counts as false in Python, so not bad is true exactly when everything passed.
print("overlap only on the four allowed layers")


# Item 4 Count the connected metal regions and check what sits in each (pads and heater checks)
# This check makes sure that each connected piece in metal contains exactly one pad
# which tells us two things: (1) No two pads are shorted together; (2) No stray metal is floating
M3_RAW = kdb.Region(top.begin_shapes_rec(ly.find_layer(49, 0)))
M3_RAW.merged_semantics = False
PAD = round(80/dbu)

pads = [p for p in M3_RAW.each() if p.is_box() and p.bbox().width() == p.bbox().height() == PAD]
regions = list(M3_RAW.merged().each())
# fuses everything that touches into one polygon per electrical net, and lists them.
per_region = []                  # will hold one number p er region
for reg in regions:              # take each metal region in turn                    
    count = 0
    for p in pads:                    # test every pad against this region
        center = p.bbox().center()    # the middle point of the pad
        if reg.inside(center):        # is that point inside the region?
            count += 1
    per_region.append(count)          # store this region's pad count

assert len(pads) == 96 and len(regions) == 96, (len(pads), len(regions))
assert set(per_region) == {1}, f"regions with the wrong pad count: {sorted(set(per_region))}"
print("96 pads, 96 metal regions, exactly one pad in each")


def box_centres(layer, size, x_lo=-1e9, x_hi=1e9):
    """Centres of all box-sized shapes on a layer, optionally within an x window (um)."""
    r = kdb.Region(top.begin_shapes_rec(ly.find_layer(*layer)))
    r.merged_semantics = False
    w, h = round(size[0] / dbu), round(size[1] / dbu)
    found = []
    for p in r.each():
        b = p.bbox()
        c = b.center()
        if (b.width(), b.height()) == (w, h) and x_lo < c.x * dbu < x_hi:
            found.append(c)
    return found


tree_stacks  = box_centres((47, 0), (11, 11), x_lo=3600)
mod_stacks   = box_centres((49, 0), (11, 11), x_lo=2900, x_hi=3100)
det_contacts = box_centres((41, 0), (40, 10))

terminals = tree_stacks + mod_stacks + det_contacts

assert len(terminals) == 36, (len(tree_stacks), len(mod_stacks), len(det_contacts))

DC_X0, DC_PITCH = 90, 100          # first DC pad centre x, and the pad pitch (um)

def pad_name(c):
    x, y = c.x * dbu, c.y * dbu
    n = round((x - DC_X0) / DC_PITCH)
    if y < -1000:
        return f"DC_S{n}"
    if y > 1000:
        return f"DC_N{n}"
    return "RF"

owner = {}                          # region number -> name of its pad
for i, reg in enumerate(regions):
    for p in pads:
        if reg.inside(p.bbox().center()):
            owner[i] = pad_name(p.bbox().center())

reached = collections.Counter()     # pad name -> number of terminals in its region
for t in terminals:
    for i, reg in enumerate(regions):
        if reg.inside(t):
            reached[owner[i]] += 1

EXPECTED = {f"DC_S{n}": 1 for n in (*range(23, 31), *range(36, 42))}   # 8 detectors + 6 RX-tree heaters
EXPECTED.update({f"DC_N{n}": 1 for n in (*range(26, 34), *range(36, 42))})   # 8 modulator heaters + 6 TX-tree heaters
EXPECTED["DC_N25"] = 8                                                  # shared modulator-heater return

wrong = []
for name in sorted(set(EXPECTED) | set(reached)):
    want = EXPECTED.get(name, 0)
    got = reached.get(name, 0)
    if want != got:
        wrong.append((name, want, got))

assert not wrong, f"(pad, expected, got): {wrong}"
print("every pad reaches the right number of terminals: 29 pads, 36 terminals")


# Item 5 Checking the optical regions form the regions we expect
wg = list(kdb.Region(top.begin_shapes_rec(ly.find_layer(1, 0))).merged().each())

small = [p for p in wg if p.area() * dbu * dbu < 100]
big   = [p for p in wg if p.area() * dbu * dbu >= 100]
loops = sum(p.holes() for p in big)

assert len(wg) == 20, f"expected 20 waveguide regions, found {len(wg)}"
assert len(small) == 12, f"expected 12 isolated edge couplers, found {len(small)}"
assert loops == 4, f"expected 4 closed MZM loops, found {loops}"
print("waveguide: 20 regions = 12 isolated couplers + 4 modulator lanes + 4 receive chains")


# Item 6 Count elements (pads, ports, cells) against the design
assert top.name == "die_frame_M100", top.name
assert ly.cells() == 268, f"expected 268 cells, found {ly.cells()}"

port_names = []
for m in top.each_meta_info():
    if m.name.startswith("kfactory:ports:"):
        port_names.append(m.value["name"])

optical = sorted(n for n in port_names if n.startswith("ec"))
north   = [n for n in port_names if n.startswith("DC_N")]
south   = [n for n in port_names if n.startswith("DC_S")]

assert optical == sorted(f"ec{i}" for i in range(5, 17)), optical
assert len(north) == 27 and len(south) == 28, (len(north), len(south))
assert len(port_names) == 67, len(port_names)

USED = {f"DC_N{n}" for n in (*range(25, 34), *range(36, 42))} | {f"DC_S{n}" for n in (*range(23, 31), *range(36, 42))}
assert not USED & set(port_names), sorted(USED & set(port_names))
print("verify(): all checks passed")