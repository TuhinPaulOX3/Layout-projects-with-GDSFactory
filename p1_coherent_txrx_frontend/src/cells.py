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