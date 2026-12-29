#!/usr/bin/env python3
"""Generate the BLDC Driver Board symbol library, schematic and project files.

Run from the project root:  python3 tools/build_schematic.py
Requires only the Python standard library.
"""
import json
import os
import shutil
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import design_data as D  # noqa: E402

NS = uuid.UUID("40b8f4f1-7a57-4e5f-a101-b1dc00000001")


def U(tag):
    return str(uuid.uuid5(NS, tag))


def snap(v):
    return round(round(v / 1.27) * 1.27, 3)


def fmt(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def q(s):
    return str(s).replace("\\", "\\\\").replace('"', '\\"')


# ------------------------------------------------------------ symbol drawings

def graphics_for(name, spec):
    w, h = spec["w"], spec["h"]
    if name in ("R", "L"):
        return f'(rectangle (start {fmt(-w/2)} {fmt(-h/2)}) (end {fmt(w/2)} {fmt(h/2)}) (stroke (width 0.254) (type default)) (fill (type none)))'
    if name == "C":
        return (
            '(polyline (pts (xy -0.762 1.27) (xy -0.762 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy 0.762 1.27) (xy 0.762 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))'
        )
    if name == "CP":
        return (
            '(polyline (pts (xy -1.016 1.905) (xy -1.016 -1.905)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy 1.016 1.905) (xy 1.016 -1.905)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy -2.286 1.905) (xy -0.508 1.905)) (stroke (width 0.15) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy -1.397 2.794) (xy -1.397 1.016)) (stroke (width 0.15) (type default)) (fill (type none)))'
        )
    if name in ("D_ZENER", "D_SCHOTTKY", "LED"):
        g = (
            '(polyline (pts (xy 1.27 1.27) (xy 1.27 -1.27) (xy -0.762 0) (xy 1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy -0.762 1.27) (xy -0.762 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))'
        )
        if name == "D_ZENER":
            g += '\n      (polyline (pts (xy -0.254 1.27) (xy -0.762 1.27) (xy -0.762 -1.27) (xy -1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))'
        if name == "D_SCHOTTKY":
            g += '\n      (polyline (pts (xy -0.762 1.27) (xy -1.27 1.27) (xy -1.27 -1.27) (xy -0.254 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))'
        if name == "LED":
            g += (
                '\n      (polyline (pts (xy 0.508 1.905) (xy 1.27 2.667)) (stroke (width 0.15) (type default)) (fill (type none)))'
                '\n      (polyline (pts (xy 1.524 1.905) (xy 2.286 2.667)) (stroke (width 0.15) (type default)) (fill (type none)))'
            )
        return g
    if name in ("Q_NMOS", "Q_PMOS"):
        letter = "N" if name == "Q_NMOS" else "P"
        return (
            f'(rectangle (start {fmt(-w/2)} {fmt(-h/2)}) (end {fmt(w/2)} {fmt(h/2)}) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            f'      (text "{letter}" (at 0 0 0) (effects (font (size 1.27 1.27))))'
        )
    if name == "CRYSTAL4":
        return (
            f'(rectangle (start {fmt(-w/2)} {fmt(-h/2)}) (end {fmt(w/2)} {fmt(h/2)}) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy -1.016 1.27) (xy -1.016 -1.27)) (stroke (width 0.2) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy 1.016 1.27) (xy 1.016 -1.27)) (stroke (width 0.2) (type default)) (fill (type none)))'
        )
    if name == "SW":
        return (
            f'(rectangle (start {fmt(-w/2)} {fmt(-h/2)}) (end {fmt(w/2)} {fmt(h/2)}) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy -1.27 0) (xy 1.27 0.762)) (stroke (width 0.2) (type default)) (fill (type none)))'
        )
    if name == "TP":
        return '(circle (center 0 0) (radius 1.016) (stroke (width 0.254) (type default)) (fill (type none)))'
    if name == "MOUNT":
        return '(circle (center 0 0) (radius 1.27) (stroke (width 0.254) (type default)) (fill (type none)))'
    # rectangular box for ICs and connectors
    return f'(rectangle (start {fmt(-w/2)} {fmt(-h/2)}) (end {fmt(w/2)} {fmt(h/2)}) (stroke (width 0.254) (type default)) (fill (type none)))'


def pin_angle(side):
    return {"L": 0, "R": 180, "T": 270, "B": 90}[side]


def pin_length(name, spec, side):
    if name == "TP":
        return 1.524
    if name in ("R", "C", "CP", "L", "D_ZENER", "D_SCHOTTKY", "LED", "SW"):
        return 1.27
    return 2.54


def symbol_text(lib_name, inst_name, spec, ref_prefix, value_default, desc, default_fp=""):
    """Return one KiCad symbol definition string (without library wrapper)."""
    show_names = spec["show_names"]
    show_numbers = spec["show_numbers"]
    lines = [f'    (symbol "{inst_name}"']
    if not show_numbers:
        lines.append("      (pin_numbers (hide yes))")
    if show_names:
        lines.append("      (pin_names (offset 0.762))")
    else:
        lines.append("      (pin_names (offset 0))")
    lines.append("      (exclude_from_sim no) (in_bom yes) (on_board yes) (in_pos_files yes)")
    w, h = spec["w"], spec["h"]
    props = [
        ("Reference", ref_prefix, True, (-w / 2, h / 2 + 2.54)),
        ("Value", value_default, True, (-w / 2, -h / 2 - 2.54)),
        ("Footprint", default_fp, False, (0, 0)),
        ("Datasheet", "~", False, (0, 0)),
        ("Description", desc, False, (0, 0)),
    ]
    for pname, val, visible, (px, py) in props:
        hide = "" if visible else " (hide yes)"
        lines.append(
            f'      (property "{pname}" "{q(val)}" (at {fmt(px)} {fmt(py)} 0) (show_name no) (do_not_autoplace no){hide} '
            f'(effects (font (size 1.27 1.27))))'
        )
    unit = inst_name.split(":")[-1] if ":" not in inst_name else inst_name.split(":")[-1]
    base = unit
    lines.append(f'      (symbol "{base}_0_1"')
    lines.append("      " + graphics_for(lib_name, spec))
    lines.append("      )")
    lines.append(f'      (symbol "{base}_1_1"')
    for num, pname, x, y, side in spec["pins"]:
        plen = pin_length(lib_name, spec, side)
        if lib_name == "TP":
            plen = 1.524
        lines.append(
            f'        (pin passive line (at {fmt(x)} {fmt(y)} {pin_angle(side)}) (length {fmt(plen)}) '
            f'(name "{q(pname if show_names else "~")}" (effects (font (size 1.27 1.27)))) '
            f'(number "{num}" (effects (font (size 1.27 1.27)))))'
        )
    lines.append("      )")
    lines.append("      (embedded_fonts no)")
    lines.append("    )")
    return "\n".join(lines)


def build_library():
    out = ['(kicad_symbol_lib', '  (version 20251024)', '  (generator "kicad_symbol_editor")',
           '  (generator_version "10.0")']
    meta = {
        "R": ("R", "R", "Resistor"), "C": ("C", "C", "Capacitor"), "CP": ("C", "CP", "Polarized capacitor"),
        "L": ("L", "L", "Inductor"), "D_ZENER": ("D", "D_Zener", "Zener diode"),
        "D_SCHOTTKY": ("D", "D_Schottky", "Schottky diode"), "LED": ("D", "LED", "Light emitting diode"),
        "Q_NMOS": ("Q", "Q_NMOS", "N-channel MOSFET"), "Q_PMOS": ("Q", "Q_PMOS", "P-channel MOSFET"),
        "CRYSTAL4": ("Y", "Crystal_GND24", "4 pin crystal"), "SW": ("SW", "SW", "Push button switch"),
        "TP": ("TP", "TestPoint", "Test point"), "XT60": ("J", "Conn_01x02", "2 pin power connector"),
        "SWD_10": ("J", "SWD_10", "10 pin SWD header"), "HDR_06": ("J", "Conn_01x06", "6 pin header"),
        "HDR_04": ("J", "Conn_01x04", "4 pin header"), "HDR_03": ("J", "Screw_Terminal_01x03", "3 pin terminal block"),
        "LM2596": ("U", "LM2596S-5.0", "5 V 3 A step down regulator"),
        "AMS1117": ("U", "AMS1117-3.3", "3.3 V 1 A linear regulator"),
        "STM32": ("U", "STM32F103C8T6", "Arm Cortex-M3 MCU"),
        "DRV8301": ("U", "DRV8301DCAR", "Three phase gate driver"),
        "MOUNT": ("H", "MountingHole", "Mounting hole"),
    }
    for name, spec in D.SYMBOLS.items():
        prefix, val, desc = meta[name]
        out.append(symbol_text(name, name, spec, prefix, val, desc))
    out.append(")")
    os.makedirs(os.path.join(ROOT, "lib"), exist_ok=True)
    with open(os.path.join(ROOT, "lib", "bldc_driver.kicad_sym"), "w") as f:
        f.write("\n".join(out) + "\n")


# ------------------------------------------------------------ layout

LAYOUT = {
    # power input and protection
    "J1": (40.64, 45.72), "Q7": (76.2, 45.72), "D1": (111.76, 45.72), "R1": (76.2, 71.12),
    "C1": (40.64, 88.9), "C2": (40.64, 106.68), "C3": (86.36, 88.9), "C4": (86.36, 106.68),
    "C5": (86.36, 124.46), "C6": (132.08, 88.9),
    # 5 V buck and 3.3 V LDO
    "U2": (165.1, 45.72), "D2": (213.36, 45.72), "L1": (243.84, 45.72),
    "C7": (213.36, 71.12), "C8": (243.84, 71.12), "R2": (165.1, 88.9), "D3": (195.58, 88.9),
    "U3": (228.6, 116.84), "C9": (165.1, 137.16), "C10": (205.74, 137.16), "C39": (241.3, 137.16),
    # gate driver and support
    "R3": (215.9, 190.5), "R4": (215.9, 208.28), "R5": (215.9, 226.06), "R6": (215.9, 243.84),
    "U4": (289.56, 265.43),
    "C11": (165.1, 342.9), "C12": (200.66, 342.9), "C13": (236.22, 342.9), "C14": (271.78, 342.9), "C15": (307.34, 342.9),
    "C16": (165.1, 363.22), "C17": (200.66, 363.22), "C18": (236.22, 363.22), "C22": (271.78, 363.22), "C23": (307.34, 363.22),
    "C38": (231.14, 322.58),
    # MCU support
    "U1": (76.2, 213.36),
    "Y1": (76.2, 281.94), "C29": (30.48, 281.94), "C30": (116.84, 281.94),
    "R23": (152.4, 190.5), "C31": (152.4, 208.28), "SW1": (152.4, 226.06),
    "R24": (40.64, 304.8), "R25": (76.2, 304.8),
    "C32": (165.1, 269.24), "C33": (198.12, 269.24),
    "C34": (165.1, 287.02), "C35": (198.12, 287.02),
    "C36": (165.1, 304.8), "C37": (198.12, 304.8),
    "H1": (30.48, 381.0), "H2": (63.5, 381.0), "H3": (96.52, 381.0), "H4": (129.54, 381.0),
    # connectors
    "J2": (482.6, 203.2), "J3": (482.6, 248.92), "J4": (482.6, 287.02), "J5": (482.6, 322.58),
    "TP1": (391.16, 365.76), "TP2": (429.26, 365.76), "TP3": (467.36, 365.76), "TP4": (505.46, 365.76),
    "R26": (384.81, 220.98), "R27": (384.81, 238.76), "R28": (384.81, 256.54), "R29": (384.81, 274.32),
}

COL = {"A": 330.2, "B": 434.34, "C": 538.48}
for i, ph in enumerate("ABC"):
    x = COL[ph]
    qh, ql = f"Q{2*i+1}", f"Q{2*i+2}"
    gh, gl = f"R{7+2*i}", f"R{8+2*i}"
    pdh, pdl = f"R{13+2*i}", f"R{14+2*i}"
    cb = f"C{19+i}"
    LAYOUT.update({
        qh: (x, 45.72), ql: (x, 88.9),
        gh: (x - 40.64, 45.72), gl: (x - 40.64, 88.9),
        pdh: (x + 25.4, 45.72), pdl: (x + 25.4, 88.9),
        cb: (x - 25.4, 68.58),
    })
LAYOUT.update({
    "R19": (COL["A"], 116.84), "R21": (COL["A"], 135.89), "C24": (COL["A"], 154.94),
    "R20": (COL["B"], 116.84), "R22": (COL["B"], 135.89), "C25": (COL["B"], 154.94),
    "C26": (COL["C"], 116.84), "C27": (COL["C"], 135.89), "C28": (COL["C"], 154.94),
})

TITLES = [
    ("POWER INPUT AND REVERSE PROTECTION", (15.24, 15.24)),
    ("5 V BUCK AND 3.3 V LDO", (160.02, 15.24)),
    ("THREE HALF BRIDGE POWER STAGE", (289.56, 15.24)),
    ("MICROCONTROLLER", (25.4, 165.1)),
    ("GATE DRIVER DRV8301", (264.16, 213.36)),
    ("CONNECTORS AND TEST POINTS", (429.26, 165.1)),
    ("MCU DECOUPLING", (152.4, 255.27)),
    ("DRIVER SUPPORT", (152.4, 330.2)),
    ("MOUNTING HOLES", (25.4, 365.76)),
]


def out_vec(side):
    return {"L": (-1, 0), "R": (1, 0), "T": (0, -1), "B": (0, 1)}[side]


def label_angle_justify(side):
    if side == "L":
        return 180, "(justify right bottom)"
    if side == "R":
        return 0, "(justify left bottom)"
    if side == "T":
        return 90, "(justify left bottom)"
    return 270, "(justify right bottom)"


def build_schematic():
    missing = [p["ref"] for p in D.PARTS if p["ref"] not in LAYOUT]
    extra = [r for r in LAYOUT if r not in {p["ref"] for p in D.PARTS}]
    if missing or extra:
        raise SystemExit(f"layout mismatch missing={missing} extra={extra}")

    # library table and embedded lib symbols
    embedded = []
    meta = {
        "R": ("R", "R", "Resistor"), "C": ("C", "C", "Capacitor"), "CP": ("C", "CP", "Polarized capacitor"),
        "L": ("L", "L", "Inductor"), "D_ZENER": ("D", "D_Zener", "Zener diode"),
        "D_SCHOTTKY": ("D", "D_Schottky", "Schottky diode"), "LED": ("D", "LED", "Light emitting diode"),
        "Q_NMOS": ("Q", "Q_NMOS", "N-channel MOSFET"), "Q_PMOS": ("Q", "Q_PMOS", "P-channel MOSFET"),
        "CRYSTAL4": ("Y", "Crystal_GND24", "4 pin crystal"), "SW": ("SW", "SW", "Push button switch"),
        "TP": ("TP", "TestPoint", "Test point"), "XT60": ("J", "Conn_01x02", "2 pin power connector"),
        "SWD_10": ("J", "SWD_10", "10 pin SWD header"), "HDR_06": ("J", "Conn_01x06", "6 pin header"),
        "HDR_04": ("J", "Conn_01x04", "4 pin header"), "HDR_03": ("J", "Screw_Terminal_01x03", "3 pin terminal block"),
        "LM2596": ("U", "LM2596S-5.0", "5 V 3 A step down regulator"),
        "AMS1117": ("U", "AMS1117-3.3", "3.3 V 1 A linear regulator"),
        "STM32": ("U", "STM32F103C8T6", "Arm Cortex-M3 MCU"),
        "DRV8301": ("U", "DRV8301DCAR", "Three phase gate driver"),
        "MOUNT": ("H", "MountingHole", "Mounting hole"),
    }
    for name, spec in D.SYMBOLS.items():
        prefix, val, desc = meta[name]
        embedded.append(symbol_text(name, f"bldc_driver:{name}", spec, prefix, val, desc))

    root_uuid = U("root-sheet")
    body = []
    body.append("(kicad_sch")
    body.append("  (version 20250610)")
    body.append('  (generator "eeschema")')
    body.append('  (generator_version "10.0")')
    body.append(f'  (uuid "{root_uuid}")')
    body.append('  (paper "A2")')
    body.append('  (title_block (title "BLDC Driver Board") (date "2026-12-25") (rev "B")')
    body.append('    (comment 1 "Three phase BLDC motor driver, STM32F103C8T6 + DRV8301, 24 V input")')
    body.append('    (comment 2 "Designed for 24 V, 20 A peak phase current. Six layer rev B, fabrication ready."))')
    body.append("  (lib_symbols")
    body.extend(embedded)
    body.append("  )")

    # block titles
    for i, (txt, (tx, ty)) in enumerate(TITLES):
        body.append(f'  (text "{q(txt)}" (exclude_from_sim no) (at {fmt(snap(tx))} {fmt(snap(ty))} 0) '
                    f'(effects (font (size 2.0 2.0) (bold yes)) (justify left bottom)) (uuid "{U("title"+str(i))}"))')

    # pin level items
    nets = {}
    for part in D.PARTS:
        ref = part["ref"]
        spec = D.SYMBOLS[part["sym"]]
        sym_pins = {p[0] for p in spec["pins"]}
        given = set(part["pins"].keys())
        if sym_pins != given:
            raise SystemExit(f"{ref}: symbol pins {sorted(sym_pins)} != part map {sorted(given)}")
        cx, cy = LAYOUT[ref]
        cx, cy = snap(cx), snap(cy)
        for num, pname, sx, sy, side in spec["pins"]:
            px, py = round(cx + sx, 3), round(cy - sy, 3)
            net = part["pins"][num]
            if net is None:
                body.append(f'  (no_connect (at {fmt(px)} {fmt(py)}) (uuid "{U(ref+"_nc_"+num)}"))')
                continue
            nets.setdefault(net, []).append((ref, num))
            dx, dy = out_vec(side)
            ex, ey = round(px + 2.54 * dx, 3), round(py + 2.54 * dy, 3)
            body.append(f'  (wire (pts (xy {fmt(px)} {fmt(py)}) (xy {fmt(ex)} {fmt(ey)})) '
                        f'(stroke (width 0) (type default)) (uuid "{U(ref+"_w_"+num)}"))')
            ang, just = label_angle_justify(side)
            body.append(f'  (label "{q(net)}" (at {fmt(ex)} {fmt(ey)} {ang}) (fields_autoplaced yes) '
                        f'(effects (font (size 1.27 1.27)) {just}) (uuid "{U(ref+"_l_"+num)}"))')

    # symbols
    for part in D.PARTS:
        ref = part["ref"]
        spec = D.SYMBOLS[part["sym"]]
        cx, cy = snap(LAYOUT[ref][0]), snap(LAYOUT[ref][1])
        w, h = spec["w"], spec["h"]
        name = part["sym"]

        # property positions
        if name in ("Q_NMOS", "Q_PMOS"):
            rpos, vpos = (cx + 5.08, cy - 6.35), (cx + 5.08, cy - 3.81)
            rjust, vjust = "left", "left"
        elif name == "CRYSTAL4":
            rpos, vpos = (cx, cy - 16.51), (cx, cy + 15.24)
            rjust, vjust = "center", "center"
        elif name in ("TP",):
            rpos, vpos = (cx, cy - 3.81), (cx, cy + 3.81)
            rjust, vjust = "center", "center"
        elif name in ("STM32", "DRV8301", "LM2596", "AMS1117", "XT60", "SWD_10", "HDR_06", "HDR_04", "HDR_03"):
            rpos, vpos = (cx - w / 2.0, cy - h / 2.0 - 5.08), (cx - w / 2.0, cy - h / 2.0 - 2.54)
            rjust, vjust = "left", "left"
        elif name == "MOUNT":
            rpos, vpos = (cx, cy - 4.699), (cx, cy + 4.318)
            rjust, vjust = "center", "center"
        else:
            rpos, vpos = (cx, cy - h / 2.0 - 2.54), (cx, cy + h / 2.0 + 2.54)
            rjust, vjust = "center", "center"

        body.append("  (symbol")
        body.append(f'    (lib_id "bldc_driver:{name}")')
        body.append(f'    (at {fmt(cx)} {fmt(cy)} 0)')
        body.append("    (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)")
        body.append(f'    (uuid "{U("sym_"+ref)}")')
        rj = "" if rjust == "center" else f" (justify {rjust})"
        vj = "" if vjust == "center" else f" (justify {vjust})"
        body.append(f'    (property "Reference" "{q(ref)}" (at {fmt(snap(rpos[0]))} {fmt(snap(rpos[1]))} 0) '
                    f'(effects (font (size 1.27 1.27)){rj}))')
        body.append(f'    (property "Value" "{q(part["value"])}" (at {fmt(snap(vpos[0]))} {fmt(snap(vpos[1]))} 0) '
                    f'(effects (font (size 1.27 1.27)){vj}))')
        body.append(f'    (property "Footprint" "{q("bldc_driver:" + part["fp"])}" (at {fmt(cx)} {fmt(cy)} 0) '
                    f'(effects (font (size 1.27 1.27)) (hide yes)))')
        body.append(f'    (property "Datasheet" "~" (at {fmt(cx)} {fmt(cy)} 0) '
                    f'(effects (font (size 1.27 1.27)) (hide yes)))')
        body.append(f'    (property "Description" "{q(part["desc"])}" (at {fmt(cx)} {fmt(cy)} 0) '
                    f'(effects (font (size 1.27 1.27)) (hide yes)))')
        body.append(f'    (property "MPN" "{q(part["mpn"])}" (at {fmt(cx)} {fmt(cy)} 0) '
                    f'(effects (font (size 1.27 1.27)) (hide yes)))')
        body.append(f'    (property "Manufacturer" "{q(part["mfr"])}" (at {fmt(cx)} {fmt(cy)} 0) '
                    f'(effects (font (size 1.27 1.27)) (hide yes)))')
        for num, pname, sx, sy, side in spec["pins"]:
            body.append(f'    (pin "{num}" (uuid "{U(ref+"_pin_"+num)}"))')
        body.append(f'    (instances (project "{D.PROJECT}" (path "/{root_uuid}" (reference "{ref}") (unit 1))))')
        body.append("  )")

    body.append('  (sheet_instances (path "/" (page "1")))')
    body.append(")")
    with open(os.path.join(ROOT, "bldc-driver-board.kicad_sch"), "w") as f:
        f.write("\n".join(body) + "\n")

    # report nets
    bad = {k: v for k, v in nets.items() if len(v) < 2}
    print(f"symbols: {len(D.PARTS)}, nets: {len(nets)}, single pin nets: {bad}")
    with open(os.path.join(ROOT, "tools", "nets_report.txt"), "w") as f:
        for k in sorted(nets):
            f.write(f"{k}: " + ", ".join(f"{r}.{p}" for r, p in sorted(nets[k])) + "\n")


def write_tables_and_project():
    with open(os.path.join(ROOT, "sym-lib-table"), "w") as f:
        f.write('(sym_lib_table\n  (version 7)\n  (lib (name "bldc_driver")(type "KiCad")(uri "${KIPRJMOD}/lib/bldc_driver.kicad_sym")(options "")(descr "BLDC Driver Board symbols"))\n)\n')
    with open(os.path.join(ROOT, "fp-lib-table"), "w") as f:
        f.write('(fp_lib_table\n  (version 7)\n  (lib (name "bldc_driver")(type "KiCad")(uri "${KIPRJMOD}/lib/bldc_driver.pretty")(options "")(descr "BLDC Driver Board footprints"))\n)\n')

    # copy footprints
    dst = os.path.join(ROOT, "lib", "bldc_driver.pretty")
    os.makedirs(dst, exist_ok=True)
    src_base = "/tmp/kicad/AppDir/share/kicad/footprints"
    if os.path.isdir(src_base):
        for name, rel in D.FOOTPRINT_FILES:
            src = os.path.join(src_base, rel)
            if not os.path.exists(src):
                print("WARNING missing footprint source", rel)
                continue
            shutil.copyfile(src, os.path.join(dst, name + ".kicad_mod"))
    print("footprints in lib:", len(os.listdir(dst)))

    proj = {
        "board": {"design_settings": {"rules": {}}},
        "meta": {"filename": "bldc-driver-board.kicad_pro", "version": 3},
        "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
        "net_settings": {"classes": [{"name": "Default", "clearance": 0.15, "track_width": 0.2, "via_diameter": 0.5, "via_drill": 0.3}]},
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
    }
    with open(os.path.join(ROOT, "bldc-driver-board.kicad_pro"), "w") as f:
        json.dump(proj, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    build_library()
    write_tables_and_project()
    build_schematic()
