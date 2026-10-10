# Setup and imports
import gdsfactory as gf
gf.gpdk.PDK.activate()

# Cell 1 Design Constants
WL_CENTER     = 1.301                        # um
CHANNELS      = (1.271, 1.291, 1.311, 1.331) # um
CH_SPACING    = 0.020                        # um
CORE_WIDTH    = 0.400                        # um
BEND_RADIUS   = 10.0                         # um
RADIUS_MIN    = 5.0                          # um
FIBER_PITCH   = 127.0                        # um
PROBE_PITCH   = 100.0                        # um
DC_PITCH      = 100.0                        # um
R_SHEET       = 2.0                          # ohms/sq           # Assumed and unverified
N_G           = 4.3276                       # FEM mode solve, 400x220 nm strip at 1301 nm; check: 500 nm at 1550 nm gives 4.181
N_EFF         = 2.5692                       # FEM mode solve, 400x220 nm strip at 1301 nm
DELTA_SHIFT   = {"il": -0.035, "s1": -0.017, "s2": +0.111}   # um 
DIE_W         = 4280                         # um 

# The path length mismatch between the MZI arms has direct contingency on the FSR

def delta_l(fsr, wl = WL_CENTER, n_g=N_G):
    """Path imbalance for a target FSR. All lengths in micrometers"""
    return wl**2/(n_g*fsr)

# Cell 2 Mode Solve with Femwell
import numpy as np

def n_si(lam):
    """ Refractive index of crystalline silicon Salzberg-Villa Sellmeier. lam in um."""
    l2 = lam**2
    return np.sqrt(11.6858 + 0.939816 / l2 + 0.00810461 * l2 / (l2 - 1.1071))

def n_sio2(lam):
    """Refractive index of fused silica, Malitson 1965 Sellmeier. lam in um."""
    l2 = lam**2
    n2 = (1
          + 0.6961663 * l2 / (l2 - 0.0684043**2)
          + 0.4079426 * l2 / (l2 - 0.1162414**2)
          + 0.8974794 * l2 / (l2 - 9.896161**2))
    return np.sqrt(n2)

import skfem

def graded(a, b, n, dense_at):
    """n points from a to b, clustered toward one end ('start' or 'end')."""
    t = np.linspace(0, 1, n)
    # raising t to a power > 1 squashes points toward 0.
    # to get the mirror image, apply the same squash to 1-t, then flip back.
    t = t**1.6 if dense_at == "start" else 1 - (1 - t)**1.6
    return a + (b - a) * t


def build_mesh(w, h=0.22, pad_x=1.6, pad_y=1.4):
    xc = np.concatenate([
        graded(-pad_x - w/2, -w/2, 26, "end")[:-1],  # drop its last point (-w/2)
        np.linspace(-w/2, w/2, 61),                 # keeps both its own endpoints
        graded(w/2, pad_x + w/2, 26, "start")[1:],  # drop its first point (w/2)

    ])
    yc = np.concatenate([
        graded(-pad_y, 0, 26, "end")[:-1],
        np.linspace(0, h, 25),
        graded(h, h+pad_y, 26, "start")[1:],

    ])
    return skfem.MeshTri.init_tensor(xc, yc)

# mesh = build_mesh(0.400, 0.220)
# print(mesh.p.shape)
# print(mesh.t.shape)

from skfem import Basis, ElementTriP0

from skfem import ElementTriP1
from femwell.maxwell.waveguide import compute_modes

def solve(w, h, lam, num_modes=2):
    mesh = build_mesh(w, h)

    triangle_corner_indices = mesh.t
    triangle_corner_coords = mesh.p[:, triangle_corner_indices]
    centroids = triangle_corner_coords.mean(axis=1)
    cx, cy = centroids[0], centroids[1]

    be = Basis(mesh, ElementTriP0())
    eps = be.zeros(dtype=complex)
    core = (np.abs(cx) <= w/2) & (cy >= 0.0) & (cy <= h)
    eps[:] = n_sio2(lam)**2
    eps[core] = n_si(lam)**2

    modes = compute_modes(be, eps, wavelength=lam, num_modes=num_modes,
                          order=1, n_guess=n_si(lam))
    return sorted([float(np.real(m.n_eff)) for m in modes], reverse=True)


# print(solve(0.500, 0.220, 1.55))   # expect ~2.4452, validation case
# print(solve(0.400, 0.220, 1.301))  # expect ~2.5692, our O-band target

def group_index(w, h, lam0, dl=0.010):
    ne_minus = solve(w, h, lam0 - dl, num_modes=1)[0]
    ne_0     = solve(w, h, lam0,      num_modes=1)[0]
    ne_plus  = solve(w, h, lam0 + dl, num_modes=1)[0]

    dn_dlam = (ne_plus - ne_minus) / (2 * dl)
    ng = ne_0 - lam0 * dn_dlam
    return ne_0, ng

def check_mode_solve():
    """Run on demand: confirms N_G / N_EFF match the FEM mode solve."""
    ne, ng = group_index(0.400, 0.220, 1.301)
    assert abs(ng - N_G) < 1e-3, f"N_G disagrees with the mode solve: {ng}"
    assert abs(ne - N_EFF) < 1e-3, f"N_EFF disagrees with the mode solve: {ne}"
    return ne, ng

# Cell 3 Cross Sections
from functools import partial
from gdsfactory.cross_section import xsection

pdk = gf.get_active_pdk()

@xsection
def strip_ob(width: float = CORE_WIDTH,
             radius: float = BEND_RADIUS,
             radius_min: float = RADIUS_MIN) -> gf.CrossSection:
    """O-band strip: 400 x 220 nm, oxide clad, TE0. Same width, radius and radius_min as cspdk si220 oband."""
    return gf.cross_section.strip(width=width, radius=radius, radius_min=radius_min)

@xsection
def strip_heater_ob(width: float = CORE_WIDTH,
                    radius: float = BEND_RADIUS,
                    radius_min: float = RADIUS_MIN) -> gf.CrossSection:
    """strip_ob with heater metal on top."""
    return gf.cross_section.strip_heater_metal(width=width, radius=radius, radius_min=radius_min)

pdk.cross_sections["strip_ob"] = strip_ob                    # name -> factory
pdk.cross_sections["strip_heater_ob"] = strip_heater_ob

# heater_ob = partial(gf.components.straight_heater_metal,
                    # cross_section="strip_ob",
                    # cross_section_waveguide_heater="strip_heater_ob")


# Cell 4 Single stage (AMZI)
@gf.cell
def single_stage(fsr: float = 2*CH_SPACING,
                 gap: float = 0.2,
                 coupler_length: float = 20,
                 radius: float = BEND_RADIUS,
                 strt_length: float = 10,
                 delta_shift: float = 0.0,
                 ) -> gf.Component:
    """Unbalanced MZI, heater on the long arm.
    delta_shift: um added to the arm-length difference to put the comb on the channel grid.
    """
    c = gf.Component()

    Delta_L = delta_l(fsr) + delta_shift      # um, final arm-length difference
    assert Delta_L > 0, f"arm difference {Delta_L:.4f} um is not positive"
    leg = Delta_L / 2

    # The two arms of the AMZI
    P1 = gf.Path()
    P1 += gf.path.straight(length=strt_length)
    P1 += gf.path.euler(radius=radius, angle=90)
    P1 += gf.path.straight(length=leg)
    P1 += gf.path.euler(radius=radius, angle=-90)
    P1 += gf.path.straight(length=2*strt_length)
    P1 += gf.path.euler(radius=radius, angle=-90)
    P1 += gf.path.straight(length=leg)
    P1 += gf.path.euler(radius=radius, angle=90)
    P1 += gf.path.straight(length=strt_length)

    P2 = gf.Path()
    P2 += gf.path.straight(length=strt_length)
    P2 += gf.path.euler(radius=radius, angle=-90)
    P2 += gf.path.straight(length=0)
    P2 += gf.path.euler(radius=radius, angle=+90)
    P2 += gf.path.straight(length=2*strt_length)
    P2 += gf.path.euler(radius=radius, angle=+90)
    P2 += gf.path.straight(length=0)
    P2 += gf.path.euler(radius=radius, angle=-90)
    P2 += gf.path.straight(length=strt_length)

    imbalance = P1.length() - P2.length()
    assert abs(imbalance - Delta_L) < 1e-3, f"imbalance {imbalance:.4f} != target {Delta_L:.4f}"

    long_arm  = gf.path.extrude(P1, cross_section="strip_heater_ob")
    short_arm = gf.path.extrude(P2, cross_section="strip_ob")

    # The input and the output couplers of the AMZI
    in_coupler  = c << gf.components.coupler(gap=gap, length=coupler_length, cross_section="strip_ob")
    out_coupler = c << gf.components.coupler(gap=gap, length=coupler_length, cross_section="strip_ob")

    la = c << long_arm
    sa = c << short_arm

    la.connect("o1", in_coupler.ports["o3"])
    sa.connect("o1", in_coupler.ports["o4"])
    out_coupler.connect("o2", la.ports["o2"])

    via = gf.components.via_stack_heater_m3()
    v1 = c << via  
    v2 = c << via  
    DX, DY = 5.5, 3.5
    v1.center = (la.ports["e1"].center[0] + DX, la.ports["e1"].center[1] + DY)
    v2.center = (la.ports["e2"].center[0] - DX, la.ports["e2"].center[1] + DY)

    c.add_port("o1", port=in_coupler.ports["o1"])
    c.add_port("o2", port=in_coupler.ports["o2"])
    c.add_port("o3", port=out_coupler.ports["o3"])
    c.add_port("o4", port=out_coupler.ports["o4"])
    c.add_ports(v1.ports, prefix="h1_")
    c.add_ports(v2.ports, prefix="h2_")

    c.info["delta_l_um"] = Delta_L
    c.info["shift_um"]   = delta_shift
    c.info["fsr_nm"]     = WL_CENTER**2 / (N_G * Delta_L) * 1e3

    return c

# Cell 5 MUX tree
@gf.cell
def mux_tree(x_spacing: float = 100, y_spacing: float = 100) -> gf.Component:
    c = gf.Component()

    # Instantiating. Input on o1: a whole wave of arm difference leaves o3, a half wave leaves o4.
    interleaver = c << single_stage(fsr=2*CH_SPACING, delta_shift=DELTA_SHIFT["il"])
    splitter1   = c << single_stage(fsr=4*CH_SPACING, delta_shift=DELTA_SHIFT["s1"])
    splitter2   = c << single_stage(fsr=4*CH_SPACING, delta_shift=DELTA_SHIFT["s2"])

    # Placement
    splitter1.ymin   = splitter2.ymax + y_spacing
    splitter1.x      = splitter2.x
    interleaver.xmax = splitter1.xmin - x_spacing
    interleaver.y    = (splitter1.y + splitter2.y) / 2

    # Connection: interleaver o3 (odd channels) -> splitter 1, o4 (even channels) -> splitter 2
    gf.routing.route_bundle(
        component=c,
        ports1=[interleaver.ports["o3"], interleaver.ports["o4"]],
        ports2=[splitter1.ports["o1"], splitter2.ports["o1"]],
        cross_section="strip_ob",
        separation=10.0,
        sort_ports=False,
    )

    # Terminate the unconnected ports
    terminator = gf.components.terminator(cross_section_input="strip_ob")
    t1 = c << terminator
    t1.connect("o1", splitter1.ports["o2"])

    t2 = c << terminator
    t2.connect("o1", splitter2.ports["o2"])

    t3 = c << terminator
    t3.connect("o1", interleaver.ports["o2"])

    # Exposing the ports: splitter 1 carries the odd channels, splitter 2 the even ones
    c.add_port(name="in",  port=interleaver.ports["o1"])
    c.add_port(name="ch1", port=splitter1.ports["o3"])
    c.add_port(name="ch3", port=splitter1.ports["o4"])
    c.add_port(name="ch2", port=splitter2.ports["o3"])
    c.add_port(name="ch4", port=splitter2.ports["o4"])

    c.add_ports([p for p in interleaver.ports if p.port_type == "electrical"], prefix="il_")
    c.add_ports([p for p in splitter1.ports   if p.port_type == "electrical"], prefix="s1_")
    c.add_ports([p for p in splitter2.ports   if p.port_type == "electrical"], prefix="s2_")

    return c

# Cell 6 Travelling Wave Electrode
@gf.cell
def twe(length:float        =1980,
        signal_width:float  =43.25,
        gap:float           =2,
        ground_width:float  =10) -> gf.Component:
    """Three M3 strips: a signal strip between two grounds, with named ports at both ends.
    In this PDK a section with a negative offset lands on the +y side, so g_t uses -ground_offset."""
    c = gf.Component()
    ground_offset = signal_width/2 + gap + ground_width/2 
    s0 = gf.Section(width=signal_width, offset=0,              layer="M3", port_names = ("s_l", "s_r"),     port_types=("electrical", "electrical"))
    s1 = gf.Section(width=ground_width, offset=-ground_offset, layer="M3", port_names = ("g_t_l", "g_t_r"), port_types=("electrical", "electrical"))
    s2 = gf.Section(width=ground_width, offset=+ground_offset, layer="M3", port_names = ("g_b_l", "g_b_r"), port_types=("electrical", "electrical"))
    x = gf.CrossSection(sections=(s0, s1, s2))
    gsg = c << gf.components.straight(length=length, cross_section=x)
    c.add_ports(gsg.ports)
    return c

# Cell 7a Termination Resistance
@gf.cell
def term_resistor(width:float = 2, 
                pad_size:tuple = (11,11), 
                resistance:float = 100,
                ohms_per_square:float = R_SHEET,
                ) -> gf.Component:
    c = gf.Component()

    squares = resistance / ohms_per_square
    length = squares * width
    r = c << gf.components.resistance_sheet(width= width, 
                                               pad_size=pad_size, 
                                               pad_pitch=length + pad_size[0])
    
    c.add_port(name="pad1", port=r.ports["pad1"])
    c.add_port(name="pad2", port=r.ports["pad2"])
    c.info["squares"] = squares
    c.info["resistance"] = ohms_per_square * length / width
    return c


# Cell 7b Termination
@gf.cell
def termination(yspacing:float = 180) -> gf.Component:
    "Two resistors; the east pads are tied together, the west pads are left free for the ground wires."
    c = gf.Component()
    r_top = c << term_resistor()
    r_bot = c << term_resistor()
    r_bot.rotate(180)
    r_bot.x = r_top.x
    
    r_top.y = +yspacing/2
    r_bot.y = -yspacing/2

    c.add_port(name="top_w", port=r_top.ports["pad1"])
    c.add_port(name="top_e", port=r_top.ports["pad2"])
    c.add_port(name="bot_w", port=r_bot.ports["pad2"])
    c.add_port(name="bot_e", port=r_bot.ports["pad1"])


    gf.routing.route_bundle_electrical(component=c,
                                       ports1=[c.ports["top_e"]],
                                       ports2=[c.ports["bot_e"]],
                                       cross_section="metal_routing",
                                       bend="wire_corner",
                                       sort_ports=False)

    return c

# Cell 8 RF GSG Pads
@gf.cell
def rf_pad_triplet(side:str = "vertical",
                   pitch:float=PROBE_PITCH,
                   names:tuple=("G1", "S", "G2")) -> gf.Component:
    assert side in ("horizontal", "vertical")
    c = gf.Component()
    for i, name in enumerate(names):
        pad = c << gf.components.pad_small()
        offset = (i-1) * pitch
        if side == "horizontal":
            pad.x, pad.y = offset, 0
        else:
            pad.x, pad.y = 0, -offset
        # electrical ports only, named by role
        for k in (1, 2, 3, 4):
            c.add_port(f"{name}_e{k}", port=pad.ports[f"e{k}"])
        t = gf.components.text(text=name, size=15, justify="center", layer="TEXT")
        tr = c << t
        tr.center = pad.center
    return c

# Cell 9 A single MZM
@gf.cell
def mzm_single(x_spacing:float=100, y_spacing:float=100, arm_length:float=2000, run:float=200, heater_length=100) -> gf.Component:
    c = gf.Component()

    # Instantiating all the component cells
    splitter         =    c << gf.components.mmi1x2(cross_section="strip_ob")
    combiner         =    c << gf.components.mmi1x2(cross_section="strip_ob")
    pn_up            =    c << gf.components.straight_pn(length=arm_length)
    pn_down          =    c << gf.components.straight_pn(length=arm_length)
    taper_up_left    =    c << gf.components.taper(width1=0.4, width2=0.5, length=10, cross_section="strip_ob")
    taper_up_right   =    c << gf.components.taper(width1=0.4, width2=0.5, length=10, cross_section="strip_ob")
    taper_down_left  =    c << gf.components.taper(width1=0.4, width2=0.5, length=10, cross_section="strip_ob")
    taper_down_right =    c << gf.components.taper(width1=0.4, width2=0.5, length=10, cross_section="strip_ob")
    strt1            =    c << gf.components.straight(length=run, cross_section="strip_ob")
    strt2            =    c << gf.components.straight(length=run, cross_section="strip_ob")
    h1               =    c << gf.components.straight_heater_metal(length=heater_length, cross_section="strip_ob", cross_section_waveguide_heater="strip_heater_ob",)
    h2               =    c << gf.components.straight_heater_metal(length=heater_length, cross_section="strip_ob", cross_section_waveguide_heater="strip_heater_ob",)
    electrode        =    c << twe(length=arm_length - 20, signal_width=y_spacing-2, gap=2, ground_width=10)
    term_resistance  =    c << termination()
    gsg              =    c << rf_pad_triplet()

    # Placing the components relative to one another (1/2)
    pn_up.x = pn_down.x
    pn_up.y = pn_down.y + y_spacing
    electrode.x   = pn_down.x
    electrode.y   = pn_down.y + y_spacing/2
    term_resistance.y = electrode.y
    term_resistance.xmin = electrode.xmax + x_spacing/2 
    gsg.xmax = electrode.xmin - x_spacing/2
    gsg.y = electrode.y

    # Connecting the component cells
    taper_up_left.connect("o2", pn_up.ports["o1"])
    taper_up_right.connect("o2", pn_up.ports["o2"])
    taper_down_left.connect("o2", pn_down.ports["o1"])
    taper_down_right.connect("o2", pn_down.ports["o2"])
    # heater.connect("o1", taper_up_right.ports["o1"])
    strt1.connect("o1", taper_down_right.ports["o1"])
    strt2.connect("o1", taper_up_right.ports["o1"])
    h1.connect("o1", strt2.ports["o2"])
    h2.connect("o1", strt1.ports["o2"])

    # Placing the components relative to one another (2/2)
    splitter.xmax = taper_up_left.xmin - 2*x_spacing
    splitter.y = (pn_up.y + pn_down.y)/2
    combiner.rotate(180)
    combiner.y = splitter.y
    combiner.xmin = h1.xmax + x_spacing

    gf.routing.route_single(
            component=c,
            port2=taper_up_left.ports["o1"],
            port1=splitter.ports["o2"],
            cross_section="strip_ob",
            #separation=10.0,
            steps = [{"x": gsg.xmin - 10}, {"y": taper_up_left.ports["o1"].center[1]}],
            #sort_ports=True,
        )

    gf.routing.route_single(
            component=c,
            port2=taper_down_left.ports["o1"],
            port1=splitter.ports["o3"],
            cross_section="strip_ob",
            #separation=10.0,
            steps = [{"x": gsg.xmin - 10}, {"y": taper_down_left.ports["o1"].center[1]}],
            #sort_ports=True,
            )
    gf.routing.route_bundle(
            component=c,
            ports1=[h1.ports["o2"], h2.ports["o2"]],
            ports2=[combiner.ports["o2"], combiner.ports["o3"]],
            cross_section="strip_ob",
            separation=10.0,
            sort_ports=True,
            )

    # Electrical Connections
    gf.routing.route_bundle_electrical(
            component = c,
            ports1 = [electrode.ports["g_t_r"], electrode.ports["g_b_r"]],
            ports2 = [term_resistance.ports["top_w"], term_resistance.ports["bot_w"]],
            bend="wire_corner",
            cross_section="metal_routing",

    )
    gf.routing.route_single(
            component = c,
            port1 = electrode.ports["g_t_l"],
            port2 = gsg.ports["G1_e3"],
            bend="wire_corner",
            cross_section="metal_routing",
    
        )
    gf.routing.route_single(
            component = c,
            port1 = electrode.ports["s_l"],
            port2 = gsg.ports["S_e3"],
            bend="wire_corner",
            cross_section="metal_routing",
        )
    gf.routing.route_single(
            component = c,
            port1 = electrode.ports["g_b_l"],
            port2 = gsg.ports["G2_e3"],
            bend="wire_corner",
            cross_section="metal_routing",
        )

    

    c.add_port(name="o1",  port=splitter.ports["o1"])
    c.add_port(name="o2",  port=combiner.ports["o1"])
    c.add_ports([p for p in pn_up.ports if p.port_type == "electrical"], prefix="arm1_")
    c.add_ports([p for p in pn_down.ports if p.port_type == "electrical"], prefix="arm2_")
    c.add_ports([p for p in h1.ports if p.port_type == "electrical"], prefix="bias_top_")
    c.add_ports([p for p in h2.ports if p.port_type == "electrical"], prefix="bias_bot_")
    c.add_port(name="rf_s",   port=electrode.ports["s_l"])
    c.add_port(name="rf_g_t", port=electrode.ports["g_t_l"])
    c.add_port(name="rf_g_b", port=electrode.ports["g_b_l"])

    x0, y0 = electrode.ports["s_r"].center
    x1 = term_resistance.ports["top_e"].center[0]
    spine = c << gf.components.rectangle(size=(x1 - x0, 10), layer="M3", port_type=None)
    spine.xmin = x0
    spine.y = y0

    return c

# Cell 10 Modulator bank
@gf.cell
def modulator_bank(pitch:float=300) -> gf.Component:

    c = gf.Component()

    mod1 = c << mzm_single()
    mod2 = c << mzm_single()
    mod3 = c << mzm_single()
    mod4 = c << mzm_single()

    mod1.x = mod2.x = mod3.x = mod4.x
    mod2.y = mod1.y + pitch
    mod3.y = mod2.y + pitch
    mod4.y = mod3.y + pitch

    c.add_port(name="in_1", port=mod1.ports["o1"])
    c.add_port(name="in_2", port=mod2.ports["o1"])
    c.add_port(name="in_3", port=mod3.ports["o1"])
    c.add_port(name="in_4", port=mod4.ports["o1"])

    c.add_port(name="out_1", port=mod1.ports["o2"])
    c.add_port(name="out_2", port=mod2.ports["o2"])
    c.add_port(name="out_3", port=mod3.ports["o2"])
    c.add_port(name="out_4", port=mod4.ports["o2"])
    
    c.add_ports([p for p in mod1.ports if p.port_type=="electrical"], prefix="lane1_")
    c.add_ports([p for p in mod2.ports if p.port_type=="electrical"], prefix="lane2_")
    c.add_ports([p for p in mod3.ports if p.port_type=="electrical"], prefix="lane3_")
    c.add_ports([p for p in mod4.ports if p.port_type=="electrical"], prefix="lane4_")

    return c

# Cell 11 Detector Bank
@gf.cell
def detector_bank(pitch:float=100.0)->gf.Component:
    c = gf.Component()
    det_1 = c << gf.components.ge_detector_straight_si_contacts()
    det_2 = c << gf.components.ge_detector_straight_si_contacts()
    det_3 = c << gf.components.ge_detector_straight_si_contacts()
    det_4 = c << gf.components.ge_detector_straight_si_contacts()
    
    det_2.y = det_1.y + pitch
    det_3.y = det_2.y + pitch
    det_4.y = det_3.y + pitch
    
    t_1 = c << gf.components.taper(width1=0.4, width2=0.5, length=10, cross_section="strip_ob")
    t_2 = c << gf.components.taper(width1=0.4, width2=0.5, length=10, cross_section="strip_ob")
    t_3 = c << gf.components.taper(width1=0.4, width2=0.5, length=10, cross_section="strip_ob")
    t_4 = c << gf.components.taper(width1=0.4, width2=0.5, length=10, cross_section="strip_ob")

    t_1.connect('o2', det_1.ports["o1"])
    t_2.connect('o2', det_2.ports["o1"])
    t_3.connect('o2', det_3.ports["o1"])
    t_4.connect('o2', det_4.ports["o1"])
    
    c.add_port(name = "ch_1", port = t_1.ports["o1"])
    c.add_port(name = "ch_2", port = t_2.ports["o1"])
    c.add_port(name = "ch_3", port = t_3.ports["o1"])
    c.add_port(name = "ch_4", port = t_4.ports["o1"])
    
    c.add_ports([p for p in det_1.ports if p.port_type == "electrical"], prefix="ch1_")
    c.add_ports([p for p in det_2.ports if p.port_type == "electrical"], prefix="ch2_")
    c.add_ports([p for p in det_3.ports if p.port_type == "electrical"], prefix="ch3_")
    c.add_ports([p for p in det_4.ports if p.port_type == "electrical"], prefix="ch4_")

    return c

# Cell 12 Optical Assembly
@gf.cell
def optical_assembly(x_spacing:float=400) -> gf.Component:
    c = gf.Component()

    ec_cell = partial(gf.components.edge_coupler_silicon, 
                      cross_section="strip_ob", 
                      width1=CORE_WIDTH) # 0.4 to match our waveguide, default is 0.5
    ec_w = c << gf.components.edge_coupler_array(edge_coupler=ec_cell, n=16, pitch=FIBER_PITCH, x_reflection = True, text=None)
    ec_w.xmin = 0
    ec_w.y = 0

    mzms = c << modulator_bank()
    mzms.y = ec_w.ports["o6"].y
    mzms.xmin = ec_w.xmax + x_spacing

    mux = c << mux_tree()
    mux.rotate(180)
    mux.y = mzms.y
    mux.xmin = mzms.xmax + x_spacing

    pds = c << detector_bank()
    pds.rotate(180)
    pds.ymax = mzms.ymin - x_spacing
    pds.xmax = mzms.xmax

    demux = c << mux_tree()
    demux.rotate(180)
    demux.x = mux.x 
    demux.y = pds.y

    ec_e = c << gf.components.edge_coupler_array(edge_coupler=ec_cell, n=2, pitch=FIBER_PITCH, x_reflection = False, text=None)
    ec_e.xmax = DIE_W 
    ec_e.y = ec_w.y

    # Edge Coupler Array --> Modulator Banks
    gf.routing.route_bundle(
            component=c,
            ports1=[mzms.ports['in_1'], mzms.ports['in_2'], mzms.ports['in_3'], mzms.ports['in_4']],
            ports2=[ec_w.ports['o1'], ec_w.ports['o2'], ec_w.ports['o3'], ec_w.ports['o4']],
            cross_section="strip_ob",
            separation=10.0,
            sort_ports=True,
            )

    # Modulator Bank --> Mux Tree
    gf.routing.route_bundle(
            component=c,
            ports1=[mzms.ports['out_1'], mzms.ports['out_2'], mzms.ports['out_3'], mzms.ports['out_4']],
            ports2=[mux.ports['ch1'], mux.ports['ch2'], mux.ports['ch3'], mux.ports['ch4']],
            cross_section="strip_ob",
            separation=10.0,
            sort_ports=True,
            )

    # MUX -> EC_east 
    # DeMux --> EC_east
    gf.routing.route_bundle(
        component=c,
        ports1=[mux.ports['in'], demux.ports['in']],
        ports2=[ec_e.ports['o1'], ec_e.ports['o2']],
        cross_section="strip_ob",
        separation=10.0,
        start_straight_length=100,
        sort_ports=True,
                )
    
    # Demux Tree --> Detector Bank
    gf.routing.route_bundle(
        component=c,
        ports1=[pds.ports['ch_1'], pds.ports['ch_2'], pds.ports['ch_3'], pds.ports['ch_4']],
        ports2=[demux.ports['ch1'], demux.ports['ch2'], demux.ports['ch3'], demux.ports['ch4']],
        cross_section="strip_ob",
        separation=10.0,
        sort_ports=True,
            )


    for i in range(12):
        c.add_port(name =f'ec{i+5}', port=ec_w.ports[f"o{i+5}"])

    c.add_ports([p for p in pds.ports if p.port_type == "electrical"])
    c.add_ports([p for p in mzms.ports if p.port_type == "electrical"])
    c.add_ports([p for p in mux.ports if p.port_type == "electrical"], prefix="mux_")
    c.add_ports([p for p in demux.ports if p.port_type == "electrical"], prefix="demux_")
    return c


# Cell 13 DC Pad array(s)
@gf.cell
def dc_pad_array(n_pads:int=36, pad_pitch:float=100, port_side:str="north") -> gf.Component:
    c = gf.Component()
    assert port_side in ("north", "south")
    for n in range(n_pads):
        pad = c << gf.components.pad_small()
        pad.x = n*pad_pitch
        if port_side == "north":
            name = f"DC_N{n}"
            c.add_port(name=name, port=pad.ports["e4"])
            t = c << gf.components.text(text=name, size=15, justify="center", layer="TEXT")
            t.center = pad.center
        elif port_side == "south":
            name = f"DC_S{n}"
            c.add_port(name=name, port=pad.ports["e2"])
            t = c << gf.components.text(text=name, size=15, justify="center", layer="TEXT")
            t.center = pad.center 
    return c

# Cell 14 Metal Routing (Mega)
@gf.cell
def metal_routing(y_spacing:float=200) -> gf.Component:
    c = gf.Component()
    oa = c << optical_assembly()
    x_span = oa.xsize
    N_PADS = int(x_span/DC_PITCH)
    pads_n = c << dc_pad_array(n_pads=N_PADS, pad_pitch=DC_PITCH, port_side="north")
    pads_s = c << dc_pad_array(n_pads=N_PADS, pad_pitch=DC_PITCH, port_side="south")
    pads_n.x = oa.x
    pads_s.x = oa.x
    pads_n.ymin = oa.ymax + y_spacing
    pads_s.ymin = oa.ymin - y_spacing


    # Detector ports
    det_ports = ["ch4_bot", "ch4_top", "ch3_bot", "ch3_top", "ch2_bot", "ch2_top", "ch1_bot", "ch1_top"]
    pads_1    = ["DC_S30", "DC_S29", "DC_S28", "DC_S27", "DC_S26", "DC_S25", "DC_S24", "DC_S23"]
    gf.routing.route_bundle(
        component = c,
        ports1 = [oa.ports[n] for n in det_ports],
        ports2 = [pads_s.ports[n] for n in pads_1],
        cross_section = "metal_routing",
        #bend = "wire_corner",
        separation=10.0,
        sort_ports = True,
        on_collision="show_error"
    )
    #gf.routing.route_single(
                #component = c,
                #port1 = electrode.ports["g_b_l"],
                #port2 = gsg.ports["G2_e3"],
                #bend="wire_corner",
                #cross_section="metal_routing",
    #)
    # Demux ports 
    gf.routing.route_single(
        component = c,
        port1 = oa.ports["demux_il_h1_e2"],
        port2 = pads_s.ports["DC_S41"],
        cross_section="metal_routing",
    )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["demux_il_h2_e2"],
        port2 = pads_s.ports["DC_S40"],
        cross_section="metal_routing",
        steps = [{"dy":-40}, {"x": pads_s.ports["DC_S40"].center[0]}],
        )
    
    gf.routing.route_single(
        component = c,
        port1 = oa.ports["demux_s1_h1_e2"],
        port2 = pads_s.ports["DC_S39"],
        cross_section="metal_routing",
        steps = [{"dy":-40}, {"x": pads_s.ports["DC_S39"].center[0]}],
        )
    
    gf.routing.route_single(
        component = c,
        port1 = oa.ports["demux_s1_h2_e2"],
        port2 = pads_s.ports["DC_S38"],
        cross_section="metal_routing",
        steps = [{"dy":-60}, {"x": pads_s.ports["DC_S38"].center[0]}],
        )
    
    gf.routing.route_single(
        component = c,
        port2 = oa.ports["demux_s2_h1_e2"],
        port1 = pads_s.ports["DC_S37"],
        cross_section="metal_routing",
        steps = [{"dy":70}, {"dx":-200}, {"dy":200}, {"x": oa.ports["demux_s2_h1_e2"].center[0]}],
        )
    
    gf.routing.route_single(
        component = c,
        port2 = oa.ports["demux_s2_h2_e2"],
        port1 = pads_s.ports["DC_S36"],
        cross_section="metal_routing",
        steps = [{"dy":50}, {"dx":-200}, {"dy":240}, {"x": oa.ports["demux_s2_h2_e2"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["mux_il_h1_e4"],
        port2 = pads_n.ports["DC_N41"],
        cross_section="metal_routing",
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["mux_il_h2_e4"],
        port2 = pads_n.ports["DC_N40"],
        cross_section="metal_routing",
        steps = [{"dy":+40}, {"x": pads_n.ports["DC_N40"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["mux_s1_h1_e4"],
        port2 = pads_n.ports["DC_N39"],
        cross_section="metal_routing",
        steps = [{"dy":50}, {"dx":125}, {"dy":150},{"x": pads_n.ports["DC_N39"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["mux_s1_h2_e4"],
        port2 = pads_n.ports["DC_N38"],
        cross_section="metal_routing",
        steps = [{"dy":70}, {"dx":195}, {"dy":170},{"x": pads_n.ports["DC_N38"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["mux_s2_h1_e4"],
        port2 = pads_n.ports["DC_N37"],
        cross_section="metal_routing",
        steps = [{"dy":50}, {"x": pads_n.ports["DC_N37"].center[0]}],
            )
    
    gf.routing.route_single(
        component = c,
        port1 = oa.ports["mux_s2_h2_e4"],
        port2 = pads_n.ports["DC_N36"],
        cross_section="metal_routing",
        steps = [{"dy":70}, {"x": pads_n.ports["DC_N36"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["lane4_bias_top_l_e2"],
        port2 = pads_n.ports["DC_N25"],
        cross_section="metal_routing",
        steps = [{"dy":70}, {"x": pads_n.ports["DC_N25"].center[0]}],
        )

    for i in range(4):
        gf.routing.route_single(
            component = c,
            port1 = oa.ports[f"lane{i+1}_bias_top_l_e4"],
            port2 = oa.ports[f"lane{i+1}_bias_bot_l_e2"],
            cross_section="metal_routing",
            )

    for k in range(3):
        gf.routing.route_single(
            component = c,
            port1 = oa.ports[f"lane{k+1}_bias_top_l_e2"],
            port2 = oa.ports[f"lane{k+2}_bias_bot_l_e4"],
            cross_section="metal_routing",
            )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["lane4_bias_top_r_e2"],
        port2 = pads_n.ports["DC_N26"],
        cross_section="metal_routing",
        steps = [{"dy":90}, {"x": pads_n.ports["DC_N26"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["lane4_bias_bot_r_e3"],
        port2 = pads_n.ports["DC_N27"],
        cross_section="metal_routing",
        steps = [{"dx":40}, {"dy":280}, {"x": pads_n.ports["DC_N27"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["lane3_bias_top_r_e3"],
        port2 = pads_n.ports["DC_N28"],
        cross_section="metal_routing",
        steps = [{"dx":60}, {"dy":520}, {"x": pads_n.ports["DC_N28"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["lane3_bias_bot_r_e3"],
        port2 = pads_n.ports["DC_N29"],
        cross_section="metal_routing",
        steps = [{"dx":80}, {"dy":640}, {"x": pads_n.ports["DC_N29"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["lane2_bias_top_r_e2"],
        port2 = pads_n.ports["DC_N30"],
        cross_section="metal_routing",
        steps = [{"dy":40}, {"dx":200}, {"y":pads_n.ports["DC_N30"].center[1]-80}, {"x": pads_n.ports["DC_N30"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["lane2_bias_bot_r_e3"],
        port2 = pads_n.ports["DC_N31"],
        cross_section="metal_routing",
        steps = [{"dx":220}, {"y":pads_n.ports["DC_N30"].center[1]-60}, {"x": pads_n.ports["DC_N31"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["lane1_bias_top_r_e2"],
        port2 = pads_n.ports["DC_N32"],
        cross_section="metal_routing",
        steps = [{"dy":40}, {"dx":260}, {"y":pads_n.ports["DC_N30"].center[1]-40}, {"x": pads_n.ports["DC_N32"].center[0]}],
        )

    gf.routing.route_single(
        component = c,
        port1 = oa.ports["lane1_bias_bot_r_e3"],
        port2 = pads_n.ports["DC_N33"],
        cross_section="metal_routing",
        steps = [{"dx":280}, {"y":pads_n.ports["DC_N30"].center[1]-20}, {"x": pads_n.ports["DC_N33"].center[0]}],
        )

    USED_S = {f"DC_S{n}" for n in (*range(23, 31), *range(36, 42))}     # 8 detectors + 6 RX tree
    USED_N = {f"DC_N{n}" for n in (*range(25, 34), *range(36, 42))}     # 1 + 8 + 6 TX tree
    for n in range(N_PADS):
        if f"DC_S{n}" not in USED_S:
            c.add_port(name=f"DC_S{n}", port=pads_s.ports[f"DC_S{n}"])
        if f"DC_N{n}" not in USED_N:
            c.add_port(name=f"DC_N{n}", port=pads_n.ports[f"DC_N{n}"])
    c.add_ports([p for p in oa.ports if p.port_type == "optical"])
    return c

# Cell 15 Die Frame (Topcell)
@gf.cell
def die_frame(margin: float = 100) -> gf.Component:
    c = gf.Component()
    top = c << metal_routing()
    STREET = 100.0 
    frame = c << gf.components.die(
        size=(top.xsize + 2*STREET, top.ysize + 2*margin + 2*STREET),
        street_width=STREET,
        die_name="P2_WDM4",
        text_size = 50.0,
        text_layer = 'TEXT'
    )
    frame.xmin = top.xmin - STREET
    frame.y = top.y
    
    c.add_ports(top.ports)
    return c

