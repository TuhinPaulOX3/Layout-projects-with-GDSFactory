# Cell 0A: Importing the libraries
#=======================================================================================
import numpy as np
import gdsfactory as gf
from gdsfactory.cross_section import xsection
from gdsfactory.typings import ComponentSpec, CrossSectionSpec
from functools import partial
gf.gpdk.PDK.activate()

# Cell 0B: Constants
#=======================================================================================
# Group index of the TE0 mode at 1550 nm, 0.90 um wide, 300 nm SiN.
# Source: Step 3, FEMWELL three-wavelength derivative (n_g = n_eff - lambda * dn_eff/dlambda).
# Needed because the ring radius for a given FSR depends on n_g, not n_eff.
N_G = 1.93398

# Waveguide width. Declared in Step 3: about 25% below the width where a second
# TE mode appears (cutoff bracket 1.20-1.25 um), so the guide stays single-mode.
CORE_WIDTH = 0.90

# Heater ring width and the arc it covers. NOT from Step 3: Step 3 computed
# nothing about heaters. Educated guesses.
HEATER_WIDTH = 2.0
HEATER_ANGLE = 90.0

# Bend radius for routing. Step 3 bend-loss sweep: loss is at or below 1e-3 dB
# per 90 deg from 50 um upward. Smaller bends are not used.
BEND_RADIUS = 50.0
RADIUS_MIN = 50.0

# Ring free spectral range, chosen in Step 3 (200 GHz). It sets the ring radius
# and, through the radius, the AMZI delay length.
FSR_TARGET = 200e9

# Speed of light in um/s. Needed because radius and lengths are in um while FSR is in Hz.
C_UM = 2.99792458e14

# Ring-to-bus gap in um. Step 3 estimate (about 1.0 um, +-0.1), from the coupling
# strength the ring needs. A hand estimate, not a solver result, so it stays a
# parameter we can change.
GAP = 1.0

# AMZI order. Step 3 literature choice (m = 3, as in the reference filter design).
# It sets the delay as delta_L = (2k + 1) * L_ring / (2m), so the AMZI period is
# 2m * FSR_ring = 1200 GHz. Needed so the pump sits on a null of the filter while
# the signal pair sits on its peaks.
M_ORDER = 3

# Which odd multiple of the basic delay is used: delta_L = (2k + 1) * L_ring / (2m).
# k = 0 is the shortest delay that gives the same filter response, so it uses the
# least waveguide length and area. Same formula as M_ORDER above.
K_ORDER = 0

# Length of the straight heated section in the AMZI arm, the mesh MZIs and the
# phase banks, in um. NOT from Step 3: a design choice. A longer heater needs less
# power per pi of phase but costs area and a little loss (Step 2 heater trade-off).
# 120 um is carried over from the earlier build.
HEATER_LENGTH = 120.0

# Cell 0C: Cross Section "sin_strip"
#=======================================================================================
@xsection
def sin_strip(
    width:float      = CORE_WIDTH,
    radius:float     = BEND_RADIUS,
    radius_min:float = RADIUS_MIN
)-> gf.CrossSection:
    return gf.cross_section.strip(width=width, radius=radius, radius_min=radius_min)

pdk = gf.get_active_pdk()
pdk.cross_sections["sin_strip"] = sin_strip

# Cell 0D: Calculating the ring radius
#=======================================================================================
def ring_radius(fsr:float, n_g:float)->float:
    return C_UM / (n_g * 2 * np.pi * fsr)

R = ring_radius(FSR_TARGET, N_G)
fsr_back = C_UM / (N_G * 2 * np.pi * R)

assert abs(fsr_back - FSR_TARGET) / FSR_TARGET < 1e-9

# Cell 1: Ring Squeezer
#=======================================================================================
@gf.cell
def ring_squeezer(fsr: float, n_g: float, gap: float, wg_width: float,
                  heater_width: float, heater_angle: float)-> gf.Component:
    c = gf.Component()
    R = C_UM/(n_g * 2 * np.pi * fsr)

    ring_wg = c << gf.components.ring(radius=R, width=wg_width, layer="WG")
    heater  = c << gf.components.ring(radius=R, width=heater_width, layer="HEATER", angle=heater_angle)

    strt_wg = c << gf.components.straight(length=2*R, width=wg_width)

    strt_wg.x = ring_wg.x
    strt_wg.ymax = ring_wg.ymin - gap

    c.add_port(name="o1", port=strt_wg.ports["o1"])
    c.add_port(name="o2", port=strt_wg.ports["o2"])

    vs_1 = c << gf.components.via_stack_heater_mtop()
    vs_2 = c << gf.components.via_stack_heater_mtop()

    vs_1.x = R  
    vs_1.y = 0
    vs_2.x = 0  # vs_2.x = R * np.cos(np.radians(heater_angle))
    vs_2.y = R  # vs_2.y = R * np.sin(np.radians(heater_angle))

    c.add_port(name="e1", port=vs_2.ports["e1"])
    c.add_port(name="e2", port=vs_2.ports["e2"])
    c.add_port(name="e3", port=vs_2.ports["e3"])
    c.add_port(name="e4", port=vs_2.ports["e4"])

    c.add_port(name="e5", port=vs_1.ports["e1"])
    c.add_port(name="e6", port=vs_1.ports["e2"])
    c.add_port(name="e7", port=vs_1.ports["e3"])
    c.add_port(name="e8", port=vs_1.ports["e4"])

    return c

# Cell 2: AMZI stage
#=======================================================================================
@xsection
def sin_strip_heater(
        width:float=CORE_WIDTH,
        heater_width:float = HEATER_WIDTH,
        radius:float = BEND_RADIUS,
        radius_min:float = RADIUS_MIN,
        **kw,
        ):
    return gf.cross_section.strip_heater_metal(width=width, heater_width=heater_width, radius=radius, radius_min=radius_min)

pdk.cross_sections["sin_strip_heater"] = sin_strip_heater

# The MMIs have a fixed 1.25 um access pitch regardless of cross_section.
# A 0.9 um cross-section makes the two access waveguides merge into one polygon
# ~14 um before the MMI. Run the MMI at its native 0.5 um and taper outside it.


@gf.cell
def mmi1x2_tapered(
    w_wide:float=CORE_WIDTH, 
    w_narrow:float=0.5, # MMI's native width
    taper_length:float=20.0 # Expected to be long enough for adiabtic behaviour
    ):
    c = gf.Component()
    mmi = c << gf.components.mmi1x2()
    for p in mmi.ports:
        t = c << gf.components.taper(length=taper_length, width1=w_narrow, width2=w_wide, cross_section="sin_strip")
        t.connect("o1", p)
        c.add_port(name=p.name, port=t.ports["o2"])
    return c

@gf.cell
def mmi2x2_tapered(
    w_wide:float=CORE_WIDTH, 
    w_narrow:float=0.5, 
    taper_length:float=20.0):
    c = gf.Component()
    mmi = c << gf.components.mmi2x2()
    for p in mmi.ports:
        t = c << gf.components.taper(length=taper_length, width1=w_narrow, width2=w_wide, cross_section="sin_strip")
        t.connect("o1", p)
        c.add_port(name=p.name, port=t.ports["o2"])
    return c

# cross_section alone does not reach the heated section - that is
# cross_section_waveguide_heater, which otherwise stays at 0.5 um.

heater_straight = partial(gf.components.straight_heater_metal,
                          cross_section="sin_strip",
                          cross_section_waveguide_heater="sin_strip_heater")

def amzi_delta_length(fsr:float, n_g:float, m:int, k:int):
    """dL = (2k+1) * L_ring / (2m). Puts the pump on a null, the pair on peaks."""
    return (2*k+1)*(C_UM / (n_g * fsr)) / (2 * m)

@gf.cell
def amzi_stage(fsr:float=FSR_TARGET, 
               n_g:float=N_G,
               m:int=M_ORDER,
               k:int=K_ORDER,
               heater_length:float=HEATER_LENGTH
               ) -> gf.Component:
    
    c = gf.Component()
    dl = amzi_delta_length(fsr, n_g, m, k)

    ref = c << gf.components.mzi(
        delta_length=dl,
        length_x=heater_length,
        cross_section="sin_strip",
        splitter=mmi1x2_tapered,
        combiner=mmi2x2_tapered,
        straight_x_top=heater_straight,
        auto_detect_port_names=True,
        )

    c.add_port(name='o1', port=ref.ports['o1'])
    c.add_port(name='o2', port=ref.ports['o2'])
    c.add_port(name='o3', port=ref.ports['o3'])

    c.add_port(name='l_e1_180', port=ref.ports["e1"])
    c.add_port(name='l_e3_90',  port=ref.ports["e3"])
    c.add_port(name='l_e6_0',   port=ref.ports["e6"])
    c.add_port(name='l_e8_270', port=ref.ports["e8"])
        
    c.add_port(name='r_e2_180',  port=ref.ports["e2"])
    c.add_port(name='r_e4_90',   port=ref.ports["e4"])
    c.add_port(name='r_e5_0',    port=ref.ports["e5"])
    c.add_port(name='r_e7_270',  port=ref.ports["e7"])


    c.info["delta_length"] = dl
    c.info["filter_fsr_hz"] = C_UM / (n_g * dl)

    return c

# Cell 3: Pump Splitter Tree
@gf.cell
def pump_splitter_tree(coupler:ComponentSpec,
                       noutputs:int,
                       cross_section:CrossSectionSpec,
                       spacing:tuple,
                       )->gf.Component:
    c = gf.Component()
    ref = c << gf.components.splitter_tree(
        coupler=coupler,
        noutputs=noutputs,
        spacing=spacing,
        cross_section=cross_section,
    )

    c.add_port(name="in", port=ref.ports["o1_0_0"])
    c.add_port(name="o1", port=ref.ports["o2_1_2"])
    c.add_port(name="o2", port=ref.ports["o2_1_1"])
    c.add_port(name="o3", port=ref.ports["o2_1_4"])
    c.add_port(name="o4", port=ref.ports["o2_1_3"])

    return c

# Cell 4 MZI Unit
#=======================================================================================
@gf.cell
def mzi_unit(delta_length, heater_length, cross_section)->gf.Component:
    c = gf.Component()
    mzi = c << gf.components.mzi(delta_length=delta_length,
                                 splitter=mmi2x2_tapered,
                                 combiner=mmi2x2_tapered,
                                 straight_x_top=heater_straight,
                                 length_y=45.125, # To make the MZI as tall as the rail pitch
                                 length_x=heater_length,
                                 cross_section=cross_section,
                                 auto_detect_port_names=True
                                 )
    
    y_theta = mzi.ports["e1"].center[1]          # height of the θ heater's centre line (102.625)
    gap = 100                                    # horizontal room to the left of the MZI input

    tps = c << heater_straight(length=heater_length)
    tps.move(origin=tps.ports["o2"].center,
            destination=(mzi.ports["o2"].center[0] - gap, y_theta))

    y_mid   = (mzi.ports["o1"].center[1] + mzi.ports["o2"].center[1]) / 2   # centre line of the MZI inputs (0.0)
    y_lower = 2 * y_mid - y_theta                                           # mirror of the θ heater height

    strt = c << gf.components.straight(length=heater_length, cross_section="sin_strip")
    strt.move(origin=strt.ports["o2"].center,
          destination=(tps.ports["o2"].center[0], y_lower))

    gf.routing.route_bundle(
    c,
    ports1=[tps.ports["o2"], strt.ports["o2"]],   # sources: shifter output, reference-straight output
    ports2=[mzi.ports["o2"], mzi.ports["o1"]],    # targets, in the same order
    cross_section="sin_strip",
    sort_ports=False,
    )

    c.add_port(name='theta_l_e1', port = mzi.ports['e1'])   # 180
    c.add_port(name='theta_l_e2', port = mzi.ports['e3'])   #  90
    c.add_port(name='theta_l_e3', port = mzi.ports['e6'])   #   0
    c.add_port(name='theta_l_e4', port = mzi.ports['e8'])   # 270
    
    c.add_port(name='theta_r_e1', port = mzi.ports['e2'])   # 180
    c.add_port(name='theta_r_e2', port = mzi.ports['e4'])   #  90
    c.add_port(name='theta_r_e3', port = mzi.ports['e5'])   #   0
    c.add_port(name='theta_r_e4', port = mzi.ports['e7'])   # 270
    
    c.add_port(name='phi_l_e1',   port = tps.ports['l_e1']) # 180
    c.add_port(name='phi_l_e2',   port = tps.ports['l_e2']) # 90
    c.add_port(name='phi_l_e3',   port = tps.ports['l_e3']) # 0
    c.add_port(name='phi_l_e4',   port = tps.ports['l_e4']) # 270
        
    c.add_port(name='phi_r_e1',   port = tps.ports['r_e1']) # 180
    c.add_port(name='phi_r_e2',   port = tps.ports['r_e2']) # 90
    c.add_port(name='phi_r_e3',   port = tps.ports['r_e3']) # 0
    c.add_port(name='phi_r_e4',   port = tps.ports['r_e4']) # 270
    
    c.add_port(name='o2', port = tps.ports['o1'])
    c.add_port(name='o1', port = strt.ports['o1'])
    c.add_port(name='o3', port = mzi.ports['o3'])
    c.add_port(name='o4', port = mzi.ports['o4'])

    return c

# Cell 5: Clement's Mesh
#=======================================================================================
@gf.cell
def mesh_n4(x_spacing:float, y_spacing:float):

    c = gf.Component()

    ref1 = c << mzi_unit(delta_length=0.0, heater_length=HEATER_LENGTH, cross_section="sin_strip")
    ref2 = c << mzi_unit(delta_length=0.0, heater_length=HEATER_LENGTH, cross_section="sin_strip")
    ref3 = c << mzi_unit(delta_length=0.0, heater_length=HEATER_LENGTH, cross_section="sin_strip")
    ref4 = c << mzi_unit(delta_length=0.0, heater_length=HEATER_LENGTH, cross_section="sin_strip")
    ref5 = c << mzi_unit(delta_length=0.0, heater_length=HEATER_LENGTH, cross_section="sin_strip")
    ref6 = c << mzi_unit(delta_length=0.0, heater_length=HEATER_LENGTH, cross_section="sin_strip")

    ref2.x = ref1.x
    ref2.ymin = ref1.ymax + y_spacing

    ref3.xmin = ref1.xmax + x_spacing
    ref3.y = (ref1.y + ref2.y)/2

    ref4.y = ref1.y
    ref4.xmin = ref3.xmax + x_spacing

    ref5.xmin = ref3.xmax + x_spacing
    ref5.y = ref2.y 

    ref6.xmin = ref5.xmax + x_spacing 
    ref6.y = ref3.y 

    gf.routing.route_bundle(
    c,
    ports1=[ref2.ports["o4"]],
    ports2=[ref3.ports["o2"]],
    cross_section="sin_strip",
    sort_ports=False,
    )

    gf.routing.route_bundle(
    c,
    ports1=[ref1.ports["o3"]],
    ports2=[ref3.ports["o1"]],
    cross_section="sin_strip",
    sort_ports=False,
    )
    gf.routing.route_bundle(
    c,
    ports1=[ref3.ports["o4"]],
    ports2=[ref4.ports["o2"]],
    cross_section="sin_strip",
    sort_ports=False,
    )
    gf.routing.route_bundle(
    c,
    ports1=[ref3.ports["o3"]],
    ports2=[ref5.ports["o1"]],
    cross_section="sin_strip",
    sort_ports=False,
    )
    gf.routing.route_bundle(
    c,
    ports1=[ref5.ports["o4"]],
    ports2=[ref6.ports["o2"]],
    cross_section="sin_strip",
    sort_ports=False,
    )
    
    gf.routing.route_bundle(
    c,
    ports1=[ref4.ports["o3"]],
    ports2=[ref6.ports["o1"]],
    cross_section="sin_strip",
    sort_ports=False,
    )

    gf.routing.route_bundle(
    c,
    ports1=[ref2.ports["o3"]],
    ports2=[ref5.ports["o2"]],
    cross_section="sin_strip",
    sort_ports=False,
    )

    gf.routing.route_bundle(
    c,
    ports1=[ref1.ports["o4"]],
    ports2=[ref4.ports["o1"]],
    cross_section="sin_strip",
    sort_ports=False,
    )

    length_1 = ref6.ports["o3"].center[0] - ref4.ports["o3"].center[0]
    length_2 = ref6.ports["o4"].center[0] - ref4.ports["o4"].center[0]
    assert length_1 == length_2

    wg_1 = c << gf.components.straight(length=length_1, cross_section='sin_strip')
    wg_2 = c << gf.components.straight(length=length_2, cross_section='sin_strip')
    
    wg_1.connect('o1', ref5.ports['o3'])
    wg_2.connect('o1', ref4.ports['o4'])

    c.add_port(name='in_1', port=ref2.ports["o2"])
    c.add_port(name='in_2', port=ref2.ports["o1"])
    c.add_port(name='in_3', port=ref1.ports["o2"])
    c.add_port(name='in_4', port=ref1.ports["o1"])
    c.add_port(name='out_1', port=wg_1.ports["o2"])
    c.add_port(name='out_2', port=ref6.ports["o3"])
    c.add_port(name='out_3', port=ref6.ports['o4'])
    c.add_port(name='out_4', port=wg_2.ports["o2"])

    c.add_ports([p for p in ref1.ports if p.port_type == "electrical"], prefix="m1_")
    c.add_ports([p for p in ref2.ports if p.port_type == "electrical"], prefix="m2_")
    c.add_ports([p for p in ref3.ports if p.port_type == "electrical"], prefix="m3_")
    c.add_ports([p for p in ref4.ports if p.port_type == "electrical"], prefix="m4_")
    c.add_ports([p for p in ref5.ports if p.port_type == "electrical"], prefix="m5_")
    c.add_ports([p for p in ref6.ports if p.port_type == "electrical"], prefix="m6_")

    return c

# Cell 6 Phase Bank
#=======================================================================================
@gf.cell
def phase_bank(heater_length)->gf.Component:
    c = gf.Component()
    tops = c << heater_straight(length=heater_length)

    c.add_ports(tops.ports)
    return c

# Cell 7 AMZI Filter
#=======================================================================================
@gf.cell
def reject_with_terminator(bend_dx, drop, taper_length) -> gf.Component:
    c = gf.Component()
    sbend = c << gf.components.bend_s(size= (bend_dx, -drop), cross_section="sin_strip")
    termi = c << gf.components.terminator(length=taper_length, cross_section_input="sin_strip", tapered_width=0.25, doping_layers=())
    termi.connect("o1", sbend.ports["o2"])
    c.add_port(name="o1", port=sbend.ports["o1"])
    return c

@gf.cell
def amzi_filter(fsr, n_g, m, k, heater_length, bend_dx, drop, taper_length, l_sep) -> gf.Component:

    c = gf.Component()

    amzi_1 = c << amzi_stage(fsr=fsr, n_g=n_g, m=m, k=k, heater_length=heater_length)
    strt_1 = c << gf.components.straight(length=l_sep, cross_section="sin_strip")
    strt_1.connect("o1", amzi_1.ports["o2"])
    term_1 = c << reject_with_terminator(bend_dx=bend_dx, drop=drop, taper_length=taper_length)
    term_1.connect("o1", amzi_1.ports["o3"])

    amzi_2 = c << amzi_stage(fsr=fsr, n_g=n_g, m=m, k=k, heater_length=heater_length)
    amzi_2.connect("o1", strt_1.ports["o2"])
    strt_2 = c << gf.components.straight(length=l_sep,  cross_section="sin_strip")
    strt_2.connect("o1", amzi_2.ports["o2"])
    term_2 = c << reject_with_terminator(bend_dx=bend_dx, drop=drop, taper_length=taper_length)
    term_2.connect("o1", amzi_2.ports["o3"])


    amzi_3 = c << amzi_stage(fsr=fsr, n_g=n_g, m=m, k=k, heater_length=heater_length)
    amzi_3.connect("o1", strt_2.ports["o2"])
    strt_3 = c << gf.components.straight(length=l_sep,  cross_section="sin_strip")
    strt_3.connect("o1", amzi_3.ports["o2"])
    term_3 = c << reject_with_terminator(bend_dx=bend_dx, drop=drop, taper_length=taper_length)
    term_3.connect("o1", amzi_3.ports["o3"])

    c.add_port(name = 'in',  port = amzi_1.ports['o1'])
    c.add_port(name = 'pass', port = strt_3.ports['o2'])
    
    c.add_ports([p for p in amzi_1.ports if p.port_type=="electrical"], prefix="s1_")
    c.add_ports([p for p in amzi_2.ports if p.port_type=="electrical"], prefix="s2_")
    c.add_ports([p for p in amzi_3.ports if p.port_type=="electrical"], prefix="s3_")
    

    return c

# Cell 8 Edge Coupler
#=======================================================================================
@gf.cell
def coupler_opt(n_couplers=5, length=100.0, width_tip=0.25, side:str="west") -> gf.Component:
    if side not in ("east", "west"):
        raise ValueError(f"side must be 'east' or 'west', got {side!r}")
    c = gf.Component()
    for i in range(n_couplers):
        ec = c << gf.components.edge_coupler_silicon(length=length, width1=CORE_WIDTH, width2=width_tip, cross_section="sin_strip")
        if side == "west": ec.rotate(180)
        ec.move((0, i*127))
        
        c.add_port(name=f"chip_{i+1}", port=ec.ports["o1"])
        c.add_port(name=f"tip_{i+1}", port=ec.ports["o2"])
    return c

# Cell 9 Electrical Pad frame
#=======================================================================================
@gf.cell
def pad_frame(n: int, pitch: float = 100.0, size: tuple = (80.0, 80.0), facing: float = 270.0) -> gf.Component:
    c = gf.Component()
    array = c << gf.components.pad_array(
                pad="pad",
                columns=n,
                rows=1,
                size=size,
                column_pitch=pitch,
                port_orientation=facing,
    )
    
    for p in range(n):
        c.add_port(name=f"pad_{p+1}", port=array.ports[p])
    c.info["pitch"] = pitch
    c.info["n_pads"] = n
    return c

# Cell 10 Die Assembly
#=======================================================================================
RAIL_PITCH         = 291.5  # rail pitch = half the tree spacing = MZI arm separation (201.25 + 2·45.125)
FAN_FILTER_TO_MESH = 500.0  # Filter/phase bank to mesh fanout
FAN_MESH_TO_FACET  = 400.0  # mesh pairs -> 127 uniform
FAN_FACET_TO_TREE  = 250.0  # west facet -> tree input

@gf.cell
def die_assembly()->gf.Component:

    c = gf.Component()
    tree = c << pump_splitter_tree(coupler=mmi1x2_tapered, noutputs=4, spacing=(150.0, 583.0), cross_section="sin_strip")
    ring = ring_squeezer(fsr=FSR_TARGET, n_g=N_G, wg_width=CORE_WIDTH,
                         heater_width=HEATER_WIDTH, heater_angle=HEATER_ANGLE, gap=GAP)
    ring_1 = c << ring
    ring_1.connect('o1', tree.ports['o1'])
    ring_2 = c << ring
    ring_2.connect('o1', tree.ports['o2'])
    ring_3 = c << ring
    ring_3.connect('o1', tree.ports['o3'])
    ring_4 = c << ring
    ring_4.connect('o1', tree.ports['o4'])

    amzi = amzi_filter(fsr = FSR_TARGET, n_g = N_G, m = M_ORDER, k = K_ORDER, heater_length = HEATER_LENGTH, bend_dx=100, drop=40, taper_length=100,l_sep=220)
    amzi_1 = c << amzi
    amzi_1.connect('in', ring_1.ports['o2'])
    amzi_2 = c << amzi
    amzi_2.connect('in', ring_2.ports['o2'])
    amzi_3 = c << amzi
    amzi_3.connect('in', ring_3.ports['o2'])
    amzi_4 = c << amzi
    amzi_4.connect('in', ring_4.ports['o2'])

    length = reject_with_terminator(bend_dx=100, drop=40, taper_length=100).xsize

    phase = phase_bank(HEATER_LENGTH)
    phase_1 = c << phase
    phase_2 = c << phase
    phase_3 = c << phase
    phase_4 = c << phase

    strt_1 = c << gf.components.straight(length=length, cross_section="sin_strip")
    strt_1.connect("o1", amzi_1.ports["pass"])
    phase_1.connect('o1', strt_1.ports['o2'])

    strt_2 = c << gf.components.straight(length=length, cross_section="sin_strip")
    strt_2.connect("o1", amzi_2.ports['pass'])
    phase_2.connect('o1', strt_2.ports['o2'])

    strt_3 = c << gf.components.straight(length=length, cross_section="sin_strip")
    strt_3.connect("o1", amzi_3.ports["pass"])
    phase_3.connect('o1', strt_3.ports['o2'])

    strt_4 = c << gf.components.straight(length=length, cross_section="sin_strip")
    strt_4.connect("o1", amzi_4.ports["pass"])
    phase_4.connect('o1', strt_4.ports['o2'])

    unit = mzi_unit(delta_length=0.0, heater_length=HEATER_LENGTH, cross_section="sin_strip")
    y_spacing = round(2 * RAIL_PITCH - unit.ysize, 3)
    mesh = c << mesh_n4(x_spacing = 250.0, # choice
                        y_spacing=y_spacing)
    mesh.y = tree.y
    mesh.xmin = phase_4.xmax + FAN_FILTER_TO_MESH  # choice

    mesh.move(origin=mesh.ports["in_1"].center,
              destination=(mesh.ports["in_1"].center[0], phase_4.ports["o2"].center[1]))

    # mesh_n4 to the phase banks
    left_ports  = [phase_1.ports['o2'], phase_2.ports['o2'], phase_3.ports['o2'], phase_4.ports['o2']]
    right_ports = [mesh.ports['in_1'], mesh.ports['in_2'], mesh.ports['in_3'], mesh.ports['in_4']]
        
    gf.routing.route_bundle(
    c,
    left_ports,
    right_ports,
    separation=10,
    radius=RADIUS_MIN,
    start_straight_length=0,
    sort_ports=True,
    cross_section="sin_strip",
    )

    ec1 = c << coupler_opt(side="west")
    ec1.xmax = tree.xmin - FAN_FACET_TO_TREE
    ec1.y = tree.y

    ec2 = c << coupler_opt(n_couplers=13, side="east")
    ec2.xmin = mesh.xmax + FAN_MESH_TO_FACET
    ec2.y = mesh.y

    # edge_coupler to the pump tree
    gf.routing.route_bundle(
    c,
    ec1.ports["chip_3"],
    tree.ports["in"],
    start_straight_length=100,
    sort_ports=True,
    cross_section="sin_strip",
    )

    # mesh_n4 to the edge_couplers
    ports1  = [mesh.ports['out_1'], mesh.ports['out_2'], mesh.ports['out_3'], mesh.ports['out_4']]
    ports2 = [ec2.ports['chip_11'], ec2.ports['chip_8'], ec2.ports['chip_6'], ec2.ports['chip_3']]
        
    gf.routing.route_bundle(
    c,
    ports1,
    ports2,
    separation=100,
    radius=RADIUS_MIN,
    start_straight_length=0,
    sort_ports=True,
    cross_section="sin_strip",
    )


    c.add_ports([p for p in tree.ports  if p.port_type == "electrical"], prefix="tree_")
        
    c.add_ports([p for p in mesh.ports  if p.port_type == "electrical"], prefix="mesh_")
    
    c.add_ports([p for p in ring_1.ports if p.port_type == "electrical"], prefix="ring1_")
    c.add_ports([p for p in ring_2.ports if p.port_type == "electrical"], prefix="ring2_")
    c.add_ports([p for p in ring_3.ports if p.port_type == "electrical"], prefix="ring3_")
    c.add_ports([p for p in ring_4.ports if p.port_type == "electrical"], prefix="ring4_")
    
    c.add_ports([p for p in phase_1.ports if p.port_type == "electrical"], prefix="phase1_")
    c.add_ports([p for p in phase_2.ports if p.port_type == "electrical"], prefix="phase2_")
    c.add_ports([p for p in phase_3.ports if p.port_type == "electrical"], prefix="phase3_")
    c.add_ports([p for p in phase_4.ports if p.port_type == "electrical"], prefix="phase4_")
    
    c.add_ports([p for p in amzi_1.ports if p.port_type == "electrical"], prefix="filter1_")
    c.add_ports([p for p in amzi_2.ports if p.port_type == "electrical"], prefix="filter2_")
    c.add_ports([p for p in amzi_3.ports if p.port_type == "electrical"], prefix="filter3_")
    c.add_ports([p for p in amzi_4.ports if p.port_type == "electrical"], prefix="filter4_")
    return c

# Cell 11 Electrical Routing
#=======================================================================================
# Pad plan. Pads are numbered left to right on the north row (one per 100 um).
#   rings            pads 4-7   signals (pad_4 = ring1 ... pad_7 = ring4), pad_8 ground
#   filter stage 1   pads 12-15 signals (filter1 ... filter4), pad_16 ground
#   filter stage 2   pads 18-21 signals, pad_22 ground
#   filter stage 3   pads 24-27 signals, pad_28 ground
#   phase banks      pads 31-34 signals (phase1 ... phase4), pad_35 ground
#   mesh units m1-m3 pads 39-41 and 44-50
#   mesh units m4-m6 pads 58-60 and 70-76
# Each vertical stack shares one ground: the grounds of the four rails are chained
# first, then one wire goes to the ground pad.

@gf.cell
def metal_routing(y_spacing: float = 200, pad_pitch: float = 100) -> gf.Component:
    c = gf.Component()
    oa = c << die_assembly()
    n_pads = int(oa.xsize / pad_pitch)
    pads = c << pad_frame(n=n_pads, pitch=pad_pitch, size=(80.0, 80.0), facing=270.0)
    pads.ymin = oa.ymax + y_spacing
    pads.x = oa.x
    c.add_ports(pads.ports)

    # ground routing of the rings
    for i in range(1, 4):
        gf.routing.route_single(
            component=c,
            port1=oa.ports[f"ring{i}_e6"],
            port2=oa.ports[f"ring{i+1}_e8"],
            cross_section="metal_routing",
            on_error="error",
        )
    # the top ring's ground goes to its pad; the wire comes in 40 um below the pad row
    gf.routing.route_bundle(
        component=c,
        ports1=[oa.ports["ring4_e6"]],
        ports2=[pads.ports["pad_8"]],
        cross_section="metal_routing",
        sort_ports=False,
        steps=[{"y": pads.ports["pad_8"].y - 40}],
    )

    # ground routing of the filters
    for j in range(1, 4):
        for i in range(1, 4):
            gf.routing.route_single(
                component=c,
                port1=oa.ports[f"filter{i}_s{j}_r_e4_90"],
                port2=oa.ports[f"filter{i+1}_s{j}_r_e7_270"],
                cross_section="metal_routing",
                on_error="error",
            )

    # ground routing of the phase banks
    for i in range(1, 4):
        gf.routing.route_single(
            component=c,
            port1=oa.ports[f"phase{i}_r_e2"],
            port2=oa.ports[f"phase{i+1}_r_e4"],
            cross_section="metal_routing",
            on_error="error",
        )

    # common ground connections in the mesh
    gf.routing.route_single(
        component=c,
        port1=oa.ports["mesh_m1_phi_r_e2"],
        port2=oa.ports["mesh_m2_phi_r_e4"],
        cross_section="metal_routing",
        on_error="error",
    )

    gf.routing.route_single(
        component=c,
        port1=oa.ports["mesh_m1_theta_r_e2"],
        port2=oa.ports["mesh_m2_theta_r_e4"],
        cross_section="metal_routing",
        on_error="error",
    )

    gf.routing.route_single(
        component=c,
        port1=oa.ports["mesh_m4_phi_r_e2"],
        port2=oa.ports["mesh_m5_phi_r_e4"],
        cross_section="metal_routing",
        on_error="error",
    )

    gf.routing.route_single(
        component=c,
        port1=oa.ports["mesh_m4_theta_r_e2"],
        port2=oa.ports["mesh_m5_theta_r_e4"],
        cross_section="metal_routing",
        on_error="error",
    )

    # signal routing: rings
    gf.routing.route_bundle(
        component=c,
        ports1=[oa.ports["ring4_e1"], oa.ports["ring3_e1"], oa.ports["ring2_e1"], oa.ports["ring1_e1"]],
        ports2=[pads.ports["pad_7"], pads.ports["pad_6"], pads.ports["pad_5"], pads.ports["pad_4"]],
        cross_section="metal_routing",
        sort_ports=False,
        separation=10.0,
        raise_on_error=True,
        on_collision="error",
    )

    # signal routing: filter stages 1 to 3 (ground pad first, then filter4 ... filter1)
    gf.routing.route_bundle(
        component=c,
        ports1=[oa.ports["filter4_s1_r_e4_90"], oa.ports["filter4_s1_l_e1_180"], oa.ports["filter3_s1_l_e1_180"],
                oa.ports["filter2_s1_l_e1_180"], oa.ports["filter1_s1_l_e1_180"]],
        ports2=[pads.ports["pad_16"], pads.ports["pad_15"], pads.ports["pad_14"], pads.ports["pad_13"], pads.ports["pad_12"]],
        cross_section="metal_routing",
        sort_ports=False,
        separation=10.0,
        raise_on_error=True,
        on_collision="error",
    )

    gf.routing.route_bundle(
        component=c,
        ports1=[oa.ports["filter4_s2_r_e4_90"], oa.ports["filter4_s2_l_e1_180"], oa.ports["filter3_s2_l_e1_180"],
                oa.ports["filter2_s2_l_e1_180"], oa.ports["filter1_s2_l_e1_180"]],
        ports2=[pads.ports["pad_22"], pads.ports["pad_21"], pads.ports["pad_20"], pads.ports["pad_19"], pads.ports["pad_18"]],
        cross_section="metal_routing",
        sort_ports=False,
        separation=10.0,
        raise_on_error=True,
        on_collision="error",
    )

    gf.routing.route_bundle(
        component=c,
        ports1=[oa.ports["filter4_s3_r_e4_90"], oa.ports["filter4_s3_l_e1_180"], oa.ports["filter3_s3_l_e1_180"],
                oa.ports["filter2_s3_l_e1_180"], oa.ports["filter1_s3_l_e1_180"]],
        ports2=[pads.ports["pad_28"], pads.ports["pad_27"], pads.ports["pad_26"], pads.ports["pad_25"], pads.ports["pad_24"]],
        cross_section="metal_routing",
        sort_ports=False,
        separation=10.0,
        raise_on_error=True,
        on_collision="error",
    )

    # signal routing: phase banks (ground first, then phase4 ... phase1)
    gf.routing.route_bundle(
        component=c,
        ports1=[oa.ports["phase4_r_e2"], oa.ports["phase4_l_e1"], oa.ports["phase3_l_e1"],
                oa.ports["phase2_l_e1"], oa.ports["phase1_l_e1"]],
        ports2=[pads.ports["pad_35"], pads.ports["pad_34"], pads.ports["pad_33"],
                pads.ports["pad_32"], pads.ports["pad_31"]],
        cross_section="metal_routing",
        sort_ports=False,
        separation=10.0,
        raise_on_error=True,
        on_collision="error",
    )

    # signal routing: mesh units m4-m6
    gf.routing.route_bundle(
        component=c,
        ports1=[oa.ports["mesh_m6_theta_r_e2"], oa.ports["mesh_m6_theta_l_e2"],
                oa.ports["mesh_m6_phi_r_e2"], oa.ports["mesh_m6_phi_l_e2"],
                oa.ports["mesh_m5_theta_r_e2"], oa.ports["mesh_m5_theta_l_e2"],
                oa.ports["mesh_m4_theta_l_e1"]],
        ports2=[pads.ports["pad_76"], pads.ports["pad_75"], pads.ports["pad_74"], pads.ports["pad_73"],
                pads.ports["pad_72"], pads.ports["pad_71"], pads.ports["pad_70"]],
        cross_section="metal_routing",
        sort_ports=False,
        separation=10.0,
        raise_on_error=True,
        on_collision="error",
    )
    gf.routing.route_bundle(
        component=c,
        ports1=[oa.ports["mesh_m5_phi_r_e2"], oa.ports["mesh_m5_phi_l_e2"],
                oa.ports["mesh_m4_phi_l_e1"]],
        ports2=[pads.ports["pad_60"], pads.ports["pad_59"], pads.ports["pad_58"]],
        cross_section="metal_routing",
        sort_ports=False,
        separation=10.0,
        raise_on_error=True,
        on_collision="error",
    )

    # signal routing: mesh units m1-m3
    gf.routing.route_bundle(
        component=c,
        ports1=[oa.ports["mesh_m3_theta_r_e2"], oa.ports["mesh_m3_theta_l_e2"],
                oa.ports["mesh_m3_phi_r_e2"], oa.ports["mesh_m3_phi_l_e2"],
                oa.ports["mesh_m2_theta_r_e2"], oa.ports["mesh_m2_theta_l_e2"],
                oa.ports["mesh_m1_theta_l_e1"]],
        ports2=[pads.ports["pad_50"], pads.ports["pad_49"], pads.ports["pad_48"], pads.ports["pad_47"],
                pads.ports["pad_46"], pads.ports["pad_45"], pads.ports["pad_44"]],
        cross_section="metal_routing",
        sort_ports=False,
        separation=10.0,
        raise_on_error=True,
        on_collision="error",
    )
    gf.routing.route_bundle(
        component=c,
        ports1=[oa.ports["mesh_m2_phi_r_e2"], oa.ports["mesh_m2_phi_l_e2"],
                oa.ports["mesh_m1_phi_l_e1"]],
        ports2=[pads.ports["pad_41"], pads.ports["pad_40"], pads.ports["pad_39"]],
        cross_section="metal_routing",
        sort_ports=False,
        separation=10.0,
        raise_on_error=True,
        on_collision="error",
    )
    return c

# Cell 12 Die Frame
#=======================================================================================
@gf.cell
def die_frame(
    margin_y:float = 250.0, # core to the OUTSIDE edge of the street, top and bottom (design choice).
    # Clear gap inside the frame = margin_y - street_width = 150 um; the die label sits in the south band.
    street_width:float = 100.0, # width of the frame ring on all four sides
    die_name:str = "P5_Gaussian_Boson_Sampling_source",
    text_size: float = 100.0, 
) -> gf.Component:
    # x: outer size = core width + 2 streets, so the frame opening equals the core width
    # and the edge-coupler facets sit flush with the opening (no clear gap left and right).
    # y: outer size = core height + 2 * margin_y, which leaves the 150 um clear gap above and below.
    c = gf.Component()
    core = c << metal_routing()
    c.add_ports(core.ports)
    frame = c << gf.components.die(
        size = (core.xsize + 2*street_width, core.ysize + 2*margin_y),
        street_width = street_width,
        die_name = die_name,
        text_size = text_size,
        text_location = "SW",
        text_layer = (66,0), # text layer
        bbox_layer = None,
    )
    frame.dmove((core.x - frame.x, core.y - frame.y))
    return c