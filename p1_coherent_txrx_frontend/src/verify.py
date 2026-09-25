"""
verify.py — geometric sanity checks for the P1 coherent transceiver die.

Run against a built Component (typically die_frame()) after the layout is
otherwise final. These are pre-DRC/LVS sanity checks, not a substitute for
Steps 7 (DRC) and 8 (LVS).
"""

import gdstk
import klayout.db as kdb
import gdsfactory as gf

gf.gpdk.PDK.activate()


# ---------------------------------------------------------------------
# Check 1 — router error layer must be empty
# ---------------------------------------------------------------------
def check_1_no_router_errors(c):
    errors = c.get_polygons().get((1000, 0), [])
    assert len(errors) == 0, f"Layer 1000/0 is non-empty: {len(errors)} error markers found"
    print("Check 1 passed: no router error markers")


# ---------------------------------------------------------------------
# Check 2 — merged vs raw area per layer (finds unexpected overlaps)
# ---------------------------------------------------------------------
def check_2_area_per_layer(c, tolerance=1e-6):
    dbu = c.kcl.dbu
    for layer, polys in c.get_polygons().items():
        pts_list = [[(pt.x*dbu, pt.y*dbu) for pt in p.each_point_hull()] for p in polys]
        raw_area = sum(abs(gdstk.Polygon(pts).area()) for pts in pts_list)
        merged = gdstk.boolean([gdstk.Polygon(pts) for pts in pts_list], [], "or")
        merged_area = sum(abs(m.area()) for m in merged)
        if raw_area - merged_area > tolerance:
            print(f"layer {layer}: raw={raw_area:.3f}  merged={merged_area:.3f}  "
                  f"overlap={raw_area - merged_area:.3f}")
    print("Check 2 complete: review flagged layers above (if any)")


# ---------------------------------------------------------------------
# Check 3 — every electrical net has a reachable pad, no floating metal
# ---------------------------------------------------------------------
def check_3_pads_per_net(c, metal_layer=24):
    dbu = c.kcl.dbu
    metal_polys = [
        gdstk.Polygon([(pt.x*dbu, pt.y*dbu) for pt in p.each_point_hull()])
        for p in c.get_polygons().get(metal_layer, [])
    ]
    merged_regions = gdstk.boolean(metal_polys, [], "or")

    pad_names = [p.name for p in c.ports if p.port_type == "electrical"]
    pad_positions = [
        (p.name, p.center[0], p.center[1])
        for p in c.ports if p.port_type == "electrical"
    ]

    empty_regions = 0
    all_contained = set()
    for region in merged_regions:
        contained = [
            name for name, x, y in pad_positions
            if gdstk.inside([(x, y)], region)[0]
        ]
        if len(contained) == 0:
            empty_regions += 1
        all_contained.update(contained)

    missing = set(pad_names) - all_contained

    print(f"{len(merged_regions)} connected metal regions, "
          f"{len(pad_positions)} electrical ports")
    print(f"{empty_regions} regions have zero ports (floating metal)")
    print(f"{len(missing)} electrical ports not found in any region: {sorted(missing)}")

    assert empty_regions == 0, "floating metal detected"
    assert len(missing) == 0, "unreachable ports detected"
    print("Check 3 passed")


# ---------------------------------------------------------------------
# Check 4 — optical region count vs predicted value
# ---------------------------------------------------------------------
def check_4_optical_regions(c, predicted, layer=1):
    polys = c.get_polygons().get(layer, [])
    n = len(polys)

    parent = list(range(n))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    def union(i, j):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj

    for i in range(n):
        for j in range(i+1, n):
            if polys[i].touches(polys[j]):
                union(i, j)

    actual = len(set(find(i) for i in range(n)))
    print(f"predicted={predicted}  actual={actual}")
    if actual != predicted:
        print("MISMATCH — investigate before proceeding")
    else:
        print("Check 4 passed")
    return actual


# ---------------------------------------------------------------------
# Check 5 — element counts vs expected architecture
# ---------------------------------------------------------------------
def check_5_element_counts(c, expected):
    from collections import Counter
    counts = Counter()

    def walk(comp):
        for inst in comp.insts:
            cell_name = inst.cell.name
            for prefix in expected:
                if cell_name.startswith(prefix):
                    counts[prefix] += 1
            walk(inst.cell)

    walk(c)

    all_pass = True
    for name, n_expected in expected.items():
        n_actual = counts[name]
        status = "OK" if n_actual == n_expected else "MISMATCH"
        if n_actual != n_expected:
            all_pass = False
        print(f"{name:16s} expected={n_expected}  actual={n_actual}  {status}")

    print("Check 5 passed" if all_pass else "Check 5 FAILED")
    return all_pass


# ---------------------------------------------------------------------
# Check 6 — DEFERRED
# ---------------------------------------------------------------------
def check_6_devices_per_net(c):
    """
    DEFERRED — not implemented here.

    An earlier attempt tried inferring device identity by parsing port
    name substrings. This is unreliable (see build log) and the wrong
    tool for the job. The correct check is real netlist extraction,
    covered by Check 10 / Step 8 LVS, which supersedes this check
    entirely once extraction is available.
    """
    raise NotImplementedError("superseded by Step 8 LVS")


# ---------------------------------------------------------------------
# Check 7 — path length via drawn area / known width
# ---------------------------------------------------------------------
def check_7_path_length(comp, width, expected_length, layer=1, tolerance=0.01):
    dbu = comp.kcl.dbu
    polys = [
        gdstk.Polygon([(pt.x*dbu, pt.y*dbu) for pt in p.each_point_hull()])
        for p in comp.get_polygons().get(layer, [])
    ]
    total_area = sum(abs(p.area()) for p in polys)
    implied_length = total_area / width
    match = abs(implied_length - expected_length) < tolerance
    print(f"area={total_area:.3f} um^2   implied length={implied_length:.3f} um  "
          f"(expected {expected_length})")
    print("Check 7 passed" if match else "MISMATCH")
    return match


# ---------------------------------------------------------------------
# Check 8 — mirror XOR symmetry
# ---------------------------------------------------------------------
def check_8_mirror_xor(comp, layer=1):
    dbu = comp.kcl.dbu
    polys = [
        gdstk.Polygon([(pt.x*dbu, pt.y*dbu) for pt in p.each_point_hull()])
        for p in comp.get_polygons().get(layer, [])
    ]
    mirrored = [gdstk.Polygon([(x, -y) for x, y in p.points]) for p in polys]
    xor_result = gdstk.boolean(polys, mirrored, "xor")
    xor_area = sum(abs(r.area()) for r in xor_result)
    print(f"mirror XOR area: {xor_area:.6f} um^2  (0 = perfectly symmetric)")
    print("Check 8 passed" if xor_area < 1e-6 else "Check 8 FAILED")
    return xor_area


# ---------------------------------------------------------------------
# Check 9 — cross-cell parameter consistency
# ---------------------------------------------------------------------
def check_9_electrode_length_consistency(arm_length=2500):
    arm = gf.components.straight_pn(length=arm_length)
    rail_ports = [p for p in arm.ports if p.width > 100]
    rail_length = rail_ports[0].width

    expected_electrode_length = arm_length - 20
    print(f"straight_pn rail length (from port width): {rail_length:.3f} um")
    print(f"expected (arm_length - 20): {expected_electrode_length:.3f} um")

    match = abs(rail_length - expected_electrode_length) < 0.01
    print("Check 9 passed" if match else "MISMATCH")
    return match


# ---------------------------------------------------------------------
# Check 10 — PENDING
# ---------------------------------------------------------------------
def check_10_extracted_net_count(c, expected_nets):
    """
    PENDING — requires a KLayout technology file mapping conductor
    layers and connectivity for the generic PDK. Per the retrograde
    protocol, that file is written during the P5 pass and reused by
    earlier projects. Not yet available for P1; implement once the
    technology file exists.
    """
    raise NotImplementedError("requires KLayout technology file — see Step 8")