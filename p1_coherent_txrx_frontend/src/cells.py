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