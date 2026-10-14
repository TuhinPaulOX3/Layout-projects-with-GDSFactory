"""Cell library for the 8x8 PILOSS switch. Single source of the geometry."""
import gdsfactory as gf
gf.gpdk.PDK.activate()

# Cell 1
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