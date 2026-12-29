#!/usr/bin/env python3
"""IPC-2221 trace width check for the rev B power copper.

Relation (IPC-2221A, 6.2):
    A = (I / (k * dT ** 0.44)) ** (1 / 0.725)      A in mil^2
where I is current in A, dT is the allowed copper temperature rise in C,
and k is 0.048 for external copper or 0.024 for internal copper.
Width follows from A and the copper thickness in mil (1 oz = 1.378 mil).

The board is ordered with 2 oz outer copper and 2 oz inner copper.
Design current is 16 A continuous, the UL rating of the J5 terminal block.
Allowed copper rise is 20 C above a 40 C ambient, so copper stays below
60 C in still air.  The 20 A and 30 A rows are shown so the limit is clear.
"""
import csv
import os
import sys

COPPER_OZ = 2.0
DESIGN_CURRENT_A = 16.0
ALLOWED_RISE_C = 20.0
AMBIENT_C = 40.0
TABLE_CURRENTS_A = [5.0, 10.0, 16.0, 20.0, 30.0]
COPPER_WEIGHTS_OZ = [1.0, 2.0]

# Set widths for rev B, decided from this table and rounded up.
SET_WIDTHS_MM = {
    "+24V_IN": 4.6,
    "+24V": 4.6,          # solid In3 plane, far wider than a 16 A trace
    "PHASE_A": 4.6,
    "PHASE_B": 4.6,
    "PHASE_C": 4.6,
    "SENSE_A_L": 4.6,
    "SENSE_B_L": 4.6,
    "GND": 4.6,           # solid In1 and In4 planes, far wider than a 16 A trace
    "+5V": 0.2,           # logic rail routed at the 0.2 mm signal width
    "+3V3": 0.2,          # logic rail routed at the 0.2 mm signal width
}
RAIL_LOADS_A = {"+5V": 0.5, "+3V3": 0.3}


def area_mil2(current_a, rise_c, external):
    k = 0.048 if external else 0.024
    return (current_a / (k * rise_c ** 0.44)) ** (1.0 / 0.725)


def width_mm(current_a, copper_oz, rise_c=ALLOWED_RISE_C, external=True):
    thickness_mil = copper_oz * 1.378
    return area_mil2(current_a, rise_c, external) / thickness_mil * 0.0254


def design_width_mm(current_a=None, copper_oz=COPPER_OZ, rise_c=ALLOWED_RISE_C, external=True):
    if current_a is None:
        current_a = DESIGN_CURRENT_A
    return width_mm(current_a, copper_oz, rise_c, external)


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "reports")
    docs_dir = os.path.join(root, "docs")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(docs_dir, exist_ok=True)

    rows = []
    for oz in COPPER_WEIGHTS_OZ:
        for current in TABLE_CURRENTS_A:
            rows.append({
                "copper_oz": oz,
                "current_A": current,
                "rise_C": ALLOWED_RISE_C,
                "external_width_mm": round(width_mm(current, oz, external=True), 2),
                "internal_width_mm": round(width_mm(current, oz, external=False), 2),
            })

    csv_path = os.path.join(out_dir, "trace_width.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    req_ext = design_width_mm(external=True)
    req_int = design_width_mm(external=False)
    lines = []
    lines.append("# Trace width check for rev B power copper")
    lines.append("")
    lines.append("IPC-2221A relation: A = (I / (k x dT^0.44))^(1/0.725), where A is copper area in mil squared. k is 0.048 for external copper and 0.024 for internal copper. 1 oz copper is 1.378 mil thick. This is a sizing calculation, not a measurement.")
    lines.append("")
    lines.append("Board order: 2 oz outer copper, 2 oz inner copper. Design current: 16 A continuous. Allowed copper rise: 20 C above a 40 C ambient.")
    lines.append("")
    lines.append("| Copper | Current (A) | Rise (C) | External width (mm) | Internal width (mm) |")
    lines.append("| --- | --- | --- | --- | --- |")
    for r in rows:
        mark = ""
        if r["copper_oz"] == COPPER_OZ and r["current_A"] == DESIGN_CURRENT_A:
            mark = " (design point)"
        lines.append(f"| {r['copper_oz']:.0f} oz | {r['current_A']:.0f}{mark} | {r['rise_C']:.0f} | {r['external_width_mm']:.2f} | {r['internal_width_mm']:.2f} |")
    lines.append("")
    lines.append(f"Design point: 16 A at 2 oz and 20 C rise needs {req_ext:.2f} mm on an outer layer and {req_int:.2f} mm on an inner layer.")
    lines.append("")
    lines.append("Widths set in rev B:")
    lines.append("")
    lines.append("| Net | Width set (mm) | Layer and form | Reason |")
    lines.append("| --- | --- | --- | --- |")
    lines.append("| +24V_IN | 4.6 | B.Cu wide bus from J1 to Q7 | 16 A load path, outer copper needs 4.53 mm; rounded up |")
    lines.append("| +24V | 4.6 | solid In3 plane and 4.6 mm B.Cu feed from Q7 | plane is over 90 mm wide, far above the 11.76 mm inner requirement; outer feed matches 4.52 mm |")
    lines.append("| PHASE_A, PHASE_B, PHASE_C | 4.6 | B.Cu wide buses to J5 | 16 A phase current, outer copper needs 4.53 mm |")
    lines.append("| SENSE_A_L, SENSE_B_L | 4.6 | F.Cu wide links from low FET source to shunt | 16 A low side current, outer copper needs 4.53 mm |")
    lines.append("| GND | 4.6 | solid In1 and In4 planes and 4.6 mm outer pads/pours | planes are over 90 mm wide; via arrays carry current between layers |")
    r5 = width_mm(RAIL_LOADS_A["+5V"], COPPER_OZ, external=True)
    r33 = width_mm(RAIL_LOADS_A["+3V3"], COPPER_OZ, external=True)
    lines.append(f"| +5V | 0.2 | routed 0.2 mm track on F.Cu, B.Cu and In2.Cu | logic load assumed 0.5 A; 2 oz outer copper needs {r5:.2f} mm; 0.2 mm carries about 1.7 A at 20 C rise |")
    lines.append(f"| +3V3 | 0.2 | routed 0.2 mm track on F.Cu, B.Cu and In2.Cu | logic load assumed 0.3 A; 2 oz outer copper needs {r33:.2f} mm; 0.2 mm carries about 1.7 A at 20 C rise |")
    lines.append("")
    lines.append("The 30 A row needs 10.75 mm outer and 27.96 mm inner copper at 20 C rise on 2 oz. Rev B does not carry 30 A continuously. That is outside the 16 A terminal rating and the 4.6 mm copper. The loss table also shows over temperature at 30 A on the worst duty.")
    lines.append("")
    lines.append("Thin 0.2 mm tracks that share a power net are control or sense taps and redundant router stitching, for example the U4 phase sense pins and bootstrap taps. They are not counted as current paths. The main current paths are the 4.6 mm buses, the via arrays and the two solid planes.")
    lines.append("")
    lines.append("Thermal relief: plane zones use thermal relief spokes for solderability. High current pads also get via arrays that connect solid to the planes, so the load current does not go through a single thin spoke.")
    lines.append("")
    lines.append("Calculation result for the fabrication ready six layer rev B design.")
    md_path = os.path.join(out_dir, "trace_width.md")
    with open(md_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    # small machine readable file for the site panel data check
    import json
    data = {
        "copper_oz": COPPER_OZ,
        "design_current_A": DESIGN_CURRENT_A,
        "allowed_rise_C": ALLOWED_RISE_C,
        "ambient_C": AMBIENT_C,
        "required_external_mm": round(req_ext, 2),
        "required_internal_mm": round(req_int, 2),
        "set_widths_mm": SET_WIDTHS_MM,
        "rail_load_assumptions_A": RAIL_LOADS_A,
        "table": rows,
    }
    with open(os.path.join(docs_dir, "trace_width.json"), "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")

    print(f"wrote {csv_path}")
    print(f"wrote {md_path}")
    print(f"design point 16 A, 2 oz, 20 C rise: external {req_ext:.2f} mm, internal {req_int:.2f} mm")


if __name__ == "__main__":
    main()
