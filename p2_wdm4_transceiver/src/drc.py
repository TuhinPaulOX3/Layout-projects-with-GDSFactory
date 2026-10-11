from pathlib import Path
import subprocess
from gplugins.klayout.drc import write_drc, count_drc
from gdsfactory.gpdk import LAYER
import klayout.rdb as rdb

HERE    = Path(__file__).resolve().parent
GDS     = HERE.parent / "gds" / "final_P2_WDM4.gds"
DECK    = HERE / "p2_generic_drc.lydrc"
RDB     = HERE / "p2_drc_results.rdb"
LOG     = HERE / "drc_run.txt"
KLAYOUT = Path(r"C:\Users\tuhin\AppData\Roaming\KLayout\klayout_app.exe")

rules = [
    write_drc.check_width(value=0.15, layer="WG"),
    write_drc.check_space(value=0.15, layer="WG"),
    write_drc.check_width(value=1.0,  layer="M3"),
    write_drc.check_space(value=1.5,  layer="M3"),
]

write_drc.write_drc_deck_macro(
    rules=rules,
    layers=LAYER,
    name="p2_generic_drc",
    filepath=str(DECK),
)
print("deck written:", DECK)

text = DECK.read_text(encoding="utf-8")

OLD = 'report("p2_generic_drc DRC")'
NEW = 'source($input)\nreport("p2_generic_drc DRC", $output)'

assert text.count(OLD) == 1, text.count(OLD)
text = text.replace(OLD, NEW, 1)
DECK.write_text(text, encoding="utf-8")

print(text[text.index("<text>"):][:500])

RDB.unlink(missing_ok=True)

cmd = [str(KLAYOUT), "-b", "-r", str(DECK),
       "-rd", f"input={GDS}",
       "-rd", f"output={RDB}"]

with open(LOG, "w") as f:
    result = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)

print("exit code:", result.returncode)
print(LOG.read_text())
assert RDB.exists(), "KLayout finished without writing the results file"

results = count_drc.count_drc(rdb_path=str(RDB))
print(results)

db = rdb.ReportDatabase()
db.load(str(RDB))

for item in db.each_item():
    cat  = db.category_by_id(item.category_id()).name()
    cell = db.cell_by_id(item.cell_id()).name()
    for v in item.each_value():
        c = v.edge_pair().bbox().center()
        print(f"{cat} | {cell} | x={c.x:.1f} y={c.y:.1f}")


ACCEPTED = {"WG width 0.15um": 24}     # 12 unused edge couplers x 2 corners, see finding
found = {k: v for k, v in results.items() if k != "total"}
assert found == ACCEPTED, f"DRC result changed: {found}"
print("drc(): only the documented finding remains")