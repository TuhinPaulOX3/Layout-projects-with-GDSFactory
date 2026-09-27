"""
lvs.py — netlist extraction and connectivity summary for the P1 die.

Status: LVS-lite by geometric containment (see build log / Step 8.5).
The die's true electrical netlist resides in metal_routing, not in the
top-level die_frame wrapper, which contains no shapes of its own.
"""

from gplugins.klayout.get_netlist import get_l2n


def write_p1_tech_file(tech_dir: str) -> str:
    """Writes the KLayout technology file from the active PDK's connectivity model."""
    import pathlib
    import gdsfactory as gf

    gf.gpdk.PDK.activate()
    tech_dir = pathlib.Path(tech_dir)
    tech_dir.mkdir(parents=True, exist_ok=True)

    pdk = gf.get_active_pdk()
    pdk.klayout_technology.write_tech(tech_dir)

    return str(tech_dir / "tech.lyt")


def extract_netlist(gds_path: str, tech_path: str):
    """Runs get_l2n extraction, returns the raw Netlist object."""
    l2n = get_l2n(gdspath=gds_path, klayout_tech_path=tech_path, include_labels=True)
    return l2n.netlist()


def connectivity_summary(netlist, target_names: list[str]) -> dict[str, dict]:
    """Reports pin/net counts for named circuits of interest."""
    summary = {name: None for name in target_names}
    for circuit in netlist.each_circuit():
        if circuit.name in summary:
            n_nets = sum(1 for _ in circuit.each_net())
            summary[circuit.name] = {"pins": circuit.pin_count(), "nets": n_nets}
    return summary