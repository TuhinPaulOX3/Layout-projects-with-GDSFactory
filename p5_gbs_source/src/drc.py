"""drc.py - design-rule checks on gds/final_P5_GBS_Source.gds.
Self-check against the CORNERSTONE SiN MPW 9 design-rules numbers, applied to
our generic-PDK layers by analogy. Not a foundry signoff. Reads the GDS only."""

import sys
from pathlib import Path
import klayout.db as kdb

GDS = Path(__file__).resolve().parent.parent / "gds" / "final_P5_GBS_Source.gds"

WG = (1, 0)
MIN_WIDTH_UM = 0.25   # MPW 9 Table 2, GDS 203/204
MIN_GAP_UM = 0.25
NO_LIMIT_UM = 0.35    # no length limit above this width (Table 2 footnote)
ANGLE_LIMIT = 80      # ignore near-90 degree corners; they have no real width
LENGTH_LIMIT_UM = 20.0

HEATER = (47, 0)
M3 = (49, 0)
MIN_HEATER_WIDTH_UM = 0.6    # MPW 9 Table 2, GDS 39
MIN_HEATER_GAP_UM = 10.0
MIN_METAL_WIDTH_UM = 2.0     # MPW 9 Table 2, GDS 41 (contact pads), applied to M3
MIN_METAL_GAP_UM = 10.0

failures = []

def check(name, measured, ok):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {measured}")
    if not ok:
        failures.append(name)

def load():
    layout = kdb.Layout()
    layout.read(str(GDS))
    return layout

def region(layout, top, layer):
    li = layout.find_layer(*layer)
    return kdb.Region() if li is None else kdb.Region(top.begin_shapes_rec(li))

def smallest_flagged(count_at, hi=3000):
    """Smallest distance (dbu) at which the check flags something, minus one.
    That equals the minimum width or gap actually present in the layout."""
    if count_at(hi) == 0:
        return None
    lo = 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if count_at(mid) > 0:
            hi = mid
        else:
            lo = mid
    return hi - 1

def where(edge_pairs, dbu, limit=30):
    rows = sorted(
        (ep.bbox().center().x * dbu, ep.bbox().center().y * dbu,
         ep.bbox().width() * dbu * 1000, ep.bbox().height() * dbu * 1000)
        for ep in edge_pairs.each())
    print(f"      {len(rows)} flags; first {min(limit, len(rows))} by x:")
    for x, y, w, h in rows[:limit]:
        print(f"      x={x:.1f} y={y:.1f} um, flag box {w:.0f} x {h:.0f} nm")

# Probes kept as history: they showed the 26 "tip flags" were 89.8-degree corner
# artefacts of width_check (fixed with ignore_angle), not real narrow tips.
# Run with `python drc.py --probe` to print them.
def facet_edges(wg, dbu):
    x0 = min(p.bbox().left for p in wg.each())
    rows = []
    for poly in wg.each():
        for e in poly.each_edge():
            if e.dx() == 0 and e.p1.x == x0:
                rows.append(((e.p1.y + e.p2.y) / 2 * dbu, abs(e.dy()) * dbu * 1000))
    for y, length in sorted(rows):
        print(f"      west facet edge at y={y:.1f} um, length {length:.0f} nm")

def tip_vertices(wg, dbu, y_um):
    x0 = min(p.bbox().left for p in wg.each()) * dbu
    for poly in wg.each():
        pts = [(pt.x * dbu, pt.y * dbu) for pt in poly.each_point_hull()]
        if any(abs(x - x0) < 1e-6 and abs(y - y_um) < 0.2 for x, y in pts):
            near = [(round(x, 3), round(y, 3)) for x, y in pts if x < x0 + 3]
            print(f"      y={y_um}: {len(pts)} vertices; near the facet: {near}")

def minimum(count_at, dbu, hi_um=30.0):
    """Smallest width or gap in the layout (um), or None if it is above hi_um."""
    v = smallest_flagged(count_at, hi=round(hi_um / dbu))
    return None if v is None else v * dbu

def rule(name, value, limit):
    shown = "> 30 um" if value is None else f"{value:.3f} um"
    check(f"{name} (rule >= {limit} um)", shown,
          value is None or value >= limit - 1e-9)

def chunk1(layout, top):
    print("--- chunk 1: waveguide width and gap ---")
    dbu = layout.dbu
    wg = region(layout, top, WG).merged()

    w = smallest_flagged(lambda d: wg.width_check(d, ignore_angle=ANGLE_LIMIT).count())
    g = smallest_flagged(lambda d: wg.space_check(d).count())
    check(f"minimum waveguide width in layout (rule >= {MIN_WIDTH_UM} um)",
          f"{w * dbu:.3f} um", w * dbu >= MIN_WIDTH_UM - 1e-9)
    check(f"minimum waveguide gap in layout (rule >= {MIN_GAP_UM} um)",
          f"{g * dbu:.3f} um", g * dbu >= MIN_GAP_UM - 1e-9)

    narrow = wg.width_check(round(NO_LIMIT_UM / dbu), ignore_angle=ANGLE_LIMIT).polygons().merged()
    centres = [p.bbox().center().x * dbu for p in narrow.each()]
    mid_x = top.dbbox().center().x
    west = sum(1 for x in centres if x < mid_x)
    print(f"INFO  spots narrower than {NO_LIMIT_UM} um: {len(centres)} "
          f"({west} on the west half, {len(centres) - west} on the east half)")
    print("INFO  where width is below the 0.25 um rule:")
    where(wg.width_check(round(MIN_WIDTH_UM / dbu), ignore_angle=ANGLE_LIMIT), dbu)
    print("INFO  where gap is below 0.26 um:")
    where(wg.space_check(260), dbu, limit=5)
    if "--probe" in sys.argv:
        print("INFO  west facet edges:")
        facet_edges(wg, dbu)
        print("INFO  tip vertices:")
        tip_vertices(wg, dbu, -254.0)
        tip_vertices(wg, dbu, 0.0)

def chunk2(layout, top):
    print("--- chunk 2: 250 nm length rule ---")
    dbu = layout.dbu
    wg = region(layout, top, WG).merged()
    narrow = wg.width_check(round(NO_LIMIT_UM / dbu), ignore_angle=ANGLE_LIMIT).polygons().merged()
    rows = sorted(
        (max(p.bbox().width(), p.bbox().height()) * dbu,
         p.bbox().center().x * dbu, p.bbox().center().y * dbu)
        for p in narrow.each())
    print(f"INFO  {len(rows)} narrow spots; the 8 longest (um, x, y):")
    for length, x, y in rows[::-1]:
        print(f"      {length:.1f} um at x={x:.1f} y={y:.1f}")
    longest = rows[-1][0]
    check(f"longest section under {NO_LIMIT_UM} um wide (rule <= {LENGTH_LIMIT_UM} um)",
          f"{longest:.1f} um", longest <= LENGTH_LIMIT_UM)

def chunk3(layout, top):
    print("--- chunk 3: heaters and metal ---")
    dbu = layout.dbu
    heaters = region(layout, top, HEATER).merged()
    m3 = region(layout, top, M3).merged()
    wg = region(layout, top, WG).merged()

    rule("heater width",
         minimum(lambda d: heaters.width_check(d, ignore_angle=ANGLE_LIMIT).count(), dbu),
         MIN_HEATER_WIDTH_UM)
    grown = heaters.sized(round(MIN_HEATER_GAP_UM / dbu / 2) - 1).merged()
    check(f"no two heaters closer than {MIN_HEATER_GAP_UM} um "
          f"(heater regions before / after growing)",
          f"{heaters.count()} / {grown.count()}", grown.count() == heaters.count())
    print(f"INFO  heater gaps below {MIN_HEATER_GAP_UM} um:")
    where(heaters.space_check(round(MIN_HEATER_GAP_UM / dbu)), dbu, limit=10)
    rule("M3 width",
         minimum(lambda d: m3.width_check(d, ignore_angle=ANGLE_LIMIT).count(), dbu),
         MIN_METAL_WIDTH_UM)
    rule("M3 gap",
         minimum(lambda d: m3.space_check(d).count(), dbu), MIN_METAL_GAP_UM)

    over = m3 & wg
    stray = over.not_interacting(heaters)
    print(f"INFO  M3 over waveguide: {over.count()} overlaps, "
          f"{stray.count()} of them not touching a heater")
    for p in list(stray.each())[:5]:
        c = p.bbox().center()
        print(f"      stray overlap at x={c.x * dbu:.1f} y={c.y * dbu:.1f} um, "
              f"{p.bbox().width() * dbu:.1f} x {p.bbox().height() * dbu:.1f} um")
    print("OPEN  no foundry rule for metal over waveguide; recorded as a known gap")

def chunk4(layout, top):
    print("--- chunk 4: facet to die edge ---")
    dbu = layout.dbu
    die = top.dbbox()
    box = region(layout, top, WG).merged().bbox()
    west = box.left * dbu - die.left
    east = die.right - box.right * dbu
    print(f"INFO  waveguide facet to die outer edge: west {west:.1f} um, east {east:.1f} um")
    print("OPEN  no facet-to-edge rule in the MPW 9 design-rules document; "
          "ask cornerstone@soton.ac.uk")
    

def main():
    layout = load()
    top = list(layout.top_cells())[0]
    chunks = {"1": chunk1, "2": chunk2, "3": chunk3, "4": chunk4}
    picked = [a for a in sys.argv[1:] if a in chunks] or list(chunks)
    for key in picked:
        chunks[key](layout, top)
    print()
    print("FAILED: " + ", ".join(failures) if failures else "all checks passed")
    print("NOT CHECKED: the foundry's own deck on real CORNERSTONE layers (our layers are "
          "stand-ins), facet-to-edge rule (not in the document), isolation spacing between "
          "reject and quantum paths (needs net identity), heater/contact overlap of 2 um "
          "(recommended, not a rule), 10 um waveguide spacing (recommended; MMI ports are "
          "1.25 um apart by design), cladding openings (not drawn), layer pair 203/204 "
          "(one waveguide layer drawn)")
    sys.exit(1 if failures else 0)

if __name__ == "__main__":
    main()