# Cell 0 Importing libraries

import gdsfactory as gf
gf.gpdk.PDK.activate()
from gdsfactory.typings import CrossSectionSpec

# Cell 1 Coupler 2x2

@gf.cell
def coupler2x2(
    width_mmi:float   = 2.5,
    length_mmi:float  = 5.5,
    gap_mmi:float     = 0.25,
    width_taper:float = 1.0,
    length_taper:float = 10.0,
    cross_section: CrossSectionSpec = "strip",
) -> gf.Component:
    c = gf.Component()
    ref = c << gf.components.mmi2x2(
        width_mmi = width_mmi,
        length_mmi = length_mmi,
        gap_mmi = gap_mmi,
        width_taper = width_taper,
        length_taper = length_taper,
        cross_section = cross_section,
    )
    c.add_ports(ref.ports)
    return c

# Cell 2 Straight Metal Heater 

@gf.cell
def heater_section(length:float = 150.0,
                   cross_section: CrossSectionSpec = 'strip',
                   cross_section_heater: CrossSectionSpec = 'heater_metal',
                   cross_section_waveguide_heater: CrossSectionSpec = 'strip_heater_metal') -> gf.Component:
    c = gf.Component()
    ref = c << gf.components.straight_heater_metal(
        length = length,
        cross_section = cross_section,
        cross_section_heater = cross_section_heater,
        cross_section_waveguide_heater = cross_section_waveguide_heater
    )
    c.add_ports(ref.ports)
    return c

# Cell 3 Unit cell (the unit which repeats itself throughout the chip)

@gf.cell
def unit_cell(length:float=200.0, x_offset:float=50.0, y_offset=127.0) -> gf.Component:
    c = gf.Component()
    top = c << heater_section(length=length)
    bot = c << gf.components.straight(length=length)
    top.y = +y_offset/2
    bot.y = -y_offset/2
    top.x = bot.x

    coup1 = c << coupler2x2()
    coup2 = c << coupler2x2()
    coup1.y = (top.y + bot.y)/2
    coup2.y = coup1.y
    coup1.x = top.xmin - x_offset
    coup2.x = top.xmax + x_offset

    phi = c << heater_section(length=length)
    top2 = c << gf.components.straight(length=length)
    phi.y = -y_offset/2
    top2.y = +y_offset/2
    phi.xmin = coup2.xmax + 4*x_offset
    top2.x = phi.x

    gf.routing.route_bundle(
    component=c,
    ports1=[coup1.ports["o3"], coup1.ports["o4"]],
    ports2=[top.ports["o1"], bot.ports["o1"]],
    cross_section="strip",
    bend="bend_euler",
    separation=3.0,
    sort_ports=False,
)
    gf.routing.route_bundle(
    component=c,
    ports1=[coup2.ports["o2"], coup2.ports["o1"]],
    ports2=[top.ports["o2"], bot.ports["o2"]],
    cross_section="strip",
    bend="bend_euler",
    separation=3.0,
    sort_ports=False,
    )
    


    gf.routing.route_bundle(
    component=c,
    ports1=[coup2.ports["o3"], coup2.ports["o4"]],
    ports2=[top2.ports["o1"], phi.ports["o1"]],
    cross_section="strip",
    bend="bend_euler",
    separation=3.0,
    sort_ports=False,
    )

    c.add_port(name="o1", port=coup1.ports["o1"])
    c.add_port(name="o2", port=coup1.ports["o2"])
    c.add_port(name="o3", port=top2.ports["o2"])
    c.add_port(name="o4", port=phi.ports["o2"])
    c.add_ports([p for p in top.ports if p.port_type=="electrical"], prefix="theta_")
    c.add_ports([p for p in phi.ports if p.port_type=="electrical"], prefix="phi_")
    return c


# Cell 4 Single Column

@gf.cell
def single_column(n_units:int=4) -> gf.Component:
    c = gf.Component()

    refs = []
    for i in range(n_units):
        ref = c << unit_cell()
        ref.move((0, -63.5 + i*2*127))
        c.add_ports([p for p in ref.ports if p.port_type=="electrical"], prefix=f"unit_{i+1}_")
        refs.append(ref)

    straights = []
    for i in range(2*n_units):
        strt = c << gf.components.straight(length=50)
        strt.move((-300, refs[0].ports['o4'].center[1] + i*127))
        straights.append(strt)

    for i in range(n_units):
        gf.routing.route_bundle(
        component=c,
        ports1=[straights[2*i].ports["o2"], straights[2*i+1].ports["o2"]],
        ports2=[refs[i].ports["o1"], refs[i].ports["o2"]],
        cross_section="strip",
        bend="bend_euler",
        separation=3.0,
        sort_ports=False,
        )

    for i in range(2*n_units):
        c.add_port(name=f"in_{i+1}", port=straights[i].ports['o1'])

    for j in range(n_units):
        c.add_port(name=f"out_{2*j+1}", port=refs[j].ports['o4'])
        c.add_port(name=f"out_{2*j+2}", port=refs[j].ports['o3'])

    return c

# Cell 5 Matrix 

@gf.cell
def matrix() -> gf.Component:
    c = gf.Component()
    even_columns = []
    odd_columns = []

    for i in range(4):
        ec = c << single_column(n_units=3)
        even_columns.append(ec)
        oc = c << single_column(n_units=4)
        odd_columns.append(oc)

    
    even_columns[0].connect("in_1", odd_columns[0].ports["out_2"])
    odd_columns[1].connect("in_2", even_columns[0].ports["out_1"])

    even_columns[1].connect("in_1", odd_columns[1].ports["out_2"])
    odd_columns[2].connect("in_2", even_columns[1].ports["out_1"])

    even_columns[2].connect("in_1", odd_columns[2].ports["out_2"])
    odd_columns[3].connect("in_2", even_columns[2].ports["out_1"])

    even_columns[3].connect("in_1", odd_columns[3].ports["out_2"])

    for i in range(3):
        gf.routing.route_single(
        component=c,                  
        port1=odd_columns[i].ports["out_1"],
        port2=odd_columns[i+1].ports["in_1"],
        cross_section="strip",
        # bend="bend_euler",
        start_straight_length=0.0,
        end_straight_length=0.0,
        )

    for i in range(3):
        gf.routing.route_single(
        component=c,                  
        port1=odd_columns[i].ports["out_8"],
        port2=odd_columns[i+1].ports["in_8"],
        cross_section="strip",
        # bend="bend_euler",
        start_straight_length=0.0,
        end_straight_length=0.0,
        )
    length = -(odd_columns[3].ports["out_8"].center[0] - even_columns[3].ports["out_6"].center[0])

    connector1 = c << gf.components.straight(length=length)
    connector2 = c << gf.components.straight(length=length)
    
    connector1.connect("o1", odd_columns[3].ports["out_8"])
    connector2.connect("o1", odd_columns[3].ports["out_1"])

    c.add_ports([p for p in odd_columns[0].ports if p.name.startswith("in_")])
    c.add_port(name="out_8", port=connector1.ports["o2"])
    for i in range(6):
        c.add_port(name=f"out_{i+2}", port=even_columns[3].ports[f"out_{i+1}"])
    c.add_port(name="out_1", port=connector2.ports["o2"])

    for m in range(4):
        c.add_ports([p for p in odd_columns[m].ports if p.port_type=="electrical"], prefix=f"o{m+1}_")
        c.add_ports([p for p in even_columns[m].ports if p.port_type=="electrical"], prefix=f"e{m+1}_")
    return c 

# Cell 6 Optical i/os

@gf.cell
def optical_io(length=100.0, width_tip=0.2, side:str="west") -> gf.Component:
    if side not in ("east", "west"):
        raise ValueError(f"side must be 'east' or 'west', got {side!r}")
    c = gf.Component()
    for i in range(8):
        ec = c << gf.components.edge_coupler_silicon(length=length, width2=width_tip)
        if side == "west": ec.rotate(180)
        ec.move((0, i*127))
        
        c.add_port(name=f"chip_{i+1}", port=ec.ports["o1"])
        c.add_port(name=f"tip_{i+1}", port=ec.ports["o2"])
    return c

# Cell 7 Electrical pad row
@gf.cell
def pad_row(side:str="north",
            column_pitch:float=500.0,
            n_columns:int=8,
            signal_pads:int=4,
            pad_pitch:float=100.0
            ) -> gf.Component:
    if side not in ("north", "south"):
        raise ValueError(f"side must be 'north' or 'south', got {side!r}")
    c = gf.Component()
    for k in range(n_columns):
        for j in range(signal_pads+1):
            pad = c << gf.components.pad_small()
            pad.y = 0
            pad.x = k * column_pitch + j * pad_pitch
            if side == "north":
                if j < signal_pads:
                    c.add_port(name=f"n{k+1}_unit{j+1}_theta", port=pad.ports["e4"])
                else:
                    c.add_port(name=f"n{k+1}_gnd_theta", port=pad.ports["e4"])
            elif side == "south":
                if j < signal_pads:
                    c.add_port(name=f"s{k+1}_unit{j+1}_phi", port=pad.ports["e2"])
                else:
                    c.add_port(name=f"s{k+1}_gnd_phi", port=pad.ports["e2"])
    return c

# Cell 8 Assembly

@gf.cell
def assembly(x_spacing:float=100, y_spacing:float=100) -> gf.Component:
    c = gf.Component()
    main  = c << matrix()
                    
    column_pitch = main.ports["e1_unit_1_theta_r_e2"].center[0] -  main.ports["o1_unit_1_theta_r_e2"].center[0]
    
    north = c << pad_row(side="north", n_columns=8, column_pitch=column_pitch)
    south = c << pad_row(side="south", n_columns=8, column_pitch=column_pitch)

    g_n = north.ports["n1_gnd_theta"].center
    north.movex(main.ports["o1_unit_4_theta_r_e2"].center[0] - g_n[0])
    north.ymin = main.ymax + 2*y_spacing + g_n[1]

    g_s = south.ports["s1_gnd_phi"].center
    south.movex(main.ports["o1_unit_4_phi_r_e2"].center[0] - g_s[0])
    south.ymin = main.ymin - 2*y_spacing - g_s[1]

    ec1   = c << optical_io(side="west")
    ec2   = c << optical_io(side="east")
    ec1.y = main.y
    ec2.y = main.y 
    ec1.xmax = main.xmin - x_spacing
    ec2.xmin = main.xmax + x_spacing

    
   

    for k in range(1, 9):
        gf.routing.route_single(
        component=c,
        port1=ec1.ports[f"chip_{k}"],
        port2=main.ports[f"in_{k}"],
        cross_section="strip",
    )

    for k in range(1, 9):
        gf.routing.route_single(
        component=c,
        port1=main.ports[f"out_{k}"],
        port2=ec2.ports[f"chip_{k}"],
        cross_section="strip",
    )

    c.add_ports(north.ports)
    c.add_ports(south.ports)
    c.add_ports([p for p in ec1.ports if p.name.startswith("tip_")], prefix="west_")
    c.add_ports([p for p in ec2.ports if p.name.startswith("tip_")], prefix="east_")
    c.add_ports([p for p in main.ports if p.port_type=="electrical"])
    return c

# Cell 9 Electrical Routing

@gf.cell
def electrical_routing() -> gf.Component:
    c = gf.Component()
    a = c << assembly()
    for k in range(4):
    # signal routing
        gf.routing.route_bundle(
            component = c,
            ports1 = [a.ports[f"o{k+1}_unit_4_theta_l_e1"], a.ports[f"o{k+1}_unit_3_theta_l_e1"], a.ports[f"o{k+1}_unit_2_theta_l_e1"], a.ports[f"o{k+1}_unit_1_theta_l_e1"]],
            ports2 = [a.ports[f"n{2*k+1}_unit4_theta"], a.ports[f"n{2*k+1}_unit3_theta"], a.ports[f"n{2*k+1}_unit2_theta"], a.ports[f"n{2*k+1}_unit1_theta"]],
            cross_section = "metal_routing",
            sort_ports = False,
            raise_on_error = True,
            separation = 10.0,
            on_collision = "error"
            )
    
        gf.routing.route_bundle(
            component = c,
            ports1 = [a.ports[f"e{k+1}_unit_3_theta_l_e1"], a.ports[f"e{k+1}_unit_2_theta_l_e1"], a.ports[f"e{k+1}_unit_1_theta_l_e1"]],
            ports2 = [a.ports[f"n{2*k+2}_unit4_theta"], a.ports[f"n{2*k+2}_unit3_theta"], a.ports[f"n{2*k+2}_unit2_theta"]],
            cross_section = "metal_routing",
            sort_ports = False,
            raise_on_error = True,
            separation = 10.0,
            on_collision = "error"
            )

        gf.routing.route_bundle(
            component = c,
            ports1 = [a.ports[f"o{k+1}_unit_1_phi_l_e1"], a.ports[f"o{k+1}_unit_2_phi_l_e1"], a.ports[f"o{k+1}_unit_3_phi_l_e1"], a.ports[f"o{k+1}_unit_4_phi_l_e1"]],
            ports2 = [a.ports[f"s{2*k+1}_unit4_phi"], a.ports[f"s{2*k+1}_unit3_phi"], a.ports[f"s{2*k+1}_unit2_phi"], a.ports[f"s{2*k+1}_unit1_phi"]],
            cross_section = "metal_routing",
            sort_ports = False,
            raise_on_error = True,
            separation = 10.0,
            on_collision = "error"
            )
        
        gf.routing.route_bundle(
            component = c,
            ports1 = [a.ports[f"e{k+1}_unit_1_phi_l_e1"], a.ports[f"e{k+1}_unit_2_phi_l_e1"], a.ports[f"e{k+1}_unit_3_phi_l_e1"]],
            ports2 = [a.ports[f"s{2*k+2}_unit4_phi"], a.ports[f"s{2*k+2}_unit3_phi"], a.ports[f"s{2*k+2}_unit2_phi"]],
            cross_section = "metal_routing",
            sort_ports = False,
            raise_on_error = True,
            separation = 10.0,
            on_collision = "error"
            ) 

    # ground routing
    for k in range(4):
        for l in range(3):
            gf.routing.route_single(
                component = c,
                port1 = a.ports[f"o{k+1}_unit_{l+1}_theta_r_e2"],
                port2 = a.ports[f"o{k+1}_unit_{l+2}_theta_r_e4"],
                cross_section = "metal_routing",
                on_error = "error",
                )
            gf.routing.route_single(
                component = c,
                port1 = a.ports[f"o{k+1}_unit_{l+1}_phi_r_e2"],
                port2 = a.ports[f"o{k+1}_unit_{l+2}_phi_r_e4"],
                cross_section = "metal_routing",
                on_error = "error",
                )
        gf.routing.route_single(
            component = c,
            port1 = a.ports[f"o{k+1}_unit_4_theta_r_e2"],
            port2 = a.ports[f"n{2*k+1}_gnd_theta"],
            cross_section = "metal_routing",
            on_error = "error",
            )
        gf.routing.route_single(
            component = c,
            port1 = a.ports[f"o{k+1}_unit_4_phi_r_e4"],
            port2 = a.ports[f"s{2*k+1}_gnd_phi"],
            cross_section = "metal_routing",
            on_error = "error",
            )
    for k in range(4):
        for l in range(2):
            gf.routing.route_single(
                component = c,
                port1 = a.ports[f"e{k+1}_unit_{l+1}_theta_r_e2"],
                port2 = a.ports[f"e{k+1}_unit_{l+2}_theta_r_e4"],
                cross_section = "metal_routing",
                on_error = "error",
                )
            gf.routing.route_single(
                component = c,
                port1 = a.ports[f"e{k+1}_unit_{l+1}_phi_r_e2"],
                port2 = a.ports[f"e{k+1}_unit_{l+2}_phi_r_e4"],
                cross_section = "metal_routing",
                on_error = "error",
                )
        gf.routing.route_single(
            component = c,
            port1 = a.ports[f"e{k+1}_unit_3_theta_r_e2"],
            port2 = a.ports[f"n{2*k+2}_gnd_theta"],
            cross_section = "metal_routing",
            on_error = "error",
            )
        gf.routing.route_single(
            component = c,
            port1 = a.ports[f"e{k+1}_unit_1_phi_r_e4"],
            port2 = a.ports[f"s{2*k+2}_gnd_phi"],
            cross_section = "metal_routing",
            on_error = "error",
            )
        
    c.add_ports([p for p in a.ports if p.port_type=="edge_coupler"]) 

    for i in range(4):
        c.add_port(name=f"not_connected_up_{i+1}",   port=a.ports[f"n{2*i+2}_unit1_theta"])
        c.add_port(name=f"not_connected_down_{i+1}", port=a.ports[f"s{2*i+2}_unit1_phi"])

    return c

# Cell 10 

@gf.cell
def die_frame(
    margin_y:float = 250.0,
    street_width:float = 100.0,
    die_name:str = "P4_Clements_mesh_8x8",
    text_size: float = 100.0,
) -> gf.Component:
    c = gf.Component()
    core = c << electrical_routing()
    c.add_ports(core.ports)
    frame = c << gf.components.die(
        size = (core.xsize + 2*street_width, core.ysize + 2*margin_y),
        street_width = street_width,
        die_name = die_name,
        text_size = text_size,
        text_location = "SW",
        text_layer = (66,0),
        bbox_layer = None,
    )
    frame.dmove((core.x - frame.x, core.y - frame.y))
    return c

if __name__ == "__main__":
    from pathlib import Path

    out_dir = Path(__file__).resolve().parent.parent / "gds"
    out_dir.mkdir(exist_ok=True)
    out_file = out_dir / "final_P4_Clements_8x8.gds"

    top = die_frame()
    top.write_gds(out_file)

    print("written", out_file)
    print("top cell", top.name)
    print("size", round(top.xsize, 2), round(top.ysize, 2))
    print("ports", len(top.ports))
