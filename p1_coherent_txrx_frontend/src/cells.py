import gdsfactory as gf

gf.gpdk.PDK.activate()


@gf.cell
def mzm_child(length: float = 2500) -> gf.Component:
    c = gf.Component()
    ref = c << gf.components.mzi_phase_shifter(
        length_x=length,
        delta_length=0,
        straight_x_top="straight_pn",
        straight_x_bot="straight_pn",
    )
    c.add_ports(ref.ports)
    return c

@gf.cell
def tw_electrode(
    length: float = 2500,
    signal_width: float = 20,
    gap: float = 5,
    ground_width: float = 50,
) -> gf.Component:
    c = gf.Component()
    ground_offset = signal_width / 2 + gap + ground_width / 2

    signal = gf.Section(
        width=signal_width, offset=0, layer="M3",
        port_names=("s_l", "s_r"),
        port_types=("electrical", "electrical"),
    )
    ground_top = gf.Section(
        width=ground_width, offset=-ground_offset, layer="M3",
        port_names=("g_t_l", "g_t_r"),
        port_types=("electrical", "electrical"),
    )
    ground_bot = gf.Section(
        width=ground_width, offset=+ground_offset, layer="M3",
        port_names=("g_b_l", "g_b_r"),
        port_types=("electrical", "electrical"),
    )

    xs = gf.CrossSection(sections=(signal, ground_top, ground_bot))
    ref = c << gf.components.straight(length=length, cross_section=xs)
    c.add_ports(ref.ports)

    return c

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



@gf.cell
def voa_mzi(length: float = 250) -> gf.Component:
    """Variable optical attenuator: a heater-tuned balanced MZI.

    A balanced MZI with a heater in one arm is how a silicon VOA is built,
    so this is a functional equivalent rather than a stand-in. delta_length
    is zero so the device is transparent when unbiased; any residual arm
    imbalance would attenuate at zero heater power.

    Four are used: two balancing the polarizations before the transmit
    combiner, two keeping the receive photodiodes out of saturation.
    """
    c = gf.Component()
    ref = c << gf.components.mzi_phase_shifter(
        length_x=length,
        delta_length=0,
    )
    c.add_ports(ref.ports)
    return c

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

@gf.cell
def optical_hybrid() -> gf.Component:
    """90-degree optical hybrid: one per polarization on the receive side.

    Thin wrapper around the generic PDK 4x4 MMI. All ports are already
    0.5 um, so no tapers are needed.

    Port names are kept functional rather than renamed to o1/o2/...
    They encode which input is the signal and which the local oscillator,
    and which outputs belong to the I and Q rails. Positional names would
    destroy that.

    Two facts about this cell govern how it is used downstream. The outputs
    run I, Q, Q, I from top to bottom, so the I pair is the outer two at
    7.5 um separation and the Q pair the inner two at 2.5 um. And the two
    inputs sit at non-mirrored taper positions (+3.75 and -1.25 um), so
    despite a 4x4 hybrid being reciprocal in principle, signal_in and LO_in
    are not interchangeable in this implementation.

    This substitutes a 4x4 MMI for the coupler-plus-crossing network shown
    in the reference design.
    """
    c = gf.Component()
    ref = c << gf.components.mmi_90degree_hybrid()
    c.add_ports(ref.ports)
    return c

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

@gf.cell
def monitor_tap(gap:float=0.5, length:float=30) -> gf.Component:
    c = gf.Component()
    coupler = c << gf.components.coupler(gap=gap, length=length)
    detector = c << gf.components.ge_detector_straight_si_contacts()

    detector.connect('o1', coupler.ports['o3'])

    c.add_port(name='o1', port=coupler.ports['o1'])
    c.add_port(name='o2', port=coupler.ports['o4'])
    # c.add_port(name='o4', port=coupler.ports['o2'])
    c.add_ports([p for p in detector.ports if p.port_type=="electrical"], prefix="tap_")
    return c

def monitor_tap1(gap:float=0.5, length:float=30, x_offset:float=50, y_offset:float=50) -> gf.Component:
    """The detector is placed 50 um above the optical axis rather than
    butt-coupled to the coupler's cross-over port, so its contacts clear
    the through waveguide and the DC fan-out has room at die level. The tap
    path is routed rather than butted, which adds a bend and some length."""
    c = gf.Component()
    coupler = c << gf.components.coupler(gap=gap, length=length)
    detector = c << gf.components.ge_detector_straight_si_contacts()

    detector.y = coupler.ports["o3"].center[1] + y_offset
    detector.x = coupler.xmax + x_offset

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

@gf.cell
def iq_modulator(arm_length:float = 2500, quad_length:float = 250, spacing:float = 100, clearance:float=100) -> gf.Component:
    # placement
    c = gf.Component()
    mzm1 = c << mzm_twe()
    mzm2 = c << mzm_twe()
    mzm1.x = mzm2.x
    mzm1.y = +spacing/2
    mzm2.y = -spacing/2
    heater = c << gf.components.straight_heater_metal(length=quad_length)
    heater.connect('o1', mzm2.ports['mzm_o2'])
    straight = c << gf.components.straight(length=quad_length)
    straight.connect('o1', mzm1.ports['mzm_o2'])
    splitter = c << gf.components.mmi1x2()
    splitter.y = (mzm1.y + mzm2.y)/2
    splitter.xmax = mzm1.xmin - clearance
    combiner = c << gf.components.mmi1x2()
    combiner.rotate(180)
    combiner.y = splitter.y
    combiner.xmin = heater.xmax + clearance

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
        ports2=[straight.ports['o2'], heater.ports['o2']],
        cross_section="strip",
        separation=10.0,
        sort_ports=True,
    )

    # Port definitions
    c.add_port(name = 'o1', port = splitter.ports['o1'])
    c.add_port(name = 'o2', port = combiner.ports['o1'])
    c.add_ports([p for p in mzm1.ports if p.port_type == "electrical"], prefix="I_")
    c.add_ports([p for p in mzm2.ports if p.port_type == "electrical"], prefix="Q_")
    c.add_ports([p for p in heater.ports if p.port_type == "electrical"], prefix="PS_")
    return c

@gf.cell
def tx_branch(arm_length:float = 2500, quad_length:float = 250, x_offset:float=50, y_offset:float=50) -> gf.Component:
    """One polarization branch of the transmitter.
    Chain: iq_modulator -> monitor_tap -> voa_mzi."""

    # Placement
    c = gf.Component()
    
    ref_iq = c << iq_modulator(arm_length=arm_length, quad_length=quad_length)
    ref_tap = c << monitor_tap1(x_offset=x_offset, y_offset=y_offset)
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

@gf.cell
def transmitter(y_clearance:float=500, x_clearance:float=100) -> gf.Component:
    """Dual-polarization transmit chain.

    Two tx_branch instances, rotated so that light travels east to west
    through the modulator array. A splitter at the far end divides the
    carrier between them; a PSR used in reverse rotates one branch from TE
    to TM and merges the two onto a single waveguide. """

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
    c.add_port(name = 'L', port=splitter_east.ports['o1'])
    c.add_port(name='T', port=pol.ports['o1'])
    c.add_ports([p for p in tx_b1.ports if p.port_type == "electrical"], prefix = "X_")
    c.add_ports([p for p in tx_b2.ports if p.port_type == "electrical"], prefix = "Y_")
    return c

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
    tap2.connect('o1', voa2.ports['o2'], mirror=True)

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
    c.add_ports([p for p in voa1.ports if p.port_type == "electrical"], prefix = "RX_VOA_1_")
    c.add_ports([p for p in voa2.ports if p.port_type == "electrical"], prefix = "RX_VOA_2_")
    c.add_ports([p for p in tap1.ports if p.port_type == "electrical"], prefix = "RX_1_")
    c.add_ports([p for p in tap2.ports if p.port_type == "electrical"], prefix = "RX_2_")
    return c

@gf.cell
def optical_assembly(v_offset:float=500) -> gf.Component:
    c = gf.Component()
    # Referencing
    tx = c << transmitter()
    rx = c << receiver()
    gc_array = c << gf.components.grating_coupler_array(n=20, rotation=-90, mirror_grating_coupler = True)
    strt_tx = c << gf.components.straight(100)
    strt_rx = c << gf.components.straight(tx.xsize - rx.xsize)
    splitter = c << gf.components.mmi1x2()
    gc_array.rotate(90)
    # Placement
    gc_array.xmin = c.xmin
    gc_array.y = c.y
    strt_tx.connect('o1', gc_array.ports['o15'])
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
