
# Cell 0 Inspecting generic foundry components

import inspect
import gdsfactory as gf

gf.gpdk.PDK.activate()

targets = ["coupler",   "mmi1x2",    "straight_pn",   "straight_heater_metal",
           "ge_detector_straight_si_contacts",  "edge_coupler_silicon", "edge_coupler_array",
           "terminator", "via_stack_heater_m3",]

for name in targets:
    try:
        f = getattr(gf.components, name)
        sig = inspect.signature(f)
        print(f"--- {name} ---")
        print(sig)
        print()
    except AttributeError:
        print(f"--- {name} --- NOT FOUND")
        print()

#------------------------------------------------------------------------------------------#
#------------------------------------------------------------------------------------------#

# Cell 1 Design Parameters

WL_CENTER     = 1.301  # um
CHANNELS      = (1.271, 1.291, 1.311, 1.331) # um
CH_SPACING    = 0.020  # um
CORE_WIDTH    = 0.400  # um
BEND_RADIUS   = 10.0   # um
RADIUS_MIN    = 5.0    # um
FIBER_PITCH   = 127.0  # um
PROBE_PITCH   = 150.0  # um
DC_PITCH      = 100.0  # um

#------------------------------------------------------------------------------------------#
#------------------------------------------------------------------------------------------#

# Cell 2 Mode Analysis with femwell for Si wg with width 0.4 nm @1301 nm
import numpy as np

def n_si(lam):
    """ Refractive index of crystalline silicon Salzberg-Villa Sellmeier. lam in um."""
    l2 = lam**2
    return np.sqrt(11.6858 + 0.939816 / l2 + 0.00810461 * l2 / (l2 - 1.1071))

def n_sio2(lam):
    """ Refractive index of crystalline silicon Salzberg-Villa Sellmeier. lam in um."""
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

mesh = build_mesh(0.400, 0.220)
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

N_G = group_index(0.400, 0.220, 1.301)[1]

# FSR = (Wavelength)^2/(group_index * delta_l)
def delta_l(fsr, wl = WL_CENTER, n_g=N_G):
    """Path imbalance for a target FSR. All lengths in micrometers"""
    return wl**2/(n_g*fsr)
#------------------------------------------------------------------------------------------#
#------------------------------------------------------------------------------------------#

# Cell 3 Defining and registering a new cross section
pdk = gf.get_active_pdk()
from gdsfactory.cross_section import xsection
@xsection
def strip_ob(
    width:float = 0.4, 
    radius:float=10, 
    radius_min:float=5,
    **kwargs,
) -> gf.CrossSection:
    return gf.cross_section.strip(width=width, radius=radius, radius_min=radius_min)


pdk.cross_sections["strip_ob"] =  strip_ob    # registration side


from functools import partial
@xsection
def strip_heater_ob(
    width:float = 0.4,
    radius:float = 10,
    min_radius:float = 5,
) -> gf.CrossSection:
    return gf.cross_section.strip_heater_metal(width=width, radius=radius, radius_min=min_radius)
    
pdk.cross_sections["strip_heater_ob"] = strip_heater_ob

heater_ob = partial(gf.components.straight_heater_metal,
                    cross_section="strip_ob",
                    cross_section_waveguide_heater="strip_heater_ob")

xs = gf.get_cross_section("strip_ob")
# print(xs.name, xs.width, xs.radius, xs.radius_min)

xs2 = gf.get_cross_section("strip_heater_ob")
# print(xs2.name, xs2.width, xs2.radius)

#------------------------------------------------------------------------------------------#
#------------------------------------------------------------------------------------------#

# Cell 4: Asymmetric MZI (a single stage)
@gf.cell
def single_stage(fsr: float = 2*CH_SPACING,
                 gap:float = 0.2,
                 coupler_length:float = 20,
                 radius:float = BEND_RADIUS,
                 strt_length:float = 10,
                 ) -> gf.Component:


    c = gf.Component()
    Delta_L = delta_l(fsr)
    # The two arms of the AMZI
    P1 = gf.Path()
    P1 += gf.path.straight(length=strt_length)
    P1 += gf.path.euler(radius=radius, angle=90)
    P1 += gf.path.straight(length=Delta_L/2)
    P1 += gf.path.euler(radius=radius, angle=-90)
    P1 += gf.path.straight(length=2*strt_length)
    P1 += gf.path.euler(radius=radius, angle=-90)
    P1 += gf.path.straight(length=Delta_L/2)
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
    assert abs(imbalance - Delta_L) < 1e-3, f"imbalance {imbalance} != target {Delta_L}"

    long_arm  =  gf.path.extrude(P1, cross_section="strip_heater_ob")
    short_arm =  gf.path.extrude(P2, cross_section="strip_ob")

    # The input and the output couplers of the AMZI
    in_coupler  = c << gf.components.coupler(gap=gap,  length=coupler_length, cross_section="strip_ob")
    out_coupler = c << gf.components.coupler(gap=gap,  length=coupler_length, cross_section="strip_ob")

    la = c << long_arm
    sa = c << short_arm
    la.connect("o1", in_coupler.ports["o3"])
    sa.connect("o1", in_coupler.ports["o4"])
    out_coupler.connect("o2", la.ports['o2'])

    c.add_port("o1", port=in_coupler.ports["o1"])
    c.add_port("o2", port=in_coupler.ports["o2"])
    c.add_port("o3", port=out_coupler.ports["o3"])
    c.add_port("o4", port=out_coupler.ports["o4"])
    c.add_port("e1", port=la.ports["e1"])
    c.add_port("e2", port=la.ports["e2"])

    return c

#------------------------------------------------------------------------------------------#
#------------------------------------------------------------------------------------------#

# Cell 5 Multiplexer/Demultiplexer
@gf.cell
def mux_tree(x_spacing:float=100, y_spacing:float=100) -> gf.Component:

    c = gf.Component()

    # Instantiating
    interleaver = c << single_stage(fsr=2*CH_SPACING)
    splitter1   = c << single_stage(fsr=4*CH_SPACING)
    splitter2   = c << single_stage(fsr=4*CH_SPACING)

    # Placement
    splitter1.ymin   = splitter2.ymax + y_spacing
    splitter1.x      = splitter2.x
    interleaver.xmax = splitter1.xmin - x_spacing
    interleaver.y    = (splitter1.y + splitter2.y)/2

    # Connection
    gf.routing.route_bundle(
        component=c,
        ports1=[interleaver.ports["o3"], interleaver.ports["o4"]],
        ports2=[splitter1.ports["o1"], splitter2.ports["o1"]],
        cross_section="strip_ob",
        separation=10.0,
        sort_ports=True,
    )

    # Terminate the unconnected ports
    terminator = gf.components.terminator(cross_section_input="strip_ob")
    t1 = c << terminator
    t1.connect("o1", splitter1.ports["o2"])

    t2 = c << terminator
    t2.connect("o1", splitter2.ports["o2"])
    
    t3 = c << terminator
    t3.connect("o1", interleaver.ports["o2"])

    # Exposing the ports
    c.add_port(name="in", port=interleaver.ports["o1"])
    c.add_port(name="ch1", port=splitter1.ports["o3"])
    c.add_port(name="ch2", port=splitter1.ports["o4"])
    c.add_port(name="ch3", port=splitter2.ports["o3"])
    c.add_port(name="ch4", port=splitter2.ports["o4"])

    return c

#------------------------------------------------------------------------------------------#
#------------------------------------------------------------------------------------------#

# Cell 6: Single MZM
@gf.cell
def mzm_single(x_spacing:float=100, y_spacing:float=100, arm_length:float=2000, heater_length:float=100) -> gf.Component:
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
    heater           =    c << gf.components.straight_heater_metal(length=heater_length, cross_section="strip_ob", cross_section_waveguide_heater="strip_heater_ob",)
    straight         =    c << gf.components.straight(length=heater.xsize, cross_section="strip_ob")

    # Placing the components relative to one another (1/2)
    pn_up.x = pn_down.x
    pn_up.y = pn_down.y + y_spacing

    # Connecting the component cells
    taper_up_left.connect("o2", pn_up.ports["o1"])
    taper_up_right.connect("o2", pn_up.ports["o2"])
    taper_down_left.connect("o2", pn_down.ports["o1"])
    taper_down_right.connect("o2", pn_down.ports["o2"])
    heater.connect("o1", taper_up_right.ports["o1"])
    straight.connect("o1", taper_down_right.ports["o1"])

    # Placing the components relative to one another (2/2)
    splitter.xmax = taper_up_left.xmin - x_spacing
    splitter.y = (pn_up.y + pn_down.y)/2
    combiner.rotate(180)
    combiner.y = splitter.y
    combiner.xmin = heater.xmax + x_spacing

    gf.routing.route_bundle(
            component=c,
            ports1=[taper_up_left.ports["o1"], taper_down_left.ports["o1"]],
            ports2=[splitter.ports["o2"], splitter.ports["o3"]],
            cross_section="strip_ob",
            separation=10.0,
            sort_ports=True,
        )

    gf.routing.route_bundle(
            component=c,
            ports1=[heater.ports["o2"], straight.ports["o2"]],
            ports2=[combiner.ports["o2"], combiner.ports["o3"]],
            cross_section="strip_ob",
            separation=10.0,
            sort_ports=True,
            )

    c.add_port(name="o1",  port=splitter.ports["o1"])
    c.add_port(name="o2",  port=combiner.ports["o1"])
    c.add_ports([p for p in pn_up.ports if p.port_type == "electrical"], prefix="arm1_")
    c.add_ports([p for p in pn_down.ports if p.port_type == "electrical"], prefix="arm2_")
    c.add_ports([p for p in heater.ports if p.port_type == "electrical"], prefix="bias_")
    
    return c



# Cell 7 Modulator Bank
@gf.cell
def modulator_bank(pitch:float=750) -> gf.Component:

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
