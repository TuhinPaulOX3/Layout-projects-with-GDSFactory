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
def matrix(column_gap:float=100.0) -> gf.Component:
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
        columns[i].xmin = columns[i-1].xmax + column_gap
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
        s.xmin = columns[6].xmax + column_gap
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


# Cell 5 Optical inputs/outputs
@gf.cell
def edge_coupler_array(side: str = "east", coupler_pitch: float = 127.0) -> gf.Component:
    c = gf.Component()
    if side not in ("east", "west"):
        raise ValueError(f"side must be 'east' or 'west', got {side!r}")
    for i in range(16):
        if side == "east":
            ec = c << gf.components.edge_coupler_silicon()
            ec.xmin = 0
            ec.y = (i - 7.5) * coupler_pitch
            c.add_port(name=f'o1_{i}', port=ec.ports["o1"])
            c.add_port(name=f'fe_{i}', port=ec.ports["o2"])
        elif side == "west":
            ec = c << gf.components.edge_coupler_silicon()
            ec.rotate(180)
            ec.xmax = 0
            ec.y = (i - 7.5) * coupler_pitch
            c.add_port(name=f'o1_{i}', port=ec.ports["o1"])
            c.add_port(name=f'fw_{i}', port=ec.ports["o2"])
    return c

# Cell 6 Optical Assembly
@gf.cell
def optical_assembly(fanout_length: float = 200.0) -> gf.Component: 
    c = gf.Component()

    main_ = c << matrix()
    
    ec_east = c << edge_coupler_array(side="east")
    ec_west = c << edge_coupler_array(side="west")

    ec_west.dmove((main_.xmin - fanout_length - ec_west.ports["o1_0"].center[0], main_.y - ec_west.y))
    ec_east.dmove((main_.xmax + fanout_length - ec_east.ports["o1_0"].center[0], main_.y - ec_east.y))
    
    west_in  = [p for p in main_.ports if p.port_type == "optical" and p.orientation == 180]
    west_ec  = [p for p in ec_west.ports if p.port_type == "optical"]
    east_out = [p for p in main_.ports if p.port_type == "optical" and p.orientation == 0]
    east_ec  = [p for p in ec_east.ports if p.port_type == "optical"]

    gf.routing.route_bundle(
        component=c, ports1=west_in, ports2=west_ec,
        cross_section="strip", separation=5.0, sort_ports=True, on_collision="error",
    )
    gf.routing.route_bundle(
        component=c, ports1=east_out, ports2=east_ec,
        cross_section="strip", separation=5.0, sort_ports=True, on_collision="error",
    )

    c.add_ports([p for p in main_.ports if p.port_type == "electrical"])
    c.add_ports([p for p in ec_west.ports if p.port_type == "edge_coupler"], prefix="w_")
    c.add_ports([p for p in ec_east.ports if p.port_type == "edge_coupler"], prefix="e_")
    return c

# Cell 7 Electrical Pads
@gf.cell
def pad_row(side: str = "south",
            stage_pitch: float = 502.51,
            n_stages: int = 8, 
            signal_pads: int = 4,
            pad_pitch: float = 100.0) -> gf.Component:
    c = gf.Component()
    if side not in ("north", "south"):
            raise ValueError(f"side must be 'north' or 'south', got {side!r}")
    for k in range(n_stages):
        for j in range(signal_pads + 1):
            pad = c << gf.components.pad_small()
            pad.y = 0
            pad.x = k * stage_pitch + j * pad_pitch
            if side == "north":
                if j < signal_pads:
                    c.add_port(name=f"s{k}_sig{j}", port=pad.ports["e4"])
                else:
                    c.add_port(name=f"s{k}_gnd", port=pad.ports["e4"])
            elif side == "south":
                 if j < signal_pads:
                    c.add_port(name=f"s{k}_sig{j}", port=pad.ports["e2"])
                 else:
                    c.add_port(name=f"s{k}_gnd", port=pad.ports["e2"])
    return c

# Cell 8 Electrical Pads
@gf.cell
def pad_row(side: str = "north",
            stage_pitch: float = 502.51,
            n_stages: int = 8, 
            signal_pads: int = 4,
            pad_pitch: float = 100.0) -> gf.Component:
    c = gf.Component()
    if side not in ("north", "south"):
            raise ValueError(f"side must be 'north' or 'south', got {side!r}")
    for k in range(n_stages):
        for j in range(signal_pads + 1):
            pad = c << gf.components.pad_small()
            pad.y = 0
            pad.x = k * stage_pitch + j * pad_pitch
            if side == "north":
                if j < signal_pads:
                    c.add_port(name=f"n{k+1}_sig{j+1}", port=pad.ports["e4"])
                else:
                    c.add_port(name=f"n{k+1}_gnd", port=pad.ports["e4"])
            elif side == "south":
                 if j < signal_pads:
                    c.add_port(name=f"s{k+1}_sig{j+1}", port=pad.ports["e2"])
                 else:
                    c.add_port(name=f"s{k+1}_gnd", port=pad.ports["e2"])
    return c

# Cell 9 Metal Routing 
@gf.cell
def metal_routing(fanout_length=300.0, pad_gap=50.0) -> gf.Component:
    c = gf.Component()
    base = c << optical_assembly(fanout_length=fanout_length)
    stage_pitch = base.ports["c2_s1_e4"].center[0] - base.ports["c1_s1_e4"].center[0]
    south = c << pad_row(side="south", stage_pitch=stage_pitch)
    north = c << pad_row(side="north", stage_pitch=stage_pitch)
    g = south.ports["s1_gnd"].center
    south.dmove((base.ports["c1_s1_e4"].center[0] - g[0], base.ymin - pad_gap - g[1]))
    g = north.ports["n1_gnd"].center
    north.dmove((base.ports["c1_s1_e4"].center[0] - g[0], base.ymax + pad_gap - g[1]))
    #north.ymax = base.ymax + pad_gap
    #south.ymin = base.ymin - pad_gap
    for k in range(1,9):
        for l in range(1,8):
            gf.routing.route_single(
                component = c,
                port1 = base.ports[f"c{k}_s{l}_e4"],
                port2 = base.ports[f"c{k}_s{l+1}_e7"],
                cross_section = "metal_routing",
                on_error = "error",
            )
        gf.routing.route_single(
        component = c,
        port1 = base.ports[f"c{k}_s1_e4"],
        port2 = north.ports[f"n{k}_gnd"],
        cross_section = "metal_routing",
        on_error = "error",
        )
        gf.routing.route_single(
        component = c,
        port1 = base.ports[f"c{k}_s8_e7"],
        port2 = south.ports[f"s{k}_gnd"],
        cross_section = "metal_routing",
        on_error = "error",
        )
    c.add_ports(base.ports)
    c.add_ports(south.ports, prefix="ps_")
    c.add_ports(north.ports, prefix="pn_")
    return c

# Cell 10 Metal routing
@gf.cell
def metal_routing(fanout_length=300.0, pad_gap=50.0) -> gf.Component:
    c = gf.Component()
    base = c << optical_assembly(fanout_length=fanout_length)
    stage_pitch = base.ports["c2_s1_e4"].center[0] - base.ports["c1_s1_e4"].center[0]
    south = c << pad_row(side="south", stage_pitch=stage_pitch)
    north = c << pad_row(side="north", stage_pitch=stage_pitch)
    g = south.ports["s1_gnd"].center
    south.dmove((base.ports["c1_s1_e4"].center[0] - g[0], base.ymin - pad_gap - g[1]))
    g = north.ports["n1_gnd"].center
    north.dmove((base.ports["c1_s1_e4"].center[0] - g[0], base.ymax + pad_gap - g[1]))
    for k in range(1,9):
        for l in range(1,8):
            gf.routing.route_single(
                component = c,
                port1 = base.ports[f"c{k}_s{l}_e4"],
                port2 = base.ports[f"c{k}_s{l+1}_e7"],
                cross_section = "metal_routing",
                on_error = "error",
            )
        gf.routing.route_single(
        component = c,
        port1 = base.ports[f"c{k}_s1_e4"],
        port2 = north.ports[f"n{k}_gnd"],
        cross_section = "metal_routing",
        on_error = "error",
        )
        gf.routing.route_single(
        component = c,
        port1 = base.ports[f"c{k}_s8_e7"],
        port2 = south.ports[f"s{k}_gnd"],
        cross_section = "metal_routing",
        on_error = "error",
        )

    for k in range(1, 9):
        gf.routing.route_bundle(
        component = c,
        ports1 = [base.ports[f"c{k}_s8_e1"], base.ports[f"c{k}_s7_e1"], base.ports[f"c{k}_s6_e1"], base.ports[f"c{k}_s5_e1"]],
        ports2 = [north.ports[f"n{k}_sig4"], north.ports[f"n{k}_sig3"], north.ports[f"n{k}_sig2"], north.ports[f"n{k}_sig1"]],
        cross_section = "metal_routing",
        sort_ports = False,
        raise_on_error = True,
        separation = 10.0,
        on_collision = "error"
        )
        gf.routing.route_bundle(
        component = c,
        ports1 = [base.ports[f"c{k}_s4_e1"], base.ports[f"c{k}_s3_e1"], base.ports[f"c{k}_s2_e1"], base.ports[f"c{k}_s1_e1"]],
        ports2 = [south.ports[f"s{k}_sig1"], south.ports[f"s{k}_sig2"], south.ports[f"s{k}_sig3"], south.ports[f"s{k}_sig4"]],
        cross_section = "metal_routing",
        sort_ports = False,
        raise_on_error = True,
        separation = 10.0,
        on_collision = "error"
        )

    c.add_ports(base.ports)
    c.add_ports(south.ports, prefix="ps_")
    c.add_ports(north.ports, prefix="pn_")
    return c


# cell 11 die_frame
@gf.cell
def die_frame(
    fanout_length: float = 300.0,
    margin_y: float = 250.0,
    street_width: float = 100.0,
    die_name: str = "P3_PILOSS_8x8",
    text_size: float = 100.0,
) -> gf.Component:
    c = gf.Component()
    core = c << metal_routing(fanout_length=fanout_length)
    c.add_ports(core.ports)
    frame = c << gf.components.die(
        size=(core.xsize + 2 * street_width, core.ysize + 2 * margin_y),
        street_width=street_width,
        die_name=die_name,
        text_size=text_size,
        text_location="SW",
        text_layer=(35,0),
    )
    frame.dmove((core.x - frame.x, core.y - frame.y))
    return c