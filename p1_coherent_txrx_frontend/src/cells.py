# Cell 0 Import the libraries, activate the PDK
import gdsfactory as gf
import inspect
import numpy as np
gf.gpdk.PDK.activate()
print("gdsfactory", gf.__version__)

# Cell 0 Function to inspect the elements
def inspect_component(name):
    f = getattr(gf.components, name)
    try:
    # 1. signature - every paramaeter and its default
        for p, v in inspect.signature(f).parameters.items():
            print(f"{p} = {v.default}")
    except Exception as e:
        print("signature unavailable:", e)

    # 2. what it actually builds at default
    c = f()
    print("size:", c.xsize, c.ysize)

    # 3. ports - names, positions, orientations, widths, types
    for p in c.ports:
        print(f"  {p.name:12s} ({p.center[0]:8.3f}, {p.center[1]:8.3f}) "
              f"{p.orientation:5.1f} w={p.width}  {p.port_type}" )

    # 4. layers - to see how many polygons on which layers
    for layer, polys in c.get_polygons().items():
        print("  layer", layer, "->", len(polys))


# Cell 1 MZM
@gf.cell
def mzm_child(length:float=2500)->gf.Component:
    c = gf.Component()
    ref = c << gf.components.mzi_phase_shifter(
        length_x = length,
        delta_length = 0,
        straight_x_top = "straight_pn",
        straight_x_bot = "straight_pn",
    )
    c.add_ports(ref.ports)
    return c


# Cell 2 Travelling Wave Electrode
@gf.cell
def tw_electrode(length:float = 2500, 
                 signal_width:float = 30,
                 gap:float = 30,
                 ground_width:float = 30
                )->gf.Component:
    c = gf.Component()
    ground_offset = signal_width/2 + gap + ground_width/2
    s0 = gf.Section(width=signal_width, offset=  0,              layer='M3', port_names=("s_l", "s_r"), port_types=("electrical", "electrical"))
    s1 = gf.Section(width=ground_width, offset=-ground_offset,   layer='M3', port_names=("g_t_l", "g_t_r"), port_types=("electrical", "electrical"))
    s2 = gf.Section(width=ground_width, offset=+ground_offset,   layer='M3', port_names=("g_b_l", "g_b_r"), port_types=("electrical", "electrical"))
    x = gf.CrossSection(sections=(s0, s1, s2))
    gsg = c << gf.components.straight(length=length, cross_section=x)
    c.add_ports(gsg.ports)
    #c.draw_ports()
    return c

# Cell 2.5 MZM + TWE
@gf.cell
def mzm_twe(arm_length:float=2500) -> gf.Component:
    c = gf.Component()
    mzm = c << mzm_child(length = arm_length)
    twe = c << tw_electrode(length = arm_length-20, signal_width = 43.25, gap = 2, ground_width= 10)
    rails = [p for p in mzm.ports if p.width > 100.0]
    twe.x = rails[0].center[0]
    twe.y = mzm.y

    c.add_ports(mzm.ports, prefix='mzm_')
    c.add_ports(twe.ports, prefix='twe_')
    return c

# Cell 3 Variable Optical Attenuator
@gf.cell
def voa_mzi(length_x:float=250, delta_length:float=0 )->gf.Component:
    c = gf.Component()
    voa = c << gf.components.mzi_phase_shifter(length_x = length_x, delta_length = delta_length)
    c.add_ports(voa.ports)
    return c

# Cell 4 Polarization Splitter Rotator
@gf.cell
def psr(taper_length:float=10)->gf.Component:
    c = gf.Component()

    psr = c << gf.components.polarization_splitter_rotator()
    taper1 = c << gf.components.taper(length=taper_length, width1=0.5, width2=0.54)
    taper2 = c << gf.components.taper(length=taper_length, width1=0.5, width2=0.54)
    taper3 = c << gf.components.taper(length=taper_length, width1=0.5, width2=0.54)

    taper1.connect(port='o2', other=psr.ports['o1'])
    taper2.connect(port='o2', other=psr.ports['o2'])
    taper3.connect(port='o2', other=psr.ports['o3'])

    c.add_port(name='o1', port=taper1.ports['o1'])
    c.add_port(name='o2', port=taper2.ports['o1'])
    c.add_port(name='o3', port=taper3.ports['o1'])

    return c

# Cell 5 Optical hybrid
@gf.cell
def optical_hybrid()->gf.Component:
    c = gf.Component()
    hybrid = c << gf.components.mmi_90degree_hybrid()
    c.add_ports(hybrid.ports)
    return c

# Cell 6 Balanced Pair
@gf.cell
def balanced_pair(spacing: float = 30) -> gf.Component:
    c = gf.Component()
    pd1 = c << gf.components.ge_detector_straight_si_contacts()
    pd2 = c << gf.components.ge_detector_straight_si_contacts()
    pd1.x = pd2.x
    pd1.y = +spacing/2
    pd2.y = -spacing/2

    c.add_ports(pd1.ports, prefix="pd1_")
    c.add_ports(pd2.ports, prefix="pd2_")
    return c

# Cell 7 Monitor Tap
@gf.cell
def monitor_tap(gap:float=0.5, length:float=30, x_offset:float=50, y_offset:float=50) -> gf.Component:
    c = gf.Component()
    coupler = c << gf.components.coupler(gap=gap, length=length)
    detector = c << gf.components.ge_detector_straight_si_contacts()

    detector.y = coupler.ports["o3"].center[1] + y_offset
    detector.x = coupler.x

    gf.routing.route_single(
    component=c,
    port1=coupler.ports['o3'],
    port2=detector.ports['o1'],
    cross_section="strip",
)

    c.add_port(name='o1', port=coupler.ports['o1'])
    c.add_port(name='o2', port=coupler.ports['o4'])
    # c.add_port(name='o4', port=coupler.ports['o2'])
    c.add_ports([p for p in detector.ports if p.port_type=="electrical"], prefix="tap_")
    return c

# Cell 8 IQ Modulator
@gf.cell
def iq_modulator(arm_length:float = 2500, quad_length:float = 250, spacing:float = 300, clearance:float=100) -> gf.Component:
    # placement
    c = gf.Component()
    mzm1 = c << mzm_twe()
    mzm2 = c << mzm_twe()
    mzm1.x = mzm2.x
    mzm1.y = +spacing/2
    mzm2.y = -spacing/2
    heater1 = c << gf.components.straight_heater_metal(length=quad_length)
    heater2 = c << gf.components.straight_heater_metal(length=quad_length)
    offset1 = c << gf.components.straight(length=quad_length + clearance)
    offset2 = c << gf.components.straight(length=quad_length + clearance)
    splitter = c << gf.components.mmi1x2()
    combiner = c << gf.components.mmi1x2()

    offset1.connect('o1', mzm1.ports['mzm_o2'])
    offset2.connect('o1', mzm2.ports['mzm_o2'])
    heater1.connect('o1', offset1.ports['o2'])
    heater2.connect('o1', offset2.ports['o2'])
    splitter.y = (mzm1.y + mzm2.y)/2
    splitter.xmax = mzm1.xmin - clearance
    combiner.rotate(180)
    combiner.y = splitter.y
    combiner.xmin = heater1.xmax + clearance

    # routing
    gf.routing.route_bundle(
    component=c,
    ports1=[splitter.ports['o2'], splitter.ports['o3']],
    ports2=[mzm1.ports['mzm_o1'], mzm2.ports['mzm_o1']],
    cross_section="strip",
    separation=10.0,
    sort_ports=True,
)

    gf.routing.route_bundle(
        component=c,
        ports1=[combiner.ports['o2'], combiner.ports['o3']],
        ports2=[heater1.ports['o2'], heater2.ports['o2']],
        cross_section="strip",
        separation=10.0,
        sort_ports=True,
    )

    # Port definitions
    c.add_port(name = 'o1', port = splitter.ports['o1'])
    c.add_port(name = 'o2', port = combiner.ports['o1'])
    c.add_ports([p for p in mzm1.ports if p.port_type == "electrical"], prefix="I_")
    c.add_ports([p for p in mzm2.ports if p.port_type == "electrical"], prefix="Q_")
    c.add_ports([p for p in heater1.ports if p.port_type == "electrical"], prefix="PS1_")
    c.add_ports([p for p in heater2.ports if p.port_type == "electrical"], prefix="PS2_")
    return c

# Cell 9 TX Branch 
@gf.cell
def tx_branch(arm_length:float = 2500) -> gf.Component:
    # Placement
    c = gf.Component()
    
    ref_iq = c << iq_modulator(arm_length=arm_length)
    ref_tap = c << monitor_tap()
    ref_voa = c << voa_mzi()
    straight = c << gf.components.straight(length=100)

    # Chaining
    ref_tap.connect('o1', ref_iq.ports['o2'])
    straight.connect('o1', ref_tap.ports['o2'])
    ref_voa.connect('o1', straight.ports['o2'])

    # Defining ports
    c.add_port(name='o1', port=ref_iq.ports['o1'])
    c.add_port(name='o2', port=ref_voa.ports['o2'])
    c.add_ports([p for p in ref_iq.ports if p.port_type == "electrical"], prefix = "MOD_")
    c.add_ports([p for p in ref_voa.ports if p.port_type == "electrical"], prefix= "VOA_")
    c.add_ports([p for p in ref_tap.ports if p.port_type == "electrical"])
    return c

# Cell 10 Transmitter
@gf.cell
def transmitter(y_clearance:float=600, x_clearance:float=100) -> gf.Component:
    # placement
    c = gf.Component()
    tx_b1 = c << tx_branch()
    tx_b2 = c << tx_branch()
    tx_b1.rotate(180)
    tx_b2.rotate(180)
    tx_b1.x = tx_b2.x
    tx_b1.y = +y_clearance/2
    tx_b2.y = -y_clearance/2

    splitter_east = c << gf.components.mmi1x2()
    splitter_east.rotate(180)
    splitter_east.y = tx_b1.y/2 + tx_b2.y/2
    splitter_east.xmin = tx_b1.xmax + x_clearance

    pol = c << psr()
    pol.x = tx_b1.xmin - 2*x_clearance
    pol.y = splitter_east.y

    # routing
    gf.routing.route_bundle(
        component=c,
        ports1=[splitter_east.ports['o2'], splitter_east.ports['o3']],
        ports2=[tx_b1.ports['o1'], tx_b2.ports['o1']],
        cross_section="strip",
        separation=10.0,
        sort_ports=True,
    )
    
    gf.routing.route_bundle(
        component=c,
        ports1=[pol.ports['o2'], pol.ports['o3']],
        ports2=[tx_b1.ports['o2'], tx_b2.ports['o2']],
        cross_section="strip",
        separation=10.0,
        sort_ports=True,
        )

    # port_definition
    c.add_port(name = 'S', port=splitter_east.ports['o1'])
    c.add_port(name='T', port=pol.ports['o1'])
    c.add_ports([p for p in tx_b1.ports if p.port_type == "electrical"], prefix = "X_")
    c.add_ports([p for p in tx_b2.ports if p.port_type == "electrical"], prefix = "Y_")
    return c

# Cell 11 Receiver
@gf.cell
def receiver(y_spacing:float=200, x_spacing:float=200) -> gf.Component:
    # Create the canvas
    c = gf.Component()
    # Referencing
    pol = c << psr()
    voa1 = c << voa_mzi()
    voa2 = c << voa_mzi()
    hybrid1 = c << optical_hybrid()
    hybrid2 = c << optical_hybrid()
    balanced_pd1 = c << balanced_pair(spacing=200)
    balanced_pd2 = c << balanced_pair(spacing=100)
    balanced_pd3 = c << balanced_pair(spacing=200)
    balanced_pd4 = c << balanced_pair(spacing=100)
    lo_splitter = c << gf.components.mmi1x2()
    tap1 = c << monitor_tap()
    tap2 = c << monitor_tap()
    cross = c << gf.components.crossing()
    strt1 = c << gf.components.straight(length=50)
    strt2 = c << gf.components.straight(length=50)

    # Placement
    voa1.x = voa2.x
    voa1.y = + y_spacing/2
    voa2.y = - y_spacing/2

    pol.y = (voa1.y + voa2.y)/2
    pol.xmax = voa1.xmin - x_spacing

    hybrid2.mirror(p1=(0, 0), p2=(1, 0))
    hybrid1.x = hybrid2.x
    hybrid1.y = + y_spacing
    hybrid2.y = - y_spacing
    hybrid1.xmin = voa1.xmax + 2*x_spacing
    hybrid2.xmin = voa2.xmax + 2*x_spacing 

    balanced_pd1.xmin = hybrid1.xmax + 1.5*x_spacing
    balanced_pd2.xmin = hybrid1.xmax + 1.5*x_spacing
    balanced_pd3.xmin = hybrid1.xmax + 1.5*x_spacing
    balanced_pd4.xmin = hybrid1.xmax + 1.5*x_spacing

    balanced_pd1.y = hybrid1.y
    balanced_pd2.y = hybrid1.y 
    balanced_pd3.y = hybrid2.y 
    balanced_pd4.y = hybrid2.y 

    lo_splitter.x = (voa1.ports['o2'].center[0] + hybrid1.ports['LO_in'].center[0])/2 
    lo_splitter.movex(50)
    lo_splitter.y = (hybrid1.ports['LO_in'].center[1] + hybrid2.ports['LO_in'].center[1])/2

    tap1.connect('o1', voa1.ports['o2'])
    tap2.connect('o1', voa2.ports['o2'], mirror=True) # makes the lower path's tap geometry match the upper path's

    strt1.connect('o1', tap1.ports['o2'])
    strt2.connect('o1', tap2.ports['o2'])

    dy = cross.ports['o1'].center[1] - hybrid2.ports['signal_in'].center[1]
    cross.movey(dy)
    cross.x = (tap1.xmax + hybrid1.xmin)/2 - 50
    
    # Routing
    # Polarization splitter rotator -> VOA
    gf.routing.route_bundle(
        component=c,
        ports1=[pol.ports['o2'], pol.ports['o3']],
        ports2=[voa1.ports['o1'], voa2.ports['o1']],
        cross_section="strip",
        separation=10.0,
        sort_ports=True,
        )
    # VOA -> tap -> straight -> crossing 
    gf.routing.route_bundle(
        component=c,
        ports1=[strt1.ports['o2']],
        ports2=[cross.ports['o1']],
        cross_section="strip",
        separation=10.0,
        sort_ports=True,
                )
    # Crossing -> hybrid
    gf.routing.route_bundle(
        component=c,
        ports1=[cross.ports['o3']],
        ports2=[hybrid1.ports['signal_in']],
        cross_section="strip",
        separation=10.0,
        sort_ports=True,
                    )
    # VOA -> tap -> straight -> Optical hybrid
    gf.routing.route_bundle(
        component=c,
        ports1=[strt2.ports['o2']],
        ports2=[hybrid2.ports['signal_in']],
        cross_section="strip",
        separation=10.0,
        sort_ports=True,
            )

    # LO_splitter -> Optical hybrid
    gf.routing.route_bundle(
        component=c,
        ports1=[lo_splitter.ports['o2'], lo_splitter.ports['o3']],
        ports2=[hybrid1.ports['LO_in'], hybrid2.ports['LO_in']],
        cross_section="strip",
        separation=10.0,
        sort_ports=True,
                )

    # hybrids -> balanced_pds
    gf.routing.route_bundle(
        component=c,
        ports1=[hybrid1.ports['I_out1'], hybrid1.ports['Q_out1'], hybrid1.ports['Q_out2'], hybrid1.ports['I_out2']],
        ports2=[balanced_pd1.ports['pd1_o1'], balanced_pd2.ports['pd1_o1'], balanced_pd2.ports['pd2_o1'], balanced_pd1.ports['pd2_o1']],
        cross_section="strip",
        separation=10.0,
        sort_ports=False,)
                

    gf.routing.route_bundle(
        component=c,
        ports1=[hybrid2.ports['I_out2'], hybrid2.ports['Q_out2'], hybrid2.ports['Q_out1'], hybrid2.ports['I_out1']],
        ports2=[balanced_pd3.ports['pd1_o1'], balanced_pd4.ports['pd1_o1'], balanced_pd4.ports['pd2_o1'], balanced_pd3.ports['pd2_o1']],
        cross_section="strip",
        separation=10.0,
        sort_ports=False,)
                

    # port_definition
    c.add_port(name = 'L', port=lo_splitter.ports['o1'])
    c.add_port(name='R', port=pol.ports['o1'])
    c.add_ports(cross.ports, prefix="Cross_")
    c.add_ports([p for p in balanced_pd1.ports if p.port_type == "electrical"], prefix = "Pair1_")
    c.add_ports([p for p in balanced_pd2.ports if p.port_type == "electrical"], prefix = "Pair2_")
    c.add_ports([p for p in balanced_pd3.ports if p.port_type == "electrical"], prefix = "Pair3_")
    c.add_ports([p for p in balanced_pd4.ports if p.port_type == "electrical"], prefix = "Pair4_")
    c.add_ports([p for p in voa1.ports if p.port_type == "electrical"], prefix = "VOA_1_")
    c.add_ports([p for p in voa2.ports if p.port_type == "electrical"], prefix = "VOA_2_")
    c.add_ports([p for p in tap1.ports if p.port_type == "electrical"], prefix = "1_")
    c.add_ports([p for p in tap2.ports if p.port_type == "electrical"], prefix = "2_")
    return c

# Cell 12 Optical Assembly
@gf.cell
def optical_assembly(v_offset:float=500) -> gf.Component:
    c = gf.Component()
    # Referencing
    tx = c << transmitter()
    rx = c << receiver()
    gc_array = c << gf.components.grating_coupler_array(n=20, rotation=-90, mirror_grating_coupler = True)
    strt_tx = c << gf.components.straight(100)
    strt_rx = c << gf.components.straight(length = tx.xsize - rx.xsize)
    splitter = c << gf.components.mmi1x2()
    gc_array.rotate(90)
    # Placement
    gc_array.xmin = c.xmin
    gc_array.y = c.y
    strt_tx.connect('o1', gc_array.ports['o14'])
    tx.connect('T', strt_tx.ports['o2'])
    strt_rx.connect('o1', gc_array.ports['o3'])
    rx.connect('R', strt_rx.ports['o2'])
    splitter.connect('o1', gc_array.ports['o9'])
    # Routing
    gf.routing.route_bundle(
        component=c,
        ports1=[splitter.ports['o2']],
        ports2=[tx.ports['S']],
        cross_section="strip",
        separation=10.0,
        sort_ports=False,)

    gf.routing.route_bundle(
        component=c,
        ports1=[splitter.ports['o3']],
        ports2=[rx.ports['Cross_o2']],
        cross_section="strip",
        separation=10.0,
        sort_ports=False,)

    gf.routing.route_bundle(
        component=c,
        ports1=[rx.ports['Cross_o4']],
        ports2=[rx.ports['L']],
        cross_section="strip",
        separation=10.0,
        sort_ports=False,)
    # Exposing ports
    c.add_ports(gc_array.ports)
    c.add_ports(tx.ports, prefix='TX_')
    c.add_ports(rx.ports, prefix='RX_')
    return c

# Cell 13_1 DC Pad
@gf.cell
def pad_north(span:float = 1000, pitch:float=100, pad_size:float=80) -> gf.Component:
    c = gf.Component()
    n = int(np.ceil(span/pitch))
    for i in range(n):
        pad_n = c << gf.components.pad(size=(pad_size, pad_size))
        pad_n.x = i*pitch
        pad_n.y = 0
        c.add_port(name=f"N{i}", port=pad_n.ports["e4"]) # points downward
    return c

@gf.cell
def pad_south(span:float = 1000, pitch:float=100, pad_size:float=80) -> gf.Component:
    c = gf.Component()
    n = int(np.ceil(span/pitch))
    for i in range(n):
        pad_s = c << gf.components.pad(size=(pad_size, pad_size))
        pad_s.x = i*pitch
        pad_s.y = 0
        c.add_port(name=f"S{i}", port=pad_s.ports["e2"]) # points upward
    return c

@gf.cell
def pad_east(span:float = 500, pitch:float=100, pad_size:float=80) -> gf.Component:
    c = gf.Component()
    n = int(np.ceil(span/pitch)) + 2 # The additional 2 is for making the pad array span full height
    for i in range(n):
        pad_e = c << gf.components.pad(size=(pad_size, pad_size))
        pad_e.y = i*pitch
        pad_e.x = 0
        c.add_port(name=f"E{i}", port=pad_e.ports["e1"]) # point left
    return c

# Cell 13_2 RF Pad
@gf.cell
def gsg_triplet(pitch:float=100, pad_size:float=80, facing: str = "west") -> gf.Component:
    c = gf.Component()
    names = ["g_b", "s", "g_t"]
    if facing == "west":
        for i in range(3):
            p1 = c << gf.components.pad(size=(pad_size, pad_size))
            p1.y = i*pitch
            c.add_port(name = names[i], port = p1.ports['e1'])
    elif facing == "east":
        for i in range(3):
            p2 = c << gf.components.pad(size=(pad_size, pad_size))
            p2.y = i*pitch
            c.add_port(name = names[i], port = p2.ports['e3'])
    return c

# Cell 13_3 Electrical Pad Placement
@gf.cell
def pad_frame_placement(margin:float=100) -> gf.Component:
    c = gf.Component()
    oa = c << optical_assembly()
    n =  c << pad_north(span=oa.xsize)
    s =  c << pad_south(span=oa.xsize)
    e =  c << pad_east(span=oa.ysize)
    gsg_w1 = c << gsg_triplet(facing = "west")
    gsg_w2 = c << gsg_triplet(facing = "west")
    gsg_w3 = c << gsg_triplet(facing = "west")
    gsg_w4 = c << gsg_triplet(facing = "west")
    gsg_e1 = c << gsg_triplet(facing = "east")
    gsg_e2 = c << gsg_triplet(facing = "east")
    gsg_e3 = c << gsg_triplet(facing = "east")
    gsg_e4 = c << gsg_triplet(facing = "east")

    n.xmin = oa.xmin + margin
    n.ymin = oa.ymax + margin

    s.xmin = oa.xmin + margin
    s.ymax = oa.ymin - margin

    e.y = oa.y
    e.xmin = oa.xmax + 3*margin

    gsg_w1.y = oa.ports["TX_X_MOD_Q_twe_s_l"].center[1]
    gsg_w1.x = oa.ports["TX_X_MOD_Q_twe_s_l"].center[0] + margin

    gsg_w2.y = oa.ports["TX_X_MOD_I_twe_s_l"].center[1]
    gsg_w2.x = oa.ports["TX_X_MOD_I_twe_s_l"].center[0] + margin

    gsg_w3.y = oa.ports["TX_Y_MOD_Q_twe_s_l"].center[1]
    gsg_w3.x = oa.ports["TX_Y_MOD_Q_twe_s_l"].center[0] + margin

    gsg_w4.y = oa.ports["TX_Y_MOD_I_twe_s_l"].center[1]
    gsg_w4.x = oa.ports["TX_Y_MOD_I_twe_s_l"].center[0] + margin

    gsg_e1.y = oa.ports["TX_X_MOD_Q_twe_s_r"].center[1]
    gsg_e1.x = oa.ports["TX_X_MOD_Q_twe_s_r"].center[0] - margin
    
    gsg_e2.y = oa.ports["TX_X_MOD_I_twe_s_r"].center[1]
    gsg_e2.x = oa.ports["TX_X_MOD_I_twe_s_r"].center[0] - margin
    
    gsg_e3.y = oa.ports["TX_Y_MOD_Q_twe_s_r"].center[1]
    gsg_e3.x = oa.ports["TX_Y_MOD_Q_twe_s_r"].center[0] - margin
    
    gsg_e4.y = oa.ports["TX_Y_MOD_I_twe_s_r"].center[1]
    gsg_e4.x = oa.ports["TX_Y_MOD_I_twe_s_r"].center[0] - margin

    c.add_ports(oa.ports)
    c.add_ports(n.ports)
    c.add_ports(s.ports)
    c.add_ports(e.ports)

    triplets_w = [gsg_w1, gsg_w2, gsg_w3, gsg_w4]
    triplets_e = [gsg_e1, gsg_e2, gsg_e3, gsg_e4]

    for i,t in enumerate(triplets_w, start=1):
        c.add_ports(t.ports, prefix=f"RFW{i}_")

    for i,t in enumerate(triplets_e, start=1):
        c.add_ports(t.ports, prefix=f"RFE{i}_")

    return c

# Cell 14 Electrical Routing
@gf.cell
def metal_routing() -> gf.Component:
    c = gf.Component()
    ref = c << pad_frame_placement()


    # Making the RF routings
    gf.routing.route_bundle_electrical(
        component = c,
        ports1 = [ref.ports["RFW1_g_b"], ref.ports["RFW1_s"], ref.ports["RFW1_g_t"]],
        ports2 = [ref.ports["TX_X_MOD_Q_twe_g_t_l"], ref.ports["TX_X_MOD_Q_twe_s_l"], ref.ports["TX_X_MOD_Q_twe_g_b_l"] ],
        cross_section = "metal_routing",
        separation = 10.0,
        bend = "wire_corner",
        sort_ports = False,

    )
    gf.routing.route_bundle_electrical(
        component = c,
        ports1 = [ref.ports["RFW2_g_b"], ref.ports["RFW2_s"], ref.ports["RFW2_g_t"]],
        ports2 = [ref.ports["TX_X_MOD_I_twe_g_b_l"], ref.ports["TX_X_MOD_I_twe_s_l"], ref.ports["TX_X_MOD_I_twe_g_t_l"] ],
        cross_section = "metal_routing",
        separation = 10.0,
        bend = "wire_corner",
        sort_ports = True,

    )
    gf.routing.route_bundle_electrical(
        component = c,
        ports1 = [ref.ports["RFW3_g_b"], ref.ports["RFW3_s"], ref.ports["RFW3_g_t"]],
        ports2 = [ref.ports["TX_Y_MOD_Q_twe_g_b_l"], ref.ports["TX_Y_MOD_Q_twe_s_l"], ref.ports["TX_Y_MOD_Q_twe_g_t_l"] ],
        cross_section = "metal_routing",
        separation = 10.0,
        bend = "wire_corner",
        sort_ports = True,

    )
    gf.routing.route_bundle_electrical(
        component = c,
        ports1 = [ref.ports["RFW4_g_b"], ref.ports["RFW4_s"], ref.ports["RFW4_g_t"]],
        ports2 = [ref.ports["TX_Y_MOD_I_twe_g_b_l"], ref.ports["TX_Y_MOD_I_twe_s_l"], ref.ports["TX_Y_MOD_I_twe_g_t_l"] ],
        cross_section = "metal_routing",
        separation = 10.0,
        bend = "wire_corner",
        sort_ports = True,

    )
    gf.routing.route_bundle_electrical(
        component = c,
        ports1 = [ref.ports["RFE1_g_b"], ref.ports["RFE1_s"], ref.ports["RFE1_g_t"]],
        ports2 = [ref.ports["TX_X_MOD_Q_twe_g_b_r"], ref.ports["TX_X_MOD_Q_twe_s_r"], ref.ports["TX_X_MOD_Q_twe_g_t_r"] ],
        cross_section = "metal_routing",
        separation = 10.0,
        bend = "wire_corner",
        sort_ports = True,

    )
    gf.routing.route_bundle_electrical(
        component = c,
        ports1 = [ref.ports["RFE2_g_b"], ref.ports["RFE2_s"], ref.ports["RFE2_g_t"]],
        ports2 = [ref.ports["TX_X_MOD_I_twe_g_b_r"], ref.ports["TX_X_MOD_I_twe_s_r"], ref.ports["TX_X_MOD_I_twe_g_t_r"] ],
        cross_section = "metal_routing",
        separation = 10.0,
        bend = "wire_corner",
        sort_ports = True,

    )
    gf.routing.route_bundle_electrical(
        component = c,
        ports1 = [ref.ports["RFE3_g_b"], ref.ports["RFE3_s"], ref.ports["RFE3_g_t"]],
        ports2 = [ref.ports["TX_Y_MOD_Q_twe_g_b_r"], ref.ports["TX_Y_MOD_Q_twe_s_r"], ref.ports["TX_Y_MOD_Q_twe_g_t_r"] ],
        cross_section = "metal_routing",
        separation = 10.0,
        bend = "wire_corner",
        sort_ports = True,

    )
    gf.routing.route_bundle_electrical(
        component = c,
        ports1 = [ref.ports["RFE4_g_b"], ref.ports["RFE4_s"], ref.ports["RFE4_g_t"]],
        ports2 = [ref.ports["TX_Y_MOD_I_twe_g_b_r"], ref.ports["TX_Y_MOD_I_twe_s_r"], ref.ports["TX_Y_MOD_I_twe_g_t_r"] ],
        cross_section = "metal_routing",
        separation = 10.0,
        bend = "wire_corner",
        sort_ports = True,

    )

    # Connecting the detector arrays to the east side pads
    gf.routing.route_bundle_electrical(
        component = c,
        ports1 = [ref.ports["RX_Pair1_pd1_top"], 
                ref.ports["RX_Pair1_pd1_bot"], 
                ref.ports["RX_Pair2_pd1_top"], 
                ref.ports["RX_Pair2_pd1_bot"],
                ref.ports["RX_Pair2_pd2_top"], 
                ref.ports["RX_Pair2_pd2_bot"], 
                ref.ports["RX_Pair1_pd2_top"], 
                ref.ports["RX_Pair1_pd2_bot"],
                ref.ports["RX_Pair3_pd1_top"], 
                ref.ports["RX_Pair3_pd1_bot"], 
                ref.ports["RX_Pair4_pd1_top"], 
                ref.ports["RX_Pair4_pd1_bot"],
                ref.ports["RX_Pair4_pd2_top"], 
                ref.ports["RX_Pair4_pd2_bot"], 
                ref.ports["RX_Pair3_pd2_top"], 
                ref.ports["RX_Pair3_pd2_bot"]],
        ports2 = [ref.ports["E20"], 
              ref.ports["E19"], 
              ref.ports["E18"], 
              ref.ports["E17"], 
              ref.ports["E16"], 
              ref.ports["E15"], 
              ref.ports["E14"], 
              ref.ports["E13"],
              ref.ports["E12"],
              ref.ports["E11"],
              ref.ports["E10"],
              ref.ports["E9"], 
              ref.ports["E8"], 
              ref.ports["E7"], 
              ref.ports["E6"], 
              ref.ports["E5"]],
        cross_section = "metal_routing",
        separation = 10.0,
        bend = "wire_corner",
        sort_ports = False,

)
    

    # PS1_Y_sig
    gf.routing.route_single(
    component=c,
    port1=ref.ports["TX_Y_MOD_PS1_l_e4"],
    port2=ref.ports["N17"],
    steps=[
        {"dy": 10},
        {"x": -2550},
        {"y": 1200},
        {"x": ref.ports["N17"].center[0]},
    ],
    cross_section="metal_routing",
    bend="wire_corner",
)
    # PS2_Y_sig
    gf.routing.route_single(
        component=c,
        port1=ref.ports["TX_Y_MOD_PS2_l_e4"],
        port2=ref.ports["N16"],
        steps=[
            {"dy": 10},
            {"x": -2570},
            {"y": 1220},
            {"x": ref.ports["N16"].center[0]},
        ],
        cross_section="metal_routing",
        bend="wire_corner",
    )
    # PS1_X_sig
    gf.routing.route_single(
            component=c,
            port1=ref.ports["TX_X_MOD_PS1_l_e4"],
            port2=ref.ports["N15"],
            steps=[
                {"dy": 10},
                {"x": -2590},
                {"y": 1240},
                {"x": ref.ports["N15"].center[0]},
            ],
            cross_section="metal_routing",
            bend="wire_corner",
        )
    # PS2_X_sig
    gf.routing.route_single(
                component=c,
                port1=ref.ports["TX_X_MOD_PS2_l_e4"],
                port2=ref.ports["N14"],
                steps=[
                    {"dy": 10},
                    {"x": -2610},
                    {"y": 1260},
                    {"x": ref.ports["N14"].center[0]},
                ],
                cross_section="metal_routing",
                bend="wire_corner",
            )
    # PS2_X_gnd
    gf.routing.route_single(
                    component=c,
                    port1=ref.ports["TX_X_MOD_PS2_r_e4"],
                    port2=ref.ports["N12"],
                    steps=[
                        {"y": 1090},
                        {"x": ref.ports["N12"].center[0]},
                    ],
                    cross_section="metal_routing",
                    bend="wire_corner",
                )
    # PS1_X_gnd
    gf.routing.route_single(
                    component=c,
                    port1=ref.ports["TX_X_MOD_PS1_r_e3"],
                    port2=ref.ports["N11"],
                    steps=[
                        {"dx":-10},
                        {"y": 1110},
                        {"x": ref.ports["N11"].center[0]},
                    ],
                    cross_section="metal_routing",
                    bend="wire_corner",
                )
    # PS2_Y_gnd
    gf.routing.route_single(
                    component=c,
                    port1=ref.ports["TX_Y_MOD_PS2_r_e3"],
                    port2=ref.ports["N10"],
                    steps=[
                        {"dx": -30},
                        {"y": 1130},
                        {"x": ref.ports["N10"].center[0]},
                    ],
                    cross_section="metal_routing",
                    bend="wire_corner",
                    )
    # PS1_Y_gnd
    gf.routing.route_single(
        component=c,
        port1=ref.ports["TX_Y_MOD_PS1_r_e3"],
        port2=ref.ports["N9"],
        steps=[
            {"dx": -50},
            {"y": 1150},
            {"x": ref.ports["N9"].center[0]},
                    ],
        cross_section="metal_routing",
        bend="wire_corner",
                )


    # TX_X_TAP_bot
    gf.routing.route_single(
        component=c,
        port1=ref.ports["TX_X_tap_bot"],
        port2=ref.ports["N8"],
        steps=[
                {"dx": -10},
                {"y": 1190},
                {"x": ref.ports["N8"].center[0]},
                        ],
        cross_section="metal_routing",
        bend="wire_corner",
                    )
    # TX_X_TAP_top
    gf.routing.route_single(
        component=c,
        port1=ref.ports["TX_X_tap_top"],
        port2=ref.ports["N7"],
        steps=[
                {"dx": -30},
                {"y": 1210},
                {"x": ref.ports["N7"].center[0]},
                        ],
        cross_section="metal_routing",
        bend="wire_corner",
                        )
    # TX_Y_TAP_bot
    gf.routing.route_single(
        component=c,
        port1=ref.ports["TX_Y_tap_bot"],
        port2=ref.ports["N6"],
        steps=[
                {"dx": -50},
                {"y": 1190},
                {"x": ref.ports["N6"].center[0]},
                        ],
        cross_section="metal_routing",
        bend="wire_corner",
                        )
    # TX_Y_TAP_top
    gf.routing.route_single(
        component=c,
        port1=ref.ports["TX_Y_tap_top"],
        port2=ref.ports["N5"],
        steps=[
                {"dx": -70},
                {"y": 1170},
                {"x": ref.ports["N5"].center[0]},
                            ],
        cross_section="metal_routing",
        bend="wire_corner",
                            )

    # TX_Y_VOA_e1
    gf.routing.route_single(
        component=c,
        port1=ref.ports["TX_Y_VOA_e1"],
        port2=ref.ports["N4"],
        steps=[
                {"dx": 30},
                {"y": 1150},
                {"x": ref.ports["N4"].center[0]},
                            ],
        cross_section="metal_routing",
        bend="wire_corner",)

    # TX_Y_VOA_e1
    gf.routing.route_single(
        component=c,
        port1=ref.ports["TX_X_VOA_e7"],
        port2=ref.ports["N2"],
        steps=[
        #        {"dx": 10},
                {"y": 1110},
                {"x": ref.ports["N2"].center[0]},
                            ],
        cross_section="metal_routing",
        bend="wire_corner",)


    # TX_Y_VOA_e1
    gf.routing.route_single(
        component=c,
        port1=ref.ports["TX_Y_VOA_e5"],
        port2=ref.ports["N1"],
        steps=[
                {"dx": -20},
                {"y": 1090},
                {"x": ref.ports["N1"].center[0]},
                                ],
        cross_section="metal_routing",
        bend="wire_corner",)
    
    # TX_Y_VOA_e1
    gf.routing.route_single(
        component=c,
        port1=ref.ports["TX_X_VOA_e1"],
        port2=ref.ports["N3"],
        steps=[
                {"dx": 10},
                {"y": 1130},
                {"x": ref.ports["N3"].center[0]},
                                ],
        cross_section="metal_routing",
        bend="wire_corner",)

 #--------------------------------- Receiver -------------------------------------------------------- #
    # RX_X_TAP_bot
    gf.routing.route_single(
        component=c,
        port1=ref.ports["RX_1_tap_bot"],
        port2=ref.ports["S35"],
        steps=[
                {"dx": +10},
                {"dy": -200},
                {"x": ref.ports["S35"].center[0]}
                            ],
        cross_section="metal_routing",
        bend="wire_corner",
                        )
    # TX_X_TAP_top
    gf.routing.route_single(
        component=c,
        port1=ref.ports["RX_1_tap_top"],
        port2=ref.ports["S36"],
        steps=[
                 {"dx": +30},
                 {"dy": -180},
                 {"x": ref.ports["S36"].center[0]}
                            ],
        cross_section="metal_routing",
        bend="wire_corner",
                            )
    # RX_Y_TAP_bot
    gf.routing.route_single(
        component=c,
        port1=ref.ports["RX_2_tap_bot"],
        port2=ref.ports["S34"],
        steps=[
                {"dx": +30},
                {"dy": -180},
                {"x": ref.ports["S34"].center[0]},
                            ],
        cross_section="metal_routing",
        bend="wire_corner",
                            )
    # RX_Y_TAP_top
    gf.routing.route_single(
        component=c,
        port1=ref.ports["RX_2_tap_top"],
        port2=ref.ports["S33"],
        steps=[
                {"dx": +10},
                {"dy": -200},
                {"x": ref.ports["S33"].center[0]},
                                ],
        cross_section="metal_routing",
        bend="wire_corner",
                                )
    
    # RX_Y_VOA_e1
    gf.routing.route_single(
        component=c,
        port1=ref.ports["RX_VOA_1_e3"],
        port2=ref.ports["S28"],
        steps=[
                {"dy": 20},
                {"x": ref.ports["S28"].center[0]},
                                ],
        cross_section="metal_routing",
        bend="wire_corner",)
    
    # RX_Y_VOA_e1
    gf.routing.route_single(
        component=c,
        port1=ref.ports["RX_VOA_1_e4"],
        port2=ref.ports["S27"],
        steps=[
            #   {"dx": 10},
                {"dy": 40},
                {"x": ref.ports["S27"].center[0]},
                                ],
        cross_section="metal_routing",
        bend="wire_corner",)
    
    
    # RX_Y_VOA_e1
    gf.routing.route_single(
        component=c,
        port1=ref.ports["RX_VOA_2_e8"],
        port2=ref.ports["S30"],
        steps=[
            #    {"dx": -20},
                {"y": -1250},
                {"x": ref.ports["S30"].center[0]},
                                    ],
        cross_section="metal_routing",
        bend="wire_corner",)
        
    # RX_Y_VOA_e1
    gf.routing.route_single(
        component=c,
        port1=ref.ports["RX_VOA_2_e7"],
        port2=ref.ports["S31"],
        steps=[
            #    {"dx": 10},
                {"y": -1230},
                {"x": ref.ports["S31"].center[0]},
                                    ],
            cross_section="metal_routing",
            bend="wire_corner",)

    c.add_ports(ref.ports)
    return c

# Cell 15 Die frame 
@gf.cell
def die_frame(margin: float = 200) -> gf.Component:
    c = gf.Component()
    core = c << metal_routing()
    
    frame = c << gf.components.die(
        size=(core.xsize + 2*margin, core.ysize + 2*margin),
        street_width=100,
        die_name="P1_DPIQ",
        text_size = 50.0,
    )
    frame.x = core.x
    frame.y = core.y
    
    c.add_ports(core.ports)
    return c

