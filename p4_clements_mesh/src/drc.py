from pathlib import Path

from gplugins.klayout.drc import write_drc

from gdsfactory.gpdk import LAYER

HERE = Path(__file__).resolve().parent
GDS = HERE.parent / "gds" / "final_P4_Clements_8x8.gds"
DECK = HERE / "p4_generic_drc.lydrc"

# ---- Chunk 1: write the rule deck and patch it for batch mode ----
rules = [
    write_drc.check_width(value=0.15, layer="WG"),
    write_drc.check_space(value=0.15, layer="WG"),
    write_drc.check_width(value=1.0, layer="M3"),
    write_drc.check_space(value=1.5, layer="M3"),
    write_drc.check_width(value=1.0, layer="M2"),
    write_drc.check_space(value=1.5, layer="M2"),
]
write_drc.write_drc_deck_macro(
    rules=rules,
    layers=LAYER,
    name="p4_generic_drc",
    filepath=str(DECK),
)
print("deck written:", DECK)

text = DECK.read_text(encoding="utf-8")
for declaration in ["WG = input(1, 0)", "M2 = input(45, 0)", "M3 = input(49, 0)"]:
    assert declaration in text, f"layer declaration missing: {declaration}"

OLD = 'report("p4_generic_drc DRC")'
NEW = 'source($input)\nreport("p4_generic_drc DRC", $output)'
assert text.count(OLD) == 1, text.count(OLD)
DECK.write_text(text.replace(OLD, NEW, 1), encoding="utf-8")

patched = DECK.read_text(encoding="utf-8")
assert "source($input)" in patched and "$output" in patched
print("deck patched for batch mode")
print("drc chunk 1: deck has 6 rules, layers declared, source and report wired - OK")


# ---- Chunk 2: run KLayout in batch mode ----
import subprocess

KLAYOUT = Path(r"C:\Users\tuhin\AppData\Roaming\KLayout\klayout_app.exe")
RDB = HERE / "p4_drc_results.rdb"
LOG = HERE / "drc_run.txt"

assert KLAYOUT.exists(), f"KLayout not found at {KLAYOUT}"
assert GDS.exists(), f"exported GDS not found at {GDS}"

RDB.unlink(missing_ok=True)
command = [str(KLAYOUT), "-b", "-r", str(DECK),
           "-rd", f"input={GDS}",
           "-rd", f"output={RDB}"]
with open(LOG, "w") as log_file:
    result = subprocess.run(command, stdout=log_file, stderr=subprocess.STDOUT)

print("KLayout exit code:", result.returncode)
print("log file size (bytes):", LOG.stat().st_size)
print("results database written:", RDB.exists())
if RDB.exists():
    print("results database size (bytes):", RDB.stat().st_size)
assert RDB.exists(), "KLayout wrote no results database: read drc_run.txt"
print("drc chunk 2: KLayout ran and wrote a results database - OK")



# ---- Chunk 3: count violations per rule and locate each one ----
from klayout import rdb

RULE_NAMES = [
    "WG width 0.15um",
    "WG space 0.15um",
    "M3 width 1.0um",
    "M3 space 1.5um",
    "M2 width 1.0um",
    "M2 space 1.5um",
]

database = rdb.ReportDatabase("p4")
database.load(str(RDB))

counts = {}
markers = {}
for category in database.each_category():
    name = category.name()
    counts[name] = 0
    markers[name] = []
    for item in database.each_item_per_category(category.rdb_id()):
        counts[name] = counts[name] + 1
        cell_name = database.cell_by_id(item.cell_id()).name()
        for value in item.each_value():
            if value.is_edge_pair():
                where = str(value.edge_pair().bbox())
            elif value.is_polygon():
                where = str(value.polygon().bbox())
            else:
                where = str(value)
            markers[name].append((cell_name, where))

print()
print("categories found in the results database:", len(counts))
for name in RULE_NAMES:
    print(f"   {name:20s} {counts.get(name, 'MISSING')}")
unknown = [name for name in counts if name not in RULE_NAMES]
print("categories that are not one of the six rules:", unknown)

for name in RULE_NAMES:
    for cell_name, where in markers.get(name, [])[:20]:
        print("   marker:", name, "| cell", cell_name, "| at", where)


# ---- Chunk 4: accepted violations and the assert ----
# ACCEPTED lists, per rule, how many violations were looked at and judged not real.
# None are accepted here: every rule measured 0 on the exported file.
ACCEPTED = {
    "WG width 0.15um": 0,
    "WG space 0.15um": 0,
    "M3 width 1.0um": 0,
    "M3 space 1.5um": 0,
    "M2 width 1.0um": 0,
    "M2 space 1.5um": 0,
}
assert sorted(ACCEPTED) == sorted(RULE_NAMES)
for name in RULE_NAMES:
    assert counts[name] == ACCEPTED[name], (
        f"{name}: {counts[name]} violations, {ACCEPTED[name]} accepted"
    )
print("drc chunk 4: every rule matches the ACCEPTED dictionary (all zero) - OK")


# ---- Chunk 5: self-test on a file built to break every rule ----
import klayout.db as kdb

SELFTEST_GDS = HERE / "drc_selftest.gds"
SELFTEST_RDB = HERE / "drc_selftest_results.rdb"
SELFTEST_LOG = HERE / "drc_selftest_run.txt"

test_layout = kdb.Layout()
test_layout.dbu = 0.001
test_top = test_layout.create_cell("drc_selftest")
wg_layer = test_layout.layer(1, 0)
m2_layer = test_layout.layer(45, 0)
m3_layer = test_layout.layer(49, 0)

# waveguide: one strip 0.1 wide (width rule), two boxes 0.1 apart (space rule)
test_top.shapes(wg_layer).insert(kdb.DBox(0, 0, 10, 0.1))
test_top.shapes(wg_layer).insert(kdb.DBox(20, 0, 21, 1))
test_top.shapes(wg_layer).insert(kdb.DBox(21.1, 0, 22, 1))

# M3 and M2: one strip 0.5 wide (width rule), two boxes 1.0 apart (space rule)
for layer_index, x0 in [(m3_layer, 100), (m2_layer, 200)]:
    test_top.shapes(layer_index).insert(kdb.DBox(x0, 0, x0 + 0.5, 10))
    test_top.shapes(layer_index).insert(kdb.DBox(x0 + 20, 0, x0 + 30, 10))
    test_top.shapes(layer_index).insert(kdb.DBox(x0 + 31, 0, x0 + 41, 10))

test_layout.write(str(SELFTEST_GDS))

SELFTEST_RDB.unlink(missing_ok=True)
command = [str(KLAYOUT), "-b", "-r", str(DECK),
           "-rd", f"input={SELFTEST_GDS}",
           "-rd", f"output={SELFTEST_RDB}"]
with open(SELFTEST_LOG, "w") as log_file:
    result = subprocess.run(command, stdout=log_file, stderr=subprocess.STDOUT)
print("self-test exit code:", result.returncode)
assert SELFTEST_RDB.exists(), "self-test wrote no results file"

test_database = rdb.ReportDatabase("selftest")
test_database.load(str(SELFTEST_RDB))
test_counts = {}
for category in test_database.each_category():
    total = 0
    for item in test_database.each_item_per_category(category.rdb_id()):
        total = total + 1
    test_counts[category.name()] = total

print("self-test violations per rule:")
for name in RULE_NAMES:
    print(f"   {name:20s} {test_counts.get(name, 'MISSING')}")
silent = [name for name in RULE_NAMES if test_counts.get(name, 0) == 0]
assert not silent, f"rules that did not fire on a file built to fail: {silent}"
print("drc chunk 5: all six rules fire on a file built to fail - OK")


# ---- Chunk 6: metal over waveguide census (a measurement, not a DRC rule) ----
import klayout.db as kdb

PAD_SIZE = 80.0      # um, pad
STACK_SIZE = 11.0    # um, heater via stack

census_layout = kdb.Layout()
census_layout.read(str(GDS))          # <- use the same variable you used in chunks 1-3
census_top = census_layout.top_cells()[0]
census_dbu = census_layout.dbu

m3_raw = kdb.Region(census_top.begin_shapes_rec(census_layout.find_layer(49, 0)))
m3_raw.merged_semantics = False
wg_all = kdb.Region(census_top.begin_shapes_rec(census_layout.find_layer(1, 0))).merged()

pad_boxes = kdb.Region()
stack_boxes = kdb.Region()
wires = kdb.Region()
for polygon in m3_raw.each():
    box = polygon.bbox()
    width = box.width() * census_dbu
    height = box.height() * census_dbu
    if polygon.is_box() and abs(width - PAD_SIZE) < 0.01 and abs(height - PAD_SIZE) < 0.01:
        pad_boxes.insert(polygon)
    elif polygon.is_box() and abs(width - STACK_SIZE) < 0.01 and abs(height - STACK_SIZE) < 0.01:
        stack_boxes.insert(polygon)
    else:
        wires.insert(polygon)
wires.merge()
print()
print("M3 split: pads", pad_boxes.count(), " stacks", stack_boxes.count(), " wire pieces (merged)", wires.count())

over_stacks = stack_boxes & wg_all
over_wires = wires & wg_all
print("M3 stacks over waveguide:", over_stacks.count(), "pieces, area",
      round(over_stacks.area() * census_dbu * census_dbu, 1), "um2")
print("M3 pads over waveguide:", (pad_boxes & wg_all).count(), "pieces")

crossings = 0
parallel = 0
parallel_length = 0.0
other = 0
sizes = {}
for piece in over_wires.each():
    box = piece.bbox()
    width = round(box.width() * census_dbu, 2)
    height = round(box.height() * census_dbu, 2)
    key = (width, height)
    sizes[key] = sizes.get(key, 0) + 1
    if height < 1.0 and width < 10.5:
        crossings = crossings + 1       # a 10 um wire crossing the 0.5 um waveguide
    elif height < 1.0:
        parallel = parallel + 1         # a wire lying along the waveguide
        parallel_length = parallel_length + width
    else:
        other = other + 1
print("M3 wires over waveguide: crossings", crossings, " lying along it", parallel,
      " total length along (um)", round(parallel_length, 1), " other", other)
print("piece sizes (width x height : count):")
for key in sorted(sizes):
    print("  ", key[0], "x", key[1], ":", sizes[key])


# ---- Chunk 7: asserts and pass line ----
assert pad_boxes.count() == 80, "expected 80 pads"
assert stack_boxes.count() == 112, "expected 112 via stacks"
assert (pad_boxes & wg_all).count() == 0, "a pad sits on a waveguide"
assert over_stacks.count() == 112, "every stack should sit on a waveguide"
assert crossings == 204, "perpendicular wire crossings changed: " + str(crossings)
assert parallel == 36, "wires lying along the waveguide changed: " + str(parallel)
assert abs(parallel_length - 2466.1) < 0.2, "length along the waveguide changed"
assert other == 36, "unclassified wire pieces changed: " + str(other)
print()
print("drc.py PASS: 0 violations on six generic-PDK rules (WG width/space 0.15; M2 and M3 "
      "width 1.0 / space 1.5), and all six rules fire on a file built to fail. "
      "Census (measured, not a rule): 204 wire crossings and 36 wire runs "
      "(2466 um total) over waveguide, 112 stacks over waveguide, 0 pads over waveguide; "
      "36 wire pieces unclassified. "
      "NOT checked: enclosure, density, via rules, foundry rules, "
      "any thermal or optical effect of the metal over the waveguide.")