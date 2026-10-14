"""Cell library for the 8x8 PILOSS switch. Single source of the geometry."""
import gdsfactory as gf
gf.gpdk.PDK.activate()

# Cell 1 (Switch Element)
@gf.cell
def switch_element(length_x: float = 200.0, 
                   coupler_gap: float = 0.236, 
                   coupler_length: float = 20.0) -> gf.Component:

    dc = gf.partial(gf.components.coupler, gap=coupler_gap, length=coupler_length)
    mzi2x2 = gf.components.mzi2x2_2x2_phase_shifter(delta_length=0.0,
                                                 length_x=length_x,
                                                 splitter=dc,
                                                 combiner=dc)
    c = gf.Component() 
    mzi = c << mzi2x2

    c.add_ports(mzi.ports)
    return c


# Cell 2 (Crossing)
@gf.cell
def crossing_cell(port_spacing: float = 40.0) -> gf.Component:
    c = gf.Component()
    cross = c << gf.components.crossing45(port_spacing=port_spacing)

    c.add_ports(cross.ports)
    return c


# Cell 3 (Unit cell)
@gf.cell
def unit_cell() -> gf.Component:
    c = gf.Component()
    cross = c << crossing_cell()
    switch1 = c << switch_element()
    switch2 = c << switch_element()
    switch1.xmin = 0
    switch1.y = -50
    switch2.xmin = 0
    switch2.y = +50
    cross.xmin = switch1.xmax + 100/2
    cross.y = (switch1.ports["o3"].center[1] + switch2.ports["o4"].center[1])/2

    gf.routing.route_single(
    component=c,
    port1=switch1.ports["o3"],
    port2=cross.ports["o2"],
    cross_section="strip",
)   

    gf.routing.route_single(
    component=c,
    port1=switch2.ports["o4"],
    port2=cross.ports["o4"],
    cross_section="strip",
    )

    c.add_port(name="l_o1", port=switch1.ports["o1"])
    c.add_port(name="l_o2", port=switch1.ports["o2"])
    c.add_port(name="l_o4", port=switch1.ports["o4"])
    c.add_port(name="u_o1", port=switch2.ports["o1"])
    c.add_port(name="u_o2", port=switch2.ports["o2"])
    c.add_port(name="u_o3", port=switch2.ports["o3"])
    c.add_port(name="c_o1", port=cross.ports["o1"])
    c.add_port(name="c_o3", port=cross.ports["o3"])
    c.add_ports([p for p in switch1.ports if p.port_type == "electrical"], prefix="l_")
    c.add_ports([p for p in switch2.ports if p.port_type == "electrical"], prefix="u_")
    return c
