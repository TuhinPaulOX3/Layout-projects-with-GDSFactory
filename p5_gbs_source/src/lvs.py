"""lvs.py - connectivity checks on gds/final_P5_GBS_Source.gds.
Compares what the GDS connects against the hand-copied design plan (the pad plan
in cells.metal_routing). Reads the GDS only."""
import sys
from pathlib import Path
import klayout.db as kdb

GDS = Path(__file__).resolve().parent.parent / "gds" / "final_P5_GBS_Source.gds"
HEATER = (47, 0)
M3 = (49, 0)
N_PADS = 77
GROUPS = {   # name: (signal pads in ascending-y order, ground pad, heater pitch in um)
    "rings":         ([4, 5, 6, 7], 8, 291.5),
    "filter1":       ([12, 13, 14, 15], 16, 291.5),
    "filter2":       ([18, 19, 20, 21], 22, 291.5),
    "filter3":       ([24, 25, 26, 27], 28, 291.5),
    "phase":         ([31, 32, 33, 34], 35, 291.5),
    "mesh_phi_c1":   ([39, 40], 41, 583.0),
    "mesh_theta_c1": ([44, 45], 46, 583.0),
    "mesh_phi_c3":   ([58, 59], 60, 583.0),
    "mesh_theta_c3": ([70, 71], 72, 583.0),
}
SINGLES = {"mesh_phi_c2": (47, 48), "mesh_theta_c2": (49, 50),
           "mesh_phi_c4": (73, 74), "mesh_theta_c4": (75, 76)}
CHAIN = ["rings", "filter1", "filter2", "filter3", "phase",
         "mesh_phi_c1", "mesh_theta_c1", "mesh_phi_c2", "mesh_theta_c2",
         "mesh_phi_c3", "mesh_theta_c3", "mesh_phi_c4", "mesh_theta_c4"]
# Pad plan, copied from the metal_routing comment. Pads are numbered left to right.
GROUND = {8: 4, 16: 4, 22: 4, 28: 4, 35: 4, 41: 2, 46: 2, 60: 2, 72: 2}  # pad: heaters
SIGNAL = [4, 5, 6, 7, 12, 13, 14, 15, 18, 19, 20, 21, 24, 25, 26, 27,
          31, 32, 33, 34, 39, 40, 44, 45, 47, 48, 49, 50, 58, 59,
          70, 71, 73, 74, 75, 76]
PLAN = {p: 0 for p in range(1, N_PADS + 1)}
PLAN.update(GROUND)
PLAN.update({p: 1 for p in SIGNAL})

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

def chunk1(layout, top):
    print("--- chunk 1: pads and nets ---")
    dbu = layout.dbu
    heaters = region(layout, top, HEATER).merged()
    m3 = region(layout, top, M3).merged()

    # Wires are 10 um wide and vanish when eroded by 20 um; 80 um pads leave a core.
    cores = sorted(m3.sized(-round(20.0 / dbu)).each(), key=lambda p: p.bbox().center().x)
    ys = [c.bbox().center().y * dbu for c in cores]
    check(f"pads found (expected {N_PADS}), all in one row",
          f"{len(cores)}, y spread {max(ys) - min(ys):.2f} um",
          len(cores) == N_PADS and max(ys) - min(ys) < 10.0)

    pads_per_net = []
    measured = {}
    for net in m3.each():
        r = kdb.Region(net)
        here = [i for i, c in enumerate(cores, 1)
                if net.bbox().overlaps(c.bbox()) and not (kdb.Region(c) & r).is_empty()]
        pads_per_net.append(len(here))
        if len(here) == 1:
            measured[here[0]] = heaters.interacting(r).count()
    bad = [n for n in pads_per_net if n != 1]
    check("every M3 net carries exactly one pad", f"{len(pads_per_net)} nets, "
          f"{len(bad)} with a different pad count", not bad)

    shown = {p: n for p, n in sorted(measured.items()) if n}
    print(f"INFO  heaters per pad (pad: heaters, empty pads left out): {shown}")
    diff = {p: (measured.get(p), PLAN[p]) for p in PLAN if measured.get(p) != PLAN[p]}
    check("heaters per pad match the pad plan (diffs as pad: (measured, plan))",
          diff if diff else "none", not diff)

def heater_rows(layout, top):
    dbu = layout.dbu
    heaters = region(layout, top, HEATER).merged()
    m3 = region(layout, top, M3).merged()
    cores = sorted(m3.sized(-round(20.0 / dbu)).each(), key=lambda p: p.bbox().center().x)
    nets = []   # (net region, its bbox, pad index)
    for net in m3.each():
        r = kdb.Region(net)
        for i, c in enumerate(cores, 1):
            if net.bbox().overlaps(c.bbox()) and not (kdb.Region(c) & r).is_empty():
                nets.append((r, r.bbox(), i))
                break
    rows = []
    for h in heaters.each():
        hr = kdb.Region(h)
        pads = sorted(i for r, rb, i in nets
                      if rb.overlaps(h.bbox()) and not hr.interacting(r).is_empty())
        box = h.bbox()
        rows.append((pads, box.center().x * dbu, box.center().y * dbu,
                     box.width() * dbu, box.height() * dbu))
    return sorted(rows)

def chunk2(layout, top):
    print("--- chunk 2: heater identity ---")
    rows = heater_rows(layout, top)
    if "--probe" in sys.argv:
        for pads, x, y, w, ht in rows:
            print(f"      pads {pads}  x={x:.1f} y={y:.1f} um  box {w:.0f} x {ht:.0f} um")
    check("heaters found (expected 32)", len(rows), len(rows) == 32)

    xs = {}
    for name, (signals, ground, pitch) in GROUPS.items():
        hs = sorted((r for r in rows if ground in r[0]), key=lambda r: r[2])
        order = [[p for p in r[0] if p != ground][0] for r in hs if len(r[0]) == 2]
        dy = [round(b[2] - a[2], 1) for a, b in zip(hs, hs[1:])]
        same_x = bool(hs) and max(r[1] for r in hs) - min(r[1] for r in hs) < 0.1
        ok = order == signals and same_x and all(abs(d - pitch) < 0.1 for d in dy)
        check(f"{name}: signal pads {signals} in y order, ground {ground}, pitch {pitch}",
              f"pads {order}, pitch {dy}, same x {same_x}", ok)
        xs[name] = hs[0][1] if hs else None
    for name, pads in SINGLES.items():
        hs = [r for r in rows if r[0] == list(pads)]
        check(f"{name}: exactly one heater on pads {list(pads)}", len(hs), len(hs) == 1)
        xs[name] = hs[0][1] if hs else None

    if all(v is not None for v in xs.values()):
        seq = [xs[n] for n in CHAIN]
        check("groups ordered along x as the optical chain", [round(v) for v in seq],
              all(b > a for a, b in zip(seq, seq[1:])))
        d = [round(xs["filter2"] - xs["filter1"], 1), round(xs["filter3"] - xs["filter2"], 1)]
        check("filter stage pitch equal", d, abs(d[0] - d[1]) < 0.1)
        off = [round(xs[f"mesh_theta_c{i}"] - xs[f"mesh_phi_c{i}"], 1) for i in (1, 2, 3, 4)]
        check("mesh phi-to-theta offset equal in all four columns", off, max(off) - min(off) < 0.1)
        phi = [xs[f"mesh_phi_c{i}"] for i in (1, 2, 3, 4)]
        dp = [round(b - a, 1) for a, b in zip(phi, phi[1:])]
        check("mesh column pitch equal", dp, max(dp) - min(dp) < 0.1)

WG = (1, 0)
FACET_PITCH_UM = 127.0

def chunk3(layout, top):
    print("--- chunk 3: couplers ---")
    dbu = layout.dbu
    polys = list(region(layout, top, WG).merged().each())
    network = max(polys, key=lambda p: p.bbox().width())
    x_west = min(p.bbox().left for p in polys)
    x_east = max(p.bbox().right for p in polys)

    def tips(x):
        out = []
        for poly in polys:
            for e in poly.each_edge():
                if e.dx() == 0 and e.p1.x == x:
                    out.append(((e.p1.y + e.p2.y) / 2 * dbu, abs(e.dy()) * dbu * 1000,
                                poly is network))
        return sorted(out, reverse=True)      # top to bottom

    for name, x, count, connected in (("west", x_west, 5, {3}),
                                      ("east", x_east, 13, {3, 6, 8, 11})):
        t = tips(x)
        pitch = [round(a[0] - b[0], 1) for a, b in zip(t, t[1:])]
        ok = (len(t) == count and all(abs(w - 250) < 1 for _, w, _ in t)
              and all(abs(p - FACET_PITCH_UM) < 0.1 for p in pitch))
        check(f"{name} facet: {count} tips of 250 nm at {FACET_PITCH_UM} um pitch",
              f"{len(t)} tips, widths {sorted({round(w) for _, w, _ in t})} nm, "
              f"pitch {sorted(set(pitch))}", ok)
        ranks = {i for i, (_, _, conn) in enumerate(t, 1) if conn}
        check(f"{name} facet: tips joined to the network, by rank from the top "
              f"(expected {sorted(connected)})", sorted(ranks), ranks == connected)

def main():
    layout = load()
    top = list(layout.top_cells())[0]
    chunks = {"1": chunk1, "2": chunk2, "3": chunk3}
    picked = [a for a in sys.argv[1:] if a in chunks] or list(chunks)
    for key in picked:
        chunks[key](layout, top)
    print()
    print("FAILED: " + ", ".join(failures) if failures else "all checks passed")
    print("NOT CHECKED: that the pad plan and the coupler chip numbers are right (both are "
          "hand-copied from cells.py), heater identity beyond position (no device labels in "
          "the GDS), which output reaches which mesh rail, optical paths inside the network "
          "(no ports in the GDS), terminator scatter, isolation spacing between reject and "
          "quantum paths")
    sys.exit(1 if failures else 0)

if __name__ == "__main__":
    main()