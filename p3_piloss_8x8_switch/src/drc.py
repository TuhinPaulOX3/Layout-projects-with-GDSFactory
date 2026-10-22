"""drc.py - design-rule check of gds/final_P3_PILOSS_8x8.gds.

Scope: six generic-PDK rules (WG, M3, M2 minimum width and minimum space), run by
KLayout in batch mode on the exported file. These are generic values chosen to match
P1 and P2, NOT foundry rules. It does not check enclosure, density, via rules, metal
over waveguide, or anything the generic PDK does not define. A pass means only that
the six written rules show no violation beyond the ACCEPTED dictionary.
"""
from pathlib import Path

from gplugins.klayout.drc import write_drc
from gdsfactory.gpdk import LAYER

HERE = Path(__file__).resolve().parent
GDS = HERE.parent / "gds" / "final_P3_PILOSS_8x8.gds"
DECK = HERE / "p3_generic_drc.lydrc"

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
    name="p3_generic_drc",
    filepath=str(DECK),
)
print("deck written:", DECK)

text = DECK.read_text(encoding="utf-8")
for declaration in ["WG = input(1, 0)", "M2 = input(45, 0)", "M3 = input(49, 0)"]:
    assert declaration in text, f"layer declaration missing: {declaration}"

OLD = 'report("p3_generic_drc DRC")'
NEW = 'source($input)\nreport("p3_generic_drc DRC", $output)'
assert text.count(OLD) == 1, text.count(OLD)
DECK.write_text(text.replace(OLD, NEW, 1), encoding="utf-8")

patched = DECK.read_text(encoding="utf-8")
assert "source($input)" in patched and "$output" in patched
print("deck patched for batch mode")
print("drc chunk 1: deck has 6 rules, layers declared, source and report wired - OK")

# ---- Chunk 2: run KLayout in batch mode ----
import subprocess

KLAYOUT = Path(r"C:\Users\tuhin\AppData\Roaming\KLayout\klayout_app.exe")
RDB = HERE / "p3_drc_results.rdb"
LOG = HERE / "drc_run.txt"

assert KLAYOUT.exists(), f"KLayout not found at {KLAYOUT}"
assert GDS.exists(), f"exported GDS not found at {GDS}"

RDB.unlink(missing_ok=True)

command = [str(KLAYOUT), "-b", "-r", str(DECK),
           "-rd", f"input={GDS}",
           "-rd", f"output={RDB}"]

with open(LOG, "w") as log_file:
    result = subprocess.run(command, stdout=log_file, stderr=subprocess.STDOUT)

print("exit code:", result.returncode)
print("log:")
print(LOG.read_text())
assert RDB.exists(), "KLayout finished without writing the results file"
print("results file size (bytes):", RDB.stat().st_size)
print("drc chunk 2: KLayout ran and wrote the results database - OK")


# ---- Chunk 3: count violations per rule and locate each marker ----
from gplugins.klayout.drc import count_drc
import klayout.rdb as rdb

RULE_NAMES = ["WG width 0.15um", "WG space 0.15um",
              "M3 width 1.0um", "M3 space 1.5um",
              "M2 width 1.0um", "M2 space 1.5um"]

results = count_drc.count_drc(rdb_path=str(RDB))
print("count_drc result:", results)
print()
print("violations per rule:")
for name in RULE_NAMES:
    print(f"   {name:18s} {results.get(name, 0)}")
unknown = [k for k in results if k not in RULE_NAMES and k != "total"]
print("rule names in the results that are not in the deck:", unknown)

db = rdb.ReportDatabase()
db.load(str(RDB))
markers = []
for item in db.each_item():
    category = db.category_by_id(item.category_id()).name()
    cell_name = db.cell_by_id(item.cell_id()).name()
    for value in item.each_value():
        if value.is_edge_pair():
            center = value.edge_pair().bbox().center()
        else:
            center = value.bbox().center()
        markers.append((category, cell_name, center.x, center.y))
print()
print("markers located:", len(markers))
for marker in markers:
    print(f"   {marker[0]} | {marker[1]} | x={marker[2]:.1f} y={marker[3]:.1f}")
print("drc chunk 3: counted and located (nothing asserted yet)")


# ---- Chunk 4: prove the deck can fire, using a file built to fail ----
import klayout.db as kdb

SELFTEST_GDS = HERE / "drc_selftest.gds"
SELFTEST_RDB = HERE / "drc_selftest.rdb"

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
# M3: one strip 0.5 wide (width rule), two boxes 1.0 apart (space rule)
test_top.shapes(m3_layer).insert(kdb.DBox(100, 0, 100.5, 10))
test_top.shapes(m3_layer).insert(kdb.DBox(120, 0, 130, 10))
test_top.shapes(m3_layer).insert(kdb.DBox(131, 0, 141, 10))
# M2: the same pattern
test_top.shapes(m2_layer).insert(kdb.DBox(200, 0, 200.5, 10))
test_top.shapes(m2_layer).insert(kdb.DBox(220, 0, 230, 10))
test_top.shapes(m2_layer).insert(kdb.DBox(231, 0, 241, 10))
test_layout.write(str(SELFTEST_GDS))

SELFTEST_RDB.unlink(missing_ok=True)
command = [str(KLAYOUT), "-b", "-r", str(DECK),
           "-rd", f"input={SELFTEST_GDS}",
           "-rd", f"output={SELFTEST_RDB}"]
with open(HERE / "drc_selftest_run.txt", "w") as log_file:
    result = subprocess.run(command, stdout=log_file, stderr=subprocess.STDOUT)
print("self-test exit code:", result.returncode)
assert SELFTEST_RDB.exists(), "self-test wrote no results file"

selftest_results = count_drc.count_drc(rdb_path=str(SELFTEST_RDB))
print("self-test violations per rule:")
for name in RULE_NAMES:
    print(f"   {name:18s} {selftest_results.get(name, 0)}")
silent = [name for name in RULE_NAMES if selftest_results.get(name, 0) == 0]
assert not silent, f"rules that did not fire on a file built to fail: {silent}"
print("drc chunk 4: all six rules fire on a file built to fail - OK")


# ---- Chunk 5: metal over waveguide census (a measurement, not a DRC rule) ----
# The generic PDK defines no rule for metal crossing a waveguide, so DRC cannot judge
# it. This counts where M3 lies over the waveguide layer, split by where the M3 comes
# from, so the number can be written down instead of left unknown.
import klayout.db as kdb

chip = kdb.Layout()
chip.read(str(GDS))
chip_top = chip.top_cells()[0]
m3_index = chip.find_layer(49, 0)
wg_index = chip.find_layer(1, 0)
unit = chip.dbu

element_m3 = kdb.Region()
other_m3 = kdb.Region()


def split_m3(cell, transformation):
    for instance in cell.each_inst():
        child = instance.cell
        placed = transformation * instance.trans
        if child.name.startswith("switch_element"):
            element_m3.insert(kdb.Region(child.begin_shapes_rec(m3_index)).transformed(placed))
        else:
            other_m3.insert(kdb.Region(child.shapes(m3_index)).transformed(placed))
            split_m3(child, placed)


split_m3(chip_top, kdb.ICplxTrans())
other_m3.insert(kdb.Region(chip_top.shapes(m3_index)))
waveguide = kdb.Region(chip_top.begin_shapes_rec(wg_index)).merged()

inside_elements = waveguide & element_m3.merged()
routes_and_pads = waveguide & other_m3.merged()
print("M3 inside switch elements over WG:", inside_elements.count(),
      "pieces,", round(inside_elements.area() * unit * unit, 1), "um2")
print("M3 routes and pads over WG:       ", routes_and_pads.count(),
      "pieces,", round(routes_and_pads.area() * unit * unit, 1), "um2")
box = routes_and_pads.bbox()
print("route crossings span x", round(box.left * unit, 1), "to", round(box.right * unit, 1),
      " y", round(box.bottom * unit, 1), "to", round(box.top * unit, 1))

assert inside_elements.count() == 128, "expected one terminal pad over the heater per terminal"
assert routes_and_pads.count() == 438, "route crossing count changed"
print("drc chunk 5: M3 over waveguide measured - 128 inside elements, 438 from routes (recorded, not a DRC rule)")


# ---- Chunk 6: record the accepted result and finish ----
# Measured in chunk 3: no violation on any of the six rules. Nothing is accepted.
# If a later layout change adds a finding, this assert fails and the finding has to
# be examined, classified, and written here with a cause.
ACCEPTED = {}

found = {}
for name in results:
    if name != "total":
        found[name] = results[name]
assert found == ACCEPTED, f"DRC result changed: {found}"
assert results.get("total", 0) == 0, results
print("drc: no violations on 6 generic-PDK rules (WG, M3, M2 width and space);",
      "deck proven to fire on a file built to fail;",
      "not checked: foundry rules, enclosure, density, metal over waveguide (see chunk 5)")