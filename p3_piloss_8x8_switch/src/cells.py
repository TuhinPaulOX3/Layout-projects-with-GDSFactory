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


# Cell 3 (Column cell)
@gf.cell
def column() -> gf.Component:
    c = gf.Component()
    switches = []
    crossings = []
    for i in range(8):
        s = c << switch_element()
        s.xmin = 0
        s.y = i*100
        switches.append(s)

    for j in range(7):
        cr = c << crossing_cell()
        cr.xmin = switches[0].xmax + 50
        cr.y = (switches[j].ports["o3"].center[1] + switches[j+1].ports["o4"].center[1])/2
        crossings.append(cr)

    for k in range(7):
        gf.routing.route_single(
        component=c,
        port1=switches[k].ports["o3"],
        port2=crossings[k].ports["o2"],
        cross_section="strip",
    )   
    
        gf.routing.route_single(
        component=c,
        port1=switches[k+1].ports["o4"],
        port2=crossings[k].ports["o4"],
        cross_section="strip",
        )

    for l in range(8):
        c.add_port(name=f"s_{l+1}_o1", port=switches[l].ports["o1"])
        c.add_port(name=f"s_{l+1}_o2", port=switches[l].ports["o2"])
        c.add_ports([p for p in switches[l].ports if p.port_type == "electrical"], prefix=f"s{l+1}_")
        if l < 7:
            c.add_port(name=f"c_{l+1}_o1", port=crossings[l].ports["o1"])
            c.add_port(name=f"c_{l+1}_o3", port=crossings[l].ports["o3"])

    c.add_port(name=f"s_1_o4", port=switches[0].ports["o4"])
    c.add_port(name=f"s_8_o3", port=switches[7].ports["o3"])
        
    return c


# Cell 4 
@gf.cell
def matrix() -> gf.Component:
    c = gf.Component()

    c1 = c << column()
    c2 = c << column()
    c3 = c << column()
    c4 = c << column()
    c5 = c << column()
    c6 = c << column()
    c7 = c << column()


    columns = [c1, c2, c3, c4, c5, c6, c7]

    for i in range(len(columns)):
        columns[i].xmin = columns[i-1].xmax + 50
        columns[i].y = 0

    for k in range(6):
        for l in range(7):
            gf.routing.route_single(
            component=c,
            port2=columns[k].ports[f"c_{l+1}_o1"],
            port1=columns[k+1].ports[f"s_{l+1}_o2"],
            cross_section="strip",
            )   
            gf.routing.route_single(
            component=c,
            port2=columns[k].ports[f"c_{l+1}_o3"],
            port1=columns[k+1].ports[f"s_{l+2}_o1"],
            cross_section="strip",
            )   
        gf.routing.route_single(
            component=c,
            port1=columns[k].ports[f"s_1_o4"],
            port2=columns[k+1].ports[f"s_1_o1"],
            cross_section="strip",
            )   
        gf.routing.route_single(
            component=c,
            port1=columns[k].ports[f"s_8_o3"],
            port2=columns[k+1].ports[f"s_8_o2"],
            cross_section="strip",
            )  
    only_switches = []
    for i in range(8):
        s = c << switch_element()
        s.xmin = columns[6].xmax + 50
        s.ymin = columns[6].ymin + i*100
        only_switches.append(s)

    for m in range(7):
        gf.routing.route_single(
        component=c,
        port2=columns[6].ports[f"c_{m+1}_o1"],
        port1=only_switches[m].ports["o2"],
        cross_section="strip",
        )   

        gf.routing.route_single(
        component=c,
        port2=columns[6].ports[f"c_{m+1}_o3"],
        port1=only_switches[m+1].ports["o1"],
        cross_section="strip",
        )   

    gf.routing.route_single(
        component=c,
        port2=columns[6].ports["s_1_o4"],
        port1=only_switches[0].ports["o1"],
        cross_section="strip",
        )   
    
    gf.routing.route_single(
        component=c,
        port2=columns[6].ports["s_8_o3"],
        port1=only_switches[7].ports["o2"],
        cross_section="strip",
        )   


    for l in range(7):
        c.add_ports([p for p in columns[l].ports if p.port_type == "electrical"], prefix=f"c{l+1}_")

        
    for n in range(8):
        c.add_port(name=f"in_{n+1}_o1", port=columns[0].ports[f"s_{n+1}_o1"])
        c.add_port(name=f"in_{n+1}_o2", port=columns[0].ports[f"s_{n+1}_o2"])
        c.add_port(name=f"out_{n+1}_o3", port=only_switches[n].ports["o3"])
        c.add_port(name=f"out_{n+1}_o4", port=only_switches[n].ports["o4"])
        c.add_ports([p for p in only_switches[n].ports if p.port_type == "electrical"], prefix=f"c8_s{n+1}_")

   
    return c
