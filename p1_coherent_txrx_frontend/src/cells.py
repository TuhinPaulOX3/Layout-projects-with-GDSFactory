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
def hybrid() -> gf.Component:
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

@gf.cell
def iq_modulator(arm_length:float = 2500, quad_length:float = 250, spacing:float = 100, clearance:float=100) -> gf.Component:
    """Nested IQ modulator: two child MZMs in a parent interferometer."""
    # placement
    c = gf.Component()
    mzm1 = c << mzm_child(length = arm_length)
    mzm2 = c << mzm_child(length = arm_length)
    mzm1.x = mzm2.x
    mzm1.y = +spacing/2
    mzm2.y = -spacing/2
    heater = c << gf.components.straight_heater_metal(length=quad_length)
    heater.connect('o1', mzm2.ports['o2'])
    straight = c << gf.components.straight(length=quad_length)
    straight.connect('o1', mzm1.ports['o2'])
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
    ports2=[mzm1.ports['o1'], mzm2.ports['o1']],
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