"""
P5 - platform characterisation by mode solve.

A solve here stands in for a PDK entry that does not exist. The generic
PDK carries layers and geometry, not material physics, and the CORNERSTONE
rules give thicknesses and minimum features but no modal numbers.

Platform: CORNERSTONE silicon nitride MPW, 300 nm LPCVD Si3N4 core,
3 um thermal SiO2 BOX, 2 um SiO2 top cladding.

This is NOT device simulation and makes no performance claim.
"""

from collections import OrderedDict
from pathlib import Path

import numpy as np

from shapely.geometry import box

from skfem import Basis, ElementDG, ElementTriP0, ElementTriP1
from skfem.io.meshio import from_meshio

from femwell.maxwell.waveguide import compute_modes
from femwell.mesh import mesh_from_OrderedDict
from femwell.fiber import e_field_gaussian, overlap

DOCS_DIR = Path(__file__).resolve().parent.parent/"docs"

#----- Materials -----------------------------------------------
def n_sio2(wavelength_um):
    """Malitson 1965 Sellmeier fit for fused silica. Valid 0.21 to 6.7 um."""
    L2 = wavelength_um**2
    n2 = (1.0
          + 0.6961663 * L2/(L2 - 0.0684043 ** 2)
          + 0.4079426 * L2 / (L2 - 0.1162414 ** 2)
          + 0.8974794 * L2 / (L2 - 9.896161 ** 2)
          )
    return np.sqrt(n2)

def n_si3n4(wavelength_um):
    """Luke et al. 2015 Sellmeier fit for Si3N4. Valid 0.31 to 5.507 um."""
    L2 = wavelength_um ** 2
    n2 = (1.0
          + 3.0249 * L2 / (L2 - 0.1353406 ** 2)
          + 40314.0 * L2 / (L2 - 1239.842 ** 2))
    return np.sqrt(n2)

#----- Cross Sections -----------------------------------------------
CORE_THICKNESS = 0.30  # um, CORNERSTONE 300 nm +/- 15 nm
BOX_THICKNESS  = 3.0   # um, thermal SiO2
CLAD_THICKNESS = 2.0   # um, top SiO2


#----- Mesh Analysis -----------------------------------------------
"""We draw two rectangles in shapely: the nitride core and a big oxide window around it. 
femwell’s mesher turns them into triangles. 
We then check that the triangles really fill the shapes we drew."""
def build_mesh(width,
               pad_x=3.0,
               pad_y_up=2.0,
               pad_y_down=2.0,
               res_core=0.02,
               res_clad=0.25):
    """A core rectangle inside an oxide window. All lengths in um."""
    x_half = width/2.0 + pad_x
    y_top  = +CORE_THICKNESS/2.0 + pad_y_up
    y_bot  = -CORE_THICKNESS/2.0 - pad_y_down

    core = box(-width/2.0, -CORE_THICKNESS/2.0,
               +width/2.0, +CORE_THICKNESS/2.0)
    clad = box(-x_half, y_bot, x_half, y_top)

    # Innermost shape needs to be placed first, outermost last. 
    # If reversed, the mesher fails with an IndexError that does not say what is wrong

    shapes = OrderedDict()
    shapes["core"] = core
    shapes["clad"] = clad

    resolutions = {
        "core": {"resolution": res_core, "distance": 1.0},
        "clad": {"resolution": res_clad, "distance": 1.0},
    }

    meshio_mesh = mesh_from_OrderedDict(shapes, resolutions, default_resolution_max=res_clad)

    return from_meshio(meshio_mesh)

def subdomain_area(mesh, name):
    """Sum of the triangle areas in one named region, in um^2."""
    corners = mesh.p[:, mesh.t[:, mesh.subdomains[name]]]
    x1, x2, x3 = corners[0]
    y1, y2, y3 = corners[1]
    return 0.5 * np.abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)).sum()

def describe_mesh(mesh, width):
    print(f"mesh type : {type(mesh).__name__}")
    print(f"vertices  : {mesh.p.shape[1]}")
    print(f"triangles : {mesh.t.shape[1]}")
    print(f"x range   : {mesh.p[0].min():.3f} to {mesh.p[0].max():.3f} um")
    print(f"y range   : {mesh.p[1].min():.3f} to {mesh.p[1].max():.3f} um")
    print("subdomains:")
    for name, elements in mesh.subdomains.items():
        print(f"   {name:<24} {len(elements):6d} triangles")
    print("boundaries:")
    for name, facets in mesh.boundaries.items():
        print(f"   {name:<24} {len(facets):6d} edges")
    print(f"core area : {subdomain_area(mesh, 'core'):.4f} um^2"
          f"  (expect {width * CORE_THICKNESS:.4f})")
    print(f"clad area : {subdomain_area(mesh, 'clad'):.4f} um^2")

def save_mesh_png(mesh, path, xlim=None, ylim=None):
    ax = mesh.draw()
    if xlim is not None:
        ax.set_xlim(*xlim)
    if ylim is not None:
        ax.set_ylim(*ylim)
    ax.figure.savefig(path, dpi=150)


#----- Permittivity -----------------------------------------------
def build_epsilon(mesh, wavelength_um):
    """Relative permittivity (n squared) on a P0 basis: one value per triangle."""
    n_core = n_si3n4(wavelength_um)
    n_clad = n_sio2(wavelength_um)

    basis0  = Basis(mesh, ElementTriP0())
    epsilon = basis0.zeros(dtype=complex)
    epsilon[basis0.get_dofs(elements="clad")] = n_clad ** 2
    epsilon[basis0.get_dofs(elements="core")] = n_core ** 2

    # A triangle never assigned keeps epsilon = 0. Nothing raises, the solve
    # succeeds, and the indices it returns mean nothing. Stop it here.
    assert not (epsilon == 0).any(), "epsilon has unassigned elements"
    return basis0, epsilon

#----- Solve -----------------------------------------------
def solve(width, wavelength_um, num_modes=6, order=1, **mesh_options):
    mesh = build_mesh(width, **mesh_options)
    basis0, epsilon = build_epsilon(mesh, wavelength_um)
    modes = compute_modes(basis0, epsilon,
                          wavelength=wavelength_um,
                          num_modes=num_modes,
                          order=order)
    return modes.sorted(key=lambda m: -np.real(m.n_eff))


def print_mode_table(modes, n_clad):
    print(f"{'#':>2} {'Re n_eff':>10} {'Im n_eff':>11} {'te_frac':>8}  "
          f"{'bound?':<9} family")
    for i, mode in enumerate(modes):
        n_re = float(np.real(mode.n_eff))
        n_im = float(np.imag(mode.n_eff))
        bound = n_re > n_clad
        family = ("TE" if mode.te_fraction > 0.5 else "TM") if bound else "-"
        print(f"{i:>2} {n_re:10.6f} {n_im:11.2e} {mode.te_fraction:8.3f}  "
              f"{'yes' if bound else 'no':<9} {family}")


def classify(modes, n_clad):
    """Return [(n_eff, 'TE' or 'TM')] for the bound modes, highest n_eff first."""
    guided = []
    for mode in modes:
        n = float(np.real(mode.n_eff))
        if n <= n_clad:
            continue
        family = "TE" if mode.te_fraction > 0.5 else "TM"
        guided.append((n, family))
    return sorted(guided, reverse=True)


def report_single_solve(width=1.0, wavelength=1.55):
    mesh = build_mesh(width)
    basis0, epsilon = build_epsilon(mesh, wavelength)
    n_core, n_clad = n_si3n4(wavelength), n_sio2(wavelength)
    modes = solve(width, wavelength)
    print(f"width {width} um, wavelength {wavelength} um, "
          f"n_core {n_core:.5f}, n_clad {n_clad:.5f}")
    print_mode_table(modes, n_clad)


def pass1_width_sweep(widths, wavelength_um=1.55, num_modes=6):
    n_core = n_si3n4(wavelength_um)
    n_clad = n_sio2(wavelength_um)

    print(f"pass 1 - second TE mode of a {CORE_THICKNESS * 1000:.0f} nm strip")
    print(f"wavelength {wavelength_um * 1000:.0f} nm   "
          f"n(core) = {n_core:.5f}   n(clad) = {n_clad:.5f}")
    print()
    print(f"{'width':>7}  {'bound modes (n_eff, family)':<46} {'TE':>3}  verdict")
    print("-" * 78)

    first_multimode = None
    for width in widths:
        modes = solve(width, wavelength_um, num_modes=num_modes)
        guided = classify(modes, n_clad)
        n_te = sum(1 for _, family in guided if family == "TE")
        shown = "  ".join(f"{n:.4f}{family}" for n, family in guided)
        verdict = "single TE mode" if n_te <= 1 else "TE MULTIMODE"
        print(f"{width:7.2f}  {shown:<46} {n_te:>3}  {verdict}")
        if len(guided) == num_modes:
            print("         WARNING: every returned mode is bound. Raise num_modes.")
        if n_te >= 2 and first_multimode is None:
            first_multimode = width

    print()
    if first_multimode is None:
        print("No second TE mode found in this range.")
    else:
        print(f"A second TE mode is first bound at width {first_multimode:.2f} um.")
    print("This cutoff is provisional: it depends on the window size (next chunk).")



# ---------------------------------------------------------------- C6
def te_tm_neffs(width, wavelength_um=1.55, order=1, **mesh_options):
    """Return (te_list, tm_list): bound n_eff values of each family, highest first."""
    n_clad = n_sio2(wavelength_um)
    modes = solve(width, wavelength_um, num_modes=6, order=order, **mesh_options)
    guided = classify(modes, n_clad)
    te = [n for n, family in guided if family == "TE"]
    tm = [n for n, family in guided if family == "TM"]
    return te, tm


def window_convergence(width=1.0, wavelength_um=1.55):
    windows = [(1, 1, 1), (2, 2, 2), (3, 2, 2), (3, 2, 3),
               (4, 3, 3), (5, 4, 4), (6, 5, 5), (3, 2, 6)]
    print(f"window convergence, width {width} um")
    print(f"{'pads (x, up, down)':<20} {'TE0':>10} {'TM0':>10}")
    for pads in windows:
        te, tm = te_tm_neffs(width, wavelength_um,
                             pad_x=pads[0], pad_y_up=pads[1], pad_y_down=pads[2])
        print(f"{str(pads):<20} {te[0]:10.6f} {tm[0]:10.6f}")


def mesh_convergence(width=1.0, wavelength_um=1.55):
    meshes = [(0.04, 0.50), (0.03, 0.35), (0.02, 0.25), (0.015, 0.20), (0.01, 0.15)]
    print(f"mesh convergence, width {width} um")
    print(f"{'res_core':>8} {'res_clad':>8} {'vertices':>9} {'TE0':>10} {'TM0':>10}")
    for rc, rcl in meshes:
        mesh = build_mesh(width, res_core=rc, res_clad=rcl)
        te, tm = te_tm_neffs(width, wavelength_um, res_core=rc, res_clad=rcl)
        print(f"{rc:8.3f} {rcl:8.2f} {mesh.p.shape[1]:9d} {te[0]:10.6f} {tm[0]:10.6f}")


def order_convergence(width=1.0, wavelength_um=1.55):
    print(f"element order, width {width} um")
    print(f"{'order':>5} {'TE0':>10} {'TM0':>10}")
    for order in (1, 2):
        te, tm = te_tm_neffs(width, wavelength_um, order=order)
        print(f"{order:5d} {te[0]:10.6f} {tm[0]:10.6f}")


def cutoff_stability(widths=(1.20, 1.25, 1.30, 1.35), wavelength_um=1.55):
    n_clad = n_sio2(wavelength_um)
    cases = [("default window, order 1", dict()),
             ("window (5, 4, 4), order 1", dict(pad_x=5, pad_y_up=4, pad_y_down=4)),
             ("default window, order 2", dict(order=2))]
    print(f"cutoff stability, n_clad = {n_clad:.5f}")
    print(f"{'width':>6}  " + "  ".join(f"{name:<34}" for name, _ in cases))
    for width in widths:
        cells = []
        for name, options in cases:
            te, tm = te_tm_neffs(width, wavelength_um, **options)
            if len(te) < 2:
                cells.append("1 TE mode")
            else:
                cells.append(f"2 TE, TE1 margin {te[1] - n_clad:+.5f}")
        print(f"{width:6.2f}  " + "  ".join(f"{c:<34}" for c in cells))


# ---------------------------------------------------------------- C7
C_LIGHT = 299792458.0  # m/s


def te0_neff(width, wavelength_um, order=1, **mesh_options):
    te, tm = te_tm_neffs(width, wavelength_um, order=order, **mesh_options)
    return te[0]


def group_index(width, wavelength_um=1.55, step_um=0.01, order=1, **mesh_options):
    """Return (n_eff, slope in 1/um, n_g) for TE0 at wavelength_um."""
    n_minus = te0_neff(width, wavelength_um - step_um, order, **mesh_options)
    n_mid = te0_neff(width, wavelength_um, order, **mesh_options)
    n_plus = te0_neff(width, wavelength_um + step_um, order, **mesh_options)
    slope = (n_plus - n_minus) / (2.0 * step_um)
    n_g = n_mid - wavelength_um * slope
    return n_mid, slope, n_g


def ring_radius_um(n_g, fsr_hz=200e9):
    """FSR = c / (n_g * 2 pi R)  ->  R = c / (2 pi n_g FSR). Returned in um."""
    return C_LIGHT / (2.0 * np.pi * n_g * fsr_hz) * 1e6


def pass2_dispersion(widths=(0.70, 0.80, 0.90, 1.00, 1.10, 1.20), wavelength_um=1.55):
    print(f"pass 2 - TE0 of a {CORE_THICKNESS * 1000:.0f} nm strip at {wavelength_um * 1000:.0f} nm")
    print(f"{'width':>6} {'n_eff':>9} {'slope (1/um)':>13} {'n_g':>8} {'R for 200 GHz (um)':>19}")
    for width in widths:
        n_eff, slope, n_g = group_index(width, wavelength_um)
        print(f"{width:6.2f} {n_eff:9.5f} {slope:13.4f} {n_g:8.4f} {ring_radius_um(n_g):19.2f}")


def group_index_robustness(width=1.0, wavelength_um=1.55):
    cases = [("baseline", dict()),
             ("step 0.005 um", dict(step_um=0.005)),
             ("step 0.02 um", dict(step_um=0.02)),
             ("window (5, 4, 4)", dict(pad_x=5, pad_y_up=4, pad_y_down=4)),
             ("mesh 0.015 / 0.20", dict(res_core=0.015, res_clad=0.20)),
             ("order 2", dict(order=2))]
    print(f"group index robustness, width {width} um")
    print(f"{'case':<20} {'n_eff':>9} {'n_g':>8} {'R (um)':>8}")
    for name, options in cases:
        n_eff, slope, n_g = group_index(width, wavelength_um, **options)
        print(f"{name:<20} {n_eff:9.5f} {n_g:8.4f} {ring_radius_um(n_g):8.2f}")


# ---------------------------------------------------------------- C8
def build_epsilon_pml(mesh, wavelength_um, x_start, strength):
    n_core = n_si3n4(wavelength_um)
    n_clad = n_sio2(wavelength_um)

    basis = Basis(mesh, ElementDG(ElementTriP1()))
    epsilon = basis.zeros(dtype=complex)
    epsilon[basis.get_dofs(elements="clad")] = n_clad ** 2
    epsilon[basis.get_dofs(elements="core")] = n_core ** 2
    assert not (epsilon == 0).any(), "epsilon has unassigned elements"

    epsilon += basis.project(
        lambda x: -1j * strength * np.maximum(0.0, x[0] - x_start) ** 2,
        dtype=complex,
    )
    return basis, epsilon


def bend_mode(width, radius, wavelength_um=1.55, pml_distance=6.0, pml_thickness=4.0,
              pml_strength=30.0, n_guess=None, order=1, **mesh_options):
    """TE0-like mode of a bend. radius = np.inf gives the straight guide."""
    mesh = build_mesh(width, pad_x=pml_distance + pml_thickness, **mesh_options)
    x_start = width / 2.0 + pml_distance
    basis, epsilon = build_epsilon_pml(mesh, wavelength_um, x_start, pml_strength)
    modes = compute_modes(basis, epsilon,
                          wavelength=wavelength_um,
                          num_modes=1,
                          order=order,
                          radius=radius,
                          n_guess=n_guess)
    mode = modes[0]
    assert mode.te_fraction > 0.5, "solver returned a mode that is not TE-like"
    return mode


def loss_db_per_90(mode, radius, wavelength_um=1.55):
    """Power loss over a quarter circle, in dB. Power decays with 2 k0 |Im n_eff|."""
    k0 = 2.0 * np.pi / wavelength_um  # 1/um
    return 20.0 / np.log(10.0) * k0 * abs(np.imag(mode.n_eff)) * radius * np.pi / 2.0


def pass3_bend_sweep(width=0.90, radii=(122, 100, 80, 60, 50, 40, 35, 30, 25, 20),
                     wavelength_um=1.55, pml_distance=6.0, pml_thickness=4.0,
                     pml_strength=30.0):
    n_clad = n_sio2(wavelength_um)
    straight = bend_mode(width, np.inf, wavelength_um, pml_distance, pml_thickness, pml_strength)
    k0 = 2.0 * np.pi / wavelength_um
    floor_db_cm = 20.0 / np.log(10.0) * k0 * abs(np.imag(straight.n_eff)) * 1e4
    x_start = width / 2.0 + pml_distance

    print(f"pass 3 - bend loss, width {width} um, PML from x = {x_start:.2f} um, "
          f"thickness {pml_thickness} um, strength {pml_strength}")
    print(f"straight guide: n_eff = {np.real(straight.n_eff):.6f}, "
          f"Im = {np.imag(straight.n_eff):.1e}, PML floor = {floor_db_cm:.1e} dB/cm")
    print(f"{'R (um)':>7} {'Re n_eff':>9} {'Im n_eff':>10} {'dB/90deg':>10} "
          f"{'dB/turn':>9} {'x_caustic':>10}  note")

    n_guess = straight.n_eff
    for radius in radii:
        mode = bend_mode(width, radius, wavelength_um, pml_distance, pml_thickness,
                         pml_strength, n_guess=n_guess)
        n_guess = mode.n_eff
        loss90 = loss_db_per_90(mode, radius, wavelength_um)
        # radiation starts where n_clad * (1 + x/R) reaches n_eff
        x_caustic = radius * (np.real(mode.n_eff) / n_clad - 1.0)
        note = ("upper bound (PML inside the evanescent zone)" if x_caustic > x_start
                else "radiation loss")
        print(f"{radius:7.0f} {np.real(mode.n_eff):9.6f} {np.imag(mode.n_eff):10.2e} "
              f"{loss90:10.2e} {4 * loss90:9.2e} {x_caustic:10.2f}  {note}")


def pml_independence(width=0.90, radii=(122, 60, 35), wavelength_um=1.55):
    # (distance from the core edge to where the ramp starts, thickness, strength)
    settings = [(4, 3, 10), (4, 3, 30), (5, 4, 10), (5, 4, 30), (6, 4, 30), (8, 4, 30)]
    print(f"PML independence, width {width} um, dB per 90 degrees")
    print(f"{'(dist, thick, strength)':<24}" + "".join(f"{'R=' + str(r):>12}" for r in radii))
    for dist, thick, strength in settings:
        straight = bend_mode(width, np.inf, wavelength_um, dist, thick, strength)
        n_guess = straight.n_eff
        cells = []
        for radius in radii:
            mode = bend_mode(width, radius, wavelength_um, dist, thick, strength,
                             n_guess=n_guess)
            cells.append(f"{loss_db_per_90(mode, radius, wavelength_um):12.2e}")
        print(f"{str((dist, thick, strength)):<24}" + "".join(cells))



# ---------------------------------------------------------------- C9
def build_coupler_mesh(width, gap, pad_x=3.0, pad_y_up=2.0, pad_y_down=2.0,
                       res_core=0.02, res_clad=0.25):
    offset = (width + gap) / 2.0          # centre of each guide from x = 0
    x_half = offset + width / 2.0 + pad_x
    y_top = CORE_THICKNESS / 2.0 + pad_y_up
    y_bot = -CORE_THICKNESS / 2.0 - pad_y_down
    half_t = CORE_THICKNESS / 2.0
    core_a = box(-offset - width / 2.0, -half_t, -offset + width / 2.0, half_t)
    core_b = box(offset - width / 2.0, -half_t, offset + width / 2.0, half_t)
    clad = box(-x_half, y_bot, x_half, y_top)
    shapes = OrderedDict()
    shapes["core_a"] = core_a
    shapes["core_b"] = core_b
    shapes["clad"] = clad
    resolutions = {
        "core_a": {"resolution": res_core, "distance": 1.0},
        "core_b": {"resolution": res_core, "distance": 1.0},
        "clad": {"resolution": res_clad, "distance": 1.0},
    }
    meshio_mesh = mesh_from_OrderedDict(shapes, resolutions, default_resolution_max=res_clad)
    return from_meshio(meshio_mesh)


def coupler_epsilon(mesh, wavelength_um):
    n_core = n_si3n4(wavelength_um)
    n_clad = n_sio2(wavelength_um)
    basis0 = Basis(mesh, ElementTriP0())
    epsilon = basis0.zeros(dtype=complex)
    epsilon[basis0.get_dofs(elements="clad")] = n_clad ** 2
    epsilon[basis0.get_dofs(elements="core_a")] = n_core ** 2
    epsilon[basis0.get_dofs(elements="core_b")] = n_core ** 2
    assert not (epsilon == 0).any(), "epsilon has unassigned elements"
    return basis0, epsilon


def core_ex_integral(mode, mesh, name):
    """Integral of Ex over the triangles of one core (complex number)."""
    (Ex, Ey), Ez = mode.basis.interpolate(mode.E)
    triangles = mesh.subdomains[name]
    return np.sum(Ex[triangles] * mode.basis.dx[triangles])


def supermodes(width, gap, wavelength_um=1.55, order=1, **mesh_options):
    """Return (n_even, n_odd) of the two highest TE modes of a parallel pair."""
    n_clad = n_sio2(wavelength_um)
    mesh = build_coupler_mesh(width, gap, **mesh_options)
    basis0, epsilon = coupler_epsilon(mesh, wavelength_um)
    modes = compute_modes(basis0, epsilon, wavelength=wavelength_um,
                          num_modes=6, order=order)
    modes = modes.sorted(key=lambda m: -np.real(m.n_eff))
    te = [m for m in modes if np.real(m.n_eff) > n_clad and m.te_fraction > 0.5]
    assert len(te) >= 2, "fewer than two bound TE modes"
    first, second = te[0], te[1]

    # symmetry check: even supermode has Ex of the same sign in both guides
    s1 = np.real(core_ex_integral(first, mesh, "core_a") *
                 np.conj(core_ex_integral(first, mesh, "core_b")))
    s2 = np.real(core_ex_integral(second, mesh, "core_a") *
                 np.conj(core_ex_integral(second, mesh, "core_b")))
    assert s1 > 0 and s2 < 0, "highest mode is not even or second is not odd"
    return float(np.real(first.n_eff)), float(np.real(second.n_eff))


def transfer_length_um(delta_n, wavelength_um=1.55):
    return wavelength_um / (2.0 * delta_n)


def kappa_squared(delta_n, coupling_length_um, wavelength_um=1.55):
    l_x = transfer_length_um(delta_n, wavelength_um)
    return np.sin(np.pi * coupling_length_um / (2.0 * l_x)) ** 2


def required_kappa_squared(radius_um, eta=0.75, loss_db_per_cm=0.6):
    """kappa^2 = eta / (1 - eta) * (round-trip power loss fraction)."""
    perimeter_cm = 2.0 * np.pi * radius_um * 1e-4
    round_trip_loss = 1.0 - 10.0 ** (-loss_db_per_cm * perimeter_cm / 10.0)
    return eta / (1.0 - eta) * round_trip_loss


def coupling_length_needed_um(delta_n, kappa2, wavelength_um=1.55):
    """Straight-pair length that gives power coupling kappa2: kappa2 = sin^2(pi L / 2 L_x)."""
    l_x = transfer_length_um(delta_n, wavelength_um)
    return 2.0 * l_x / np.pi * np.arcsin(np.sqrt(kappa2))


def pass4_gap_sweep(width=0.90, radius_um=123.4,
                    gaps=(0.25, 0.30, 0.40, 0.50, 0.60, 0.80, 1.00, 1.20),
                    wavelength_um=1.55):
    target = required_kappa_squared(radius_um)
    print(f"pass 4 - supermodes of a pair, width {width} um, {wavelength_um * 1000:.0f} nm")
    print(f"ring radius {radius_um} um, eta 0.75, 0.6 dB/cm -> required kappa^2 = {target:.4f}")
    print(f"{'gap':>5} {'n_even':>9} {'n_odd':>9} {'dn':>10} {'L_x (um)':>9} {'L_c needed (um)':>16}")
    for gap in gaps:
        n_even, n_odd = supermodes(width, gap, wavelength_um)
        dn = n_even - n_odd
        print(f"{gap:5.2f} {n_even:9.6f} {n_odd:9.6f} {dn:10.3e} "
              f"{transfer_length_um(dn, wavelength_um):9.1f} "
              f"{coupling_length_needed_um(dn, target, wavelength_um):16.2f}")


def pass4_robustness(width=0.90, gap=0.50, wavelength_um=1.55):
    cases = [("baseline", dict()),
             ("window (5, 4, 4)", dict(pad_x=5, pad_y_up=4, pad_y_down=4)),
             ("mesh 0.015 / 0.20", dict(res_core=0.015, res_clad=0.20)),
             ("order 2", dict(order=2)),
             ("gap - 10 nm", dict(gap_shift=-0.01)),
             ("gap + 10 nm", dict(gap_shift=+0.01))]
    print(f"pass 4 robustness, width {width} um, gap {gap} um")
    print(f"{'case':<20} {'dn':>10} {'L_x (um)':>9}")
    for name, options in cases:
        shift = options.pop("gap_shift", 0.0)
        n_even, n_odd = supermodes(width, gap + shift, wavelength_um, **options)
        dn = n_even - n_odd
        print(f"{name:<20} {dn:10.4e} {transfer_length_um(dn, wavelength_um):9.2f}")


# ---------------------------------------------------------------- C10
def tip_te_mode(width, wavelength_um=1.55, pad=8.0, res_clad=0.4, order=1):
    """Return (mode, basis0, degenerate).

    mode is the highest bound TE-like mode of a tip cross-section, or None.
    degenerate is True when the two highest bound modes differ in n_eff by less
    than 1e-4: the solver then returns an arbitrary mixture of them, and
    te_fraction means nothing.
    """
    n_clad = n_sio2(wavelength_um)
    mesh = build_mesh(width, pad_x=pad, pad_y_up=pad, pad_y_down=pad, res_clad=res_clad)
    basis0, epsilon = build_epsilon(mesh, wavelength_um)
    modes = compute_modes(basis0, epsilon, wavelength=wavelength_um,
                          num_modes=6, order=order)
    modes = modes.sorted(key=lambda m: -np.real(m.n_eff))
    bound = [m for m in modes if np.real(m.n_eff) > n_clad]
    degenerate = (len(bound) >= 2 and
                  np.real(bound[0].n_eff) - np.real(bound[1].n_eff) < 1e-4)
    te = [m for m in bound if m.te_fraction > 0.5]
    if not te:
        return None, basis0, degenerate
    return te[0], basis0, degenerate


def fibre_overlap_amplitude(mode, basis0, mfd_um, wavelength_um=1.55):
    """Normalised overlap AMPLITUDE c (0..1) of the tip Ex with a Gaussian of this MFD."""
    basis_fibre = basis0.with_element(ElementTriP1())
    gaussian = basis_fibre.project(
        lambda x: e_field_gaussian(np.sqrt(x[0] ** 2 + x[1] ** 2), 0, mfd_um / 2.0,
                                   1.0, wavelength_um),
        dtype=complex,
    )
    ex = mode.basis.interpolate(mode.E)[0][0]
    return float(overlap(basis_fibre, ex, basis_fibre.interpolate(gaussian)))


def facet_loss_db(amplitude, te_fraction):
    """Power coupled = c^2 * te_fraction (c sees only the Ex component)."""
    return -10.0 * np.log10(amplitude ** 2 * te_fraction)


def pass5_facet(widths=(0.25, 0.30, 0.35, 0.40, 0.50, 0.70, 1.00),
                mfds=(2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.4), wavelength_um=1.55):
    n_clad = n_sio2(wavelength_um)
    print(f"pass 5 - tip against a Gaussian fibre mode, {wavelength_um * 1000:.0f} nm, "
          f"film {CORE_THICKNESS * 1000:.0f} nm")
    print("facet loss in dB = -10 log10(c^2 * te_fraction); one column per MFD (um)")
    print(f"{'tip w':>6} {'margin':>8} {'te_frac':>8}  " +
          "".join(f"{m:>7}" for m in mfds))
    for width in widths:
        mode, basis0, degenerate = tip_te_mode(width, wavelength_um)
        if mode is None:
            print(f"{width:6.2f}  no bound TE-like mode")
            continue
        if degenerate:
            print(f"{width:6.2f}  two modes within 1e-4 in n_eff: TE and TM are mixed, "
                  f"te_fraction = {mode.te_fraction:.2f} is arbitrary, row skipped")
            continue
        margin = np.real(mode.n_eff) - n_clad
        cells = ""
        for mfd in mfds:
            c = fibre_overlap_amplitude(mode, basis0, mfd, wavelength_um)
            cells += f"{facet_loss_db(c, mode.te_fraction):7.2f}"
        print(f"{width:6.2f} {margin:8.4f} {mode.te_fraction:8.3f}  {cells}")


FULL_CASES = [("baseline pad 8, 0.40", dict()),
              ("pad 12", dict(pad=12.0)),
              ("pad 16", dict(pad=16.0)),
              ("res_clad 0.25", dict(res_clad=0.25)),
              ("order 2", dict(order=2))]
WINDOW_CASES = [("baseline pad 8, 0.40", dict()),
                ("pad 12, res 0.50", dict(pad=12.0, res_clad=0.5)),
                ("pad 16, res 0.60", dict(pad=16.0, res_clad=0.6))]


def pass5_robustness(width=0.50, mfd=4.0, cases=FULL_CASES, wavelength_um=1.55):
    print(f"facet robustness, tip {width} um, MFD {mfd} um")
    print(f"{'case':<22} {'n_eff':>9} {'te_frac':>8} {'c':>7} {'loss dB':>8}")
    for name, options in cases:
        mode, basis0, degenerate = tip_te_mode(width, wavelength_um, **options)
        c = fibre_overlap_amplitude(mode, basis0, mfd, wavelength_um)
        print(f"{name:<22} {np.real(mode.n_eff):9.5f} {mode.te_fraction:8.3f} "
              f"{c:7.4f} {facet_loss_db(c, mode.te_fraction):8.2f}")


if __name__ == "__main__":
    pass5_facet()
    print()
    pass5_robustness()
    print()
    pass5_robustness(width=0.25, mfd=6.0, cases=WINDOW_CASES)