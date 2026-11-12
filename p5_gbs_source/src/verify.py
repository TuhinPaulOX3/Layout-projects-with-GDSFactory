"""verify.py - independent checks on gds/final_P5_GBS_Source.gds.
Reads the GDS file only. It does not import cells.py."""

import sys
from pathlib import Path
import kfactory as kf
import math
import time

C = 299792458.0   # m/s
N_G = 1.93398     # Step 3 design values
WIDTH = 0.90      # um
FSR_GHZ = 200.0
PITCH = 291.5     # um
GAP_UM = 1.0      # Step 3 estimate

kdb = kf.kdb

GDS = Path(__file__).resolve().parent.parent / "gds" / "final_P5_GBS_Source.gds"

LAYERS = {
    "WG"    : (1, 0), 
    "VIA2"  : (43, 0),
    "VIA1"  : (44, 0),
    "M2"    : (45, 0),
    "HEATER": (47, 0),
    "M3"    : (49, 0),
    "FRAME" : (64, 0),
    "LABEL" : (66, 0),
}

DIE_W, DIE_H = 7978.7, 2304.9   # um, from export_final.py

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
    if li is None:
        return kdb.Region()
    return kdb.Region(top.begin_shapes_rec(li))

def chunk1(layout, top):
    print("--- chunk 1: load and sanity ---")
    tops = list(layout.top_cells())
    check("single top cell", [t.name for t in tops], len(tops) == 1)

    box = top.dbbox()
    check("die size (um)", f"{box.width():.1f} x {box.height():.1f}",
          abs(box.width() - DIE_W) < 0.06 and abs(box.height() - DIE_H) < 0.06)

    for name, lay in LAYERS.items():
        n = region(layout, top, lay).count()
        check(f"layer {name} {lay} has shapes", n, n > 0)

    li = layout.find_layer(1000, 0)
    n = 0 if li is None else kdb.Region(top.begin_shapes_rec(li)).count()
    check("layer (1000,0) failed-route marker is empty", n, n == 0)

    known = set(LAYERS.values())
    extra = [(layout.get_info(i).layer, layout.get_info(i).datatype)
             for i in layout.layer_indexes()
             if (layout.get_info(i).layer, layout.get_info(i).datatype) not in known]
    print(f"INFO  layers in file but not in my list: {extra}")


def chunk2(layout, top):
    print("--- chunk 2: optical regions ---")
    wg = region(layout, top, LAYERS["WG"]).merged()
    n = wg.count()
    dbu = layout.dbu
    sizes = sorted(
        (round(p.bbox().width() * dbu), round(p.bbox().height() * dbu))
        for p in wg.each()
    )
    print(f"INFO  bbox (w, h) in um of each region, sorted: {sizes}")
    check("optical regions (expected 18)", n, n == 18)

def chunk3(layout, top):
    print("--- chunk 3: heaters and conductors ---")
    heaters = region(layout, top, LAYERS["HEATER"]).merged()
    check("heater regions (expected 32)", heaters.count(), heaters.count() == 32)
    for name in ("M2", "M3"):
        r = region(layout, top, LAYERS[name]).merged()
        touching = heaters.interacting(r).count()
        print(f"INFO  {name}: {r.count()} regions; heaters touching it: "
              f"{touching} of {heaters.count()}")

def chunk4(layout, top):
    print("--- chunk 4: heater short-circuit test ---")
    from collections import Counter
    dbu = layout.dbu
    heaters = region(layout, top, LAYERS["HEATER"]).merged()
    m3 = region(layout, top, LAYERS["M3"]).merged()

    bad = []
    for h in heaters.each():
        n = m3.interacting(kdb.Region(h)).count()
        if n != 2:
            c = h.bbox().center()
            bad.append((round(c.x * dbu), round(c.y * dbu), n))
    check("every heater touches exactly 2 M3 regions (bad: x, y, count)",
          bad if bad else "none", not bad)

    hist = dict(sorted(Counter(
        heaters.interacting(kdb.Region(p)).count() for p in m3.each()).items()))
    check("heaters per M3 region (expected {0: 32, 1: 36, 2: 4, 4: 5})",
          hist, hist == {0: 32, 1: 36, 2: 4, 4: 5})

def chunk5(layout, top):
    print("--- chunk 5: rings ---")
    dbu = layout.dbu
    polys = list(region(layout, top, LAYERS["WG"]).merged().each())
    rings = [p for p in polys
             if 240 < p.bbox().width() * dbu < 255
             and 240 < p.bbox().height() * dbu < 255]
    network = max(polys, key=lambda p: p.bbox().width())
    check("ring pieces found", len(rings), len(rings) == 4)
    rings.sort(key=lambda p: p.bbox().center().y)

    for i, p in enumerate(rings, 1):
        length = p.area() * dbu * dbu / WIDTH            # um, area / width
        fsr = C / (N_G * length * 1e-6) / 1e9            # GHz
        check(f"ring{i} circumference (um) / FSR (GHz)",
              f"{length:.3f} / {fsr:.3f}", abs(fsr - FSR_GHZ) < 0.2)

    ys = [p.bbox().center().y * dbu for p in rings]
    pitches = [round(b - a, 3) for a, b in zip(ys, ys[1:])]
    check("ring y pitch (um, expected 291.5)", pitches,
          all(abs(x - PITCH) < 0.01 for x in pitches))

    net = kdb.Region(network)
    for i, p in enumerate(rings, 1):
        r = kdb.Region(p)
        lo, hi = 0, 3000                                 # dbu, bisect on separation
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if r.separation_check(net, mid).count() > 0:
                hi = mid
            else:
                lo = mid
        gap = (hi - 1) * dbu
        check(f"ring{i} gap to bus (um)", f"{gap:.3f}", abs(gap - GAP_UM) < 0.01)

def main():
    layout = load()
    top = list(layout.top_cells())[0]

    chunk1(layout, top)
    chunk2(layout, top)
    chunk3(layout, top)
    chunk4(layout, top)
    chunk5(layout, top)

    
    print()
    print("FAILED: " + ", ".join(failures) if failures else "all checks passed")
    print("NOT CHECKED: AMZI delta-L (needs a reference build), terminator scatter, "
          "reject/quantum isolation spacing (drc.py), optical performance, "
          "gap value against real coupling (Step 3 estimate), port names (not stored in the GDS)")
    sys.exit(1 if failures else 0)

    for fn in (chunk1, chunk2, chunk3, chunk4, chunk5):
        t0 = time.perf_counter()
        fn(layout, top)
        print(f"      [{fn.__name__}: {time.perf_counter() - t0:.1f} s]")

if __name__ == "__main__":
    main()