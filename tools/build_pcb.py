#!/usr/bin/env python3
"""Generate the 6 layer rev B PCB for the BLDC Driver Board.

Run with KiCad's Python (pcbnew available):
  python3 tools/build_pcb.py

Rev B stack: F.Cu signal, In1.Cu solid GND, In2.Cu signal, In3.Cu solid +24V,
In4.Cu solid GND, B.Cu signal and wide power buses. The power widths come from
tools/trace_width.py. Planes connect to pads with thermal relief; via arrays
stitch high current pads to the planes.
"""
import heapq
import math
import os
import sys
import time
import random

import pcbnew as P

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import design_data as D  # noqa: E402
import trace_width as TWD  # noqa: E402

LIBDIR = os.path.join(ROOT, "lib", "bldc_driver.pretty")
OUT = os.environ.get("OUT_FILE", os.path.join(ROOT, "bldc-driver-board.kicad_pcb"))

BOARD_W, BOARD_H = 110.0, 90.0
COPPER_LAYERS = 6
F_CU, B_CU = P.F_Cu, P.B_Cu
IN1_CU, IN2_CU, IN3_CU, IN4_CU = P.In1_Cu, P.In2_Cu, P.In3_Cu, P.In4_Cu
GND_PLANES = (IN1_CU, IN4_CU)
POWER_PLANE = IN3_CU
SIG_LAYERS = (F_CU, IN2_CU, B_CU)
GRID = 0.25
NX, NY = int(BOARD_W / GRID) + 1, int(BOARD_H / GRID) + 1
CLEAR = 0.16
TW = 0.20          # routed signal track width
PW = 4.6           # external power width, from tools/trace_width.py (16 A, 2 oz, 20 C rise)
assert PW >= TWD.design_width_mm(external=True), "power width is below the IPC-2221 design point"
VIA_D = 0.5        # signal via (0.3 mm drill)
VIA_DRILL = 0.3
VIA_R = VIA_D / 2.0
MAX_HALF = TW / 2.0
F_ONLY = {
    "DRV_GHA", "DRV_GLA", "DRV_GHB", "DRV_GLB", "DRV_GHC", "DRV_GLC",
    "G_Q1", "G_Q2", "G_Q3", "G_Q4", "G_Q5", "G_Q6",
    "ISENSE_A_RAW", "ISENSE_B_RAW", "ISENSE_A", "ISENSE_B",
}

# ---------------------------------------------------------------- placement

TOP_POS = {
    "J1": (14.0, 25.0, 0), "Q7": (37.0, 20.0, 0), "D1": (37.0, 30.0, 0),
    "C1": (14.0, 43.0, 0), "C2": (14.0, 57.0, 0),
    "C3": (25.5, 56.5, 0), "C4": (31.0, 56.5, 0), "C5": (104.0, 60.5, 0), "C6": (33.0, 60.0, 0),
    "Q1": (54.0, 15.0, 0), "Q3": (72.0, 15.0, 0), "Q5": (90.0, 15.0, 0),
    "Q2": (54.0, 25.0, 180), "Q4": (72.0, 25.0, 180), "Q6": (90.0, 25.0, 180),
    "R19": (59.0, 36.5, 0), "R20": (77.0, 36.5, 0),
    "U4": (41.0, 41.0, 0), "U1": (26.0, 70.0, 0),
    "R7": (47.0, 9.5, 0), "R9": (65.0, 9.5, 0), "R11": (83.0, 9.5, 0),
    "R8": (54.0, 20.0, 0), "R10": (72.0, 20.0, 0), "R12": (90.0, 20.0, 0),
    "U2": (50.0, 63.0, 0), "L1": (63.0, 61.0, 0), "D2": (57.0, 71.0, 0), "C7": (72.0, 68.0, 0),
    "U3": (93.0, 64.0, 0), "C9": (83.0, 64.0, 0), "C10": (101.0, 64.0, 0),
    "Y1": (40.0, 75.5, 0), "SW1": (33.0, 82.0, 0),
    "J5": (91.0, 48.0, 0), "J2": (94.0, 74.0, 0), "J3": (67.0, 84.0, 90), "J4": (83.5, 84.0, 90),
    "R2": (84.0, 77.0, 0), "D3": (89.0, 77.0, 0),
    "TP1": (44.0, 14.0, 0), "TP2": (54.0, 77.0, 0), "TP3": (104.0, 72.0, 0), "TP4": (11.0, 84.0, 0),
    "H1": (5.0, 5.0, 0), "H2": (105.0, 5.0, 0), "H3": (5.0, 85.0, 0), "H4": (105.0, 85.0, 0),
}

BOTTOM_ORDER = [
    "R13", "R14", "R15", "R16", "R17", "R18",
    "C19", "C20", "C21", "C26", "C27", "C28", "C22", "C23", "C15", "C17", "C16", "C18",
    "C11", "C12", "C13", "C14", "C38", "R3", "R4", "R5", "R6", "R21", "R22", "C24",
    "C25", "R1", "C8", "C29", "C30", "R23", "C31", "C32", "C33", "C34", "C35", "C36",
    "C37", "C39", "R24", "R25", "R26", "R27", "R28", "R29",
]

BOTTOM_POS = {
    "R13": (65.0, 41.0),
    "R14": (79.0, 45.5),
    "R15": (58.0, 45.5),
    "R16": (72.0, 45.5),
    "R17": (72.0, 41.0),
    "R18": (65.0, 50.0),
    "C19": (72.0, 50.0),
    "C20": (79.0, 50.0),
    "C21": (86.0, 50.0),
    "C26": (58.0, 54.5),
    "C27": (65.0, 54.5),
    "C28": (72.0, 54.5),
    "C22": (79.0, 54.5),
    "C23": (86.0, 54.5),
    "C15": (4.6, 65.5),
    "C17": (10.0, 65.5),
    "C16": (14.9, 65.5),
    "C18": (4.8, 70.0),
    "C11": (9.5, 70.0),
    "C12": (13.5, 70.0),
    "C13": (6.0, 74.5),
    "C14": (10.0, 74.5),
    "C38": (13.5, 74.5),
    "R3": (6.0, 79.0),
    "R4": (10.0, 79.0),
    "R5": (13.5, 79.0),
    "R6": (45.5, 73.5),
    "R21": (50.5, 73.5),
    "R22": (45.5, 78.5),
    "C24": (50.5, 78.5),
    "C25": (82.0, 57.0),
    "R1": (86.0, 57.0),
    "C8": (82.0, 60.5),
    "C29": (86.0, 60.5),
    "C30": (96.0, 56.5),
    "R23": (100.5, 56.5),
    "C31": (8.0, 29.5),
    "C32": (58.0, 50.0),
    "C33": (19.0, 29.5),
    "C34": (8.0, 33.5),
    "C35": (65.0, 45.5),
    "C36": (58.0, 41.0),
    "C37": (60.0, 76.5),
    "C39": (66.0, 76.5),
    "R24": (72.0, 76.5),
    "R25": (78.0, 76.5),
    "R26": (60.0, 80.5),
    "R27": (66.0, 80.5),
    "R28": (72.0, 80.5),
    "R29": (78.0, 80.5),
}

SLOTS = []
# bottom bank 1: right of U4, left of J5 (top side is clear there)
for yy in (41.0, 45.5, 50.0, 54.5):
    for xx in (58.0, 65.0, 72.0, 79.0, 86.0):
        SLOTS.append((xx, yy))
# bottom bank 2: lower left
for yy in (65.5, 70.0, 74.5, 79.0):
    for xx in (6.0, 10.0, 13.5):
        SLOTS.append((xx, yy))
# bottom bank 3: between crystal and hall header
for yy in (73.5, 78.5):
    for xx in (45.5, 50.5):
        SLOTS.append((xx, yy))
# bottom bank 4: above the 3.3 V regulator
for yy in (57.0, 60.5):
    for xx in (82.0, 86.0):
        SLOTS.append((xx, yy))
# bottom bank 5: two parts near right edge below J5
for xx in (96.0, 100.5):
    SLOTS.append((xx, 56.5))
# bottom bank 6: left of C1
for yy in (29.5, 33.5):
    for xx in (8.0, 13.5, 19.0):
        SLOTS.append((xx, yy))
# bottom bank 7: above the hall and UART headers
for yy in (76.5, 80.5):
    for xx in (60.0, 66.0, 72.0, 78.0):
        SLOTS.append((xx, yy))

HOLES = [(p[0], p[1]) for p in TOP_POS.values() if False]
MOUNT_CENTERS = [(5.0, 5.0), (105.0, 5.0), (5.0, 85.0), (105.0, 85.0)]


def mm(v):
    return P.FromMM(v)


def V(x, y):
    return P.VECTOR2I(mm(x), mm(y))


# ---------------------------------------------------------------- board build

def add_outline(board):
    pts = [(0, 0), (BOARD_W, 0), (BOARD_W, BOARD_H), (0, BOARD_H)]
    for i in range(4):
        s = P.PCB_SHAPE(board)
        s.SetShape(P.SHAPE_T_SEGMENT)
        s.SetLayer(P.Edge_Cuts)
        s.SetWidth(mm(0.15))
        s.SetStart(V(*pts[i]))
        s.SetEnd(V(*pts[(i + 1) % 4]))
        board.Add(s)


def main():
    t0 = time.time()
    board = P.BOARD()
    board.SetCopperLayerCount(COPPER_LAYERS)
    add_outline(board)

    # nets
    netmap = {}
    for part in D.PARTS:
        for net in part["pins"].values():
            if net and net not in netmap:
                ni = P.NETINFO_ITEM(board, net)
                board.Add(ni)
                netmap[net] = ni

    parts_by_ref = {p["ref"]: p for p in D.PARTS}
    assert set(BOTTOM_ORDER) == {r for r in parts_by_ref if r not in TOP_POS}, (
        "bottom order mismatch", set(BOTTOM_ORDER) ^ {r for r in parts_by_ref if r not in TOP_POS})
    assert set(BOTTOM_POS) == set(BOTTOM_ORDER)
    assert len(BOTTOM_ORDER) <= len(SLOTS)

    footprints = {}
    for ref, part in parts_by_ref.items():
        fpname = part["fp"]
        fp = P.FootprintLoad(LIBDIR, fpname)
        if fp is None:
            raise SystemExit("missing footprint " + fpname)
        fp.SetFPID(P.LIB_ID("bldc_driver", fpname))
        fp.SetReference(ref)
        fp.SetValue(part["value"])
        bottom = False  # all parts are on the top side; bottom is routing and planes
        if ref in TOP_POS:
            x, y, rot = TOP_POS[ref]
        else:
            x, y = BOTTOM_POS[ref]
            rot = 0
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)
        if bottom:
            fp.SetLayer(B_CU)
            for pad in fp.Pads():
                ls = pad.GetLayerSet()
                newls = P.LSET()
                any_layer = False
                for src, dst in ((P.F_Cu, P.B_Cu), (P.F_Mask, P.B_Mask), (P.F_Paste, P.B_Paste),
                                 (P.F_Adhes, P.B_Adhes), (P.F_SilkS, P.B_SilkS)):
                    if ls.Contains(src):
                        newls.AddLayer(dst)
                        any_layer = True
                if any_layer:
                    pad.SetLayerSet(newls)
            layer_map = {
                P.F_SilkS: P.B_SilkS, P.F_CrtYd: P.B_CrtYd, P.F_Fab: P.B_Fab,
                P.F_Mask: P.B_Mask, P.F_Paste: P.B_Paste, P.F_Adhes: P.B_Adhes,
            }
            for item in fp.GraphicalItems():
                l = item.GetLayer()
                if l in layer_map:
                    item.SetLayer(layer_map[l])
            for txt in (fp.Reference(), fp.Value()):
                txt.SetLayer(P.B_SilkS)
                txt.SetMirrored(True)
        # pad nets
        for pad in fp.Pads():
            num = pad.GetNumber()
            net = part["pins"].get(num)
            if net:
                pad.SetNet(netmap[net])
        if part["sym"] in ("R", "C"):
            fp.Value().SetVisible(False)
            fp.Reference().SetTextSize(P.VECTOR2I(P.FromMM(0.8), P.FromMM(0.8)))
        if ref in ("D2", "J3", "J4"):
            rp = {"D2": (57.0, 73.8), "J3": (64.3, 84.0), "J4": (83.5, 81.0)}[ref]
            fp.Reference().SetPosition(V(*rp))
        if ref in ("R8", "R10", "R12"):
            rp = {"R8": (59.6, 20.0), "R10": (77.6, 20.0), "R12": (95.6, 20.0)}[ref]
            fp.Reference().SetPosition(V(*rp))
        footprints[ref] = fp

    print("placed footprints", len(footprints), "slots", len(SLOTS))

    # solid inner planes: In1 and In4 GND, In3 +24V. No signal traces on these layers.
    for layer, netname in ((IN1_CU, "GND"), (IN4_CU, "GND"), (IN3_CU, "+24V")):
        z = P.ZONE(board)
        z.SetLayer(layer)
        z.SetIslandRemovalMode(P.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetNet(netmap[netname])
        z.SetLocalClearance(mm(0.25))
        z.SetMinThickness(mm(0.25))
        z.SetPadConnection(P.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.3))
        z.SetThermalReliefSpokeWidth(mm(0.8))
        poly = z.Outline()
        poly.NewOutline()
        for x, y in [(0.5, 0.5), (BOARD_W - 0.5, 0.5), (BOARD_W - 0.5, BOARD_H - 0.5), (0.5, BOARD_H - 0.5)]:
            poly.Append(mm(x), mm(y))
        board.Add(z)

    # small helpers over board copper
    tracks = []
    vias = []

    def add_track(x1, y1, x2, y2, width, layer, netname, store=True):
        t = P.PCB_TRACK(board)
        t.SetStart(V(x1, y1))
        t.SetEnd(V(x2, y2))
        t.SetWidth(mm(width))
        t.SetLayer(layer)
        t.SetNet(netmap[netname])
        board.Add(t)
        if store:
            tracks.append((x1, y1, x2, y2, width, layer, netname))
        return t

    def add_via(x, y, netname, diameter=0.8, drill=0.4):
        v = P.PCB_VIA(board)
        v.SetPosition(V(x, y))
        v.SetDrill(mm(drill))
        v.SetWidth(mm(diameter))
        v.SetLayerPair(F_CU, B_CU)
        v.SetNet(netmap[netname])
        board.Add(v)
        vias.append((x, y, diameter, netname))
        return v

    # give every signal pad of the small top passives its own 0.5 mm via to
    # the inner signal layer, so a later track cannot close off the pad
    pad_via = {}
    for ref in BOTTOM_ORDER:
        fp = footprints[ref]
        part = parts_by_ref[ref]
        for pad in fp.Pads():
            num = pad.GetNumber()
            net = part["pins"].get(num)
            if not net or net in ("GND", "+24V") or not pad.GetLayerSet().Contains(F_CU):
                continue
            px, py = pad.GetPosition().x / 1e6, pad.GetPosition().y / 1e6
            px, py = round(px / GRID) * GRID, round(py / GRID) * GRID
            add_via(px, py, net, VIA_D, VIA_DRILL)
            pad_via[(ref, num)] = (px, py)

    def pad_box(pad):
        bb = pad.GetBoundingBox()
        return (bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6)

    def pad_layer(pad):
        ls = pad.GetLayerSet()
        if ls.Contains(F_CU):
            return F_CU
        if ls.Contains(B_CU):
            return B_CU
        return F_CU

    def is_pth(pad):
        return pad.GetAttribute() in (P.PAD_ATTRIB_PTH, P.PAD_ATTRIB_NPTH)

    def is_copper(pad):
        ls = pad.GetLayerSet()
        return ls.Contains(F_CU) or ls.Contains(B_CU)

    def all_pads():
        out = []
        for fp in board.GetFootprints():
            ref = fp.GetReference()
            for pad in fp.Pads():
                if is_copper(pad):
                    out.append((ref, pad))
        return out

    def seg_point_dist(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        if dx == 0 and dy == 0:
            return math.hypot(px - x1, py - y1)
        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

    def box_point(x, y, b, margin=0.0):
        return b[0] - margin <= x <= b[2] + margin and b[1] - margin <= y <= b[3] + margin

    def via_clear(x, y, net):
        if not (1.5 <= x <= BOARD_W - 1.5 and 1.5 <= y <= BOARD_H - 1.5):
            return False
        for hx, hy in MOUNT_CENTERS:
            if math.hypot(x - hx, y - hy) < 3.4:
                return False
        for ref, pad in all_pads():
            pn = pad.GetNetname()
            b = pad_box(pad)
            if pn == net:
                continue
            if box_point(x, y, b, 0.60):
                return False
        for (x1, y1, x2, y2, w, layer, tn) in tracks:
            if tn == net:
                continue
            if seg_point_dist(x, y, x1, y1, x2, y2) < 0.4 + w / 2.0 + CLEAR + 0.05:
                return False
        for (vx, vy, vd, vn) in vias:
            if vn == net:
                continue
            if math.hypot(x - vx, y - vy) < 1.0:
                return False
        return True

    def track_clear(x1, y1, x2, y2, width, net):
        if not (1.0 <= x1 <= BOARD_W - 1.0 and 1.0 <= y1 <= BOARD_H - 1.0 and
                1.0 <= x2 <= BOARD_W - 1.0 and 1.0 <= y2 <= BOARD_H - 1.0):
            return False
        for hx, hy in MOUNT_CENTERS:
            if seg_point_dist(hx, hy, x1, y1, x2, y2) < 2.6:
                return False
        n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 0.12) + 1)
        for i in range(n + 1):
            t = i / n
            px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            for ref, pad in all_pads():
                pn = pad.GetNetname()
                if pn == net:
                    continue
                if box_point(px, py, pad_box(pad), width / 2.0 + CLEAR + 0.03):
                    return False
            for (ax1, ay1, ax2, ay2, w, layer, tn) in tracks:
                if tn == net:
                    continue
                if seg_point_dist(px, py, ax1, ay1, ax2, ay2) < width / 2.0 + w / 2.0 + CLEAR + 0.03:
                    return False
            for (vx, vy, vd, vn) in vias:
                if vn == net:
                    continue
                if math.hypot(px - vx, py - vy) < width / 2.0 + vd / 2.0 + CLEAR + 0.03:
                    return False
        return True

    # Breakouts for U1 and U4 (fine pitch, 0.5 mm): a short F.Cu stub plus a
    # staggered 0.5 mm via next to every pin, then all routing happens on B.Cu.
    breakout = {}  # (ref, padnum) -> dict(stub, via, dir)
    for ref in ("U1", "U4"):
        fp = footprints[ref]
        cx, cy = fp.GetPosition().x / 1e6, fp.GetPosition().y / 1e6
        part = parts_by_ref[ref]
        # order pins along the side so the via stagger alternates by row
        pads = []
        for pad in fp.Pads():
            num = pad.GetNumber()
            net = part["pins"].get(num)
            if not net or num in ("", "57"):
                continue
            pads.append((pad, num, net))
        pads.sort(key=lambda t: (t[0].GetPosition().x, t[0].GetPosition().y))
        # side rows are ordered by position; use a counter per side
        side_count = {"L": 0, "R": 0, "T": 0, "B": 0}
        for pad, num, net in pads:
            px, py = pad.GetPosition().x / 1e6, pad.GetPosition().y / 1e6
            lx, ly = px - cx, py - cy
            if ref == "U4":
                side = "L" if lx < 0 else "R"
                ex, ey = (cx - 6.0 if side == "L" else cx + 6.0), py
                dx, dy = (-1 if side == "L" else 1), 0
            else:
                if abs(lx) > abs(ly):
                    side = "L" if lx < 0 else "R"
                    ex, ey = (19.5 if side == "L" else 32.5), py
                    dx, dy = (-1 if side == "L" else 1), 0
                else:
                    side = "T" if ly < 0 else "B"
                    ex, ey = px, (63.5 if side == "T" else 76.5)
                    dx, dy = 0, (-1 if side == "T" else 1)
            idx = side_count[side]
            side_count[side] += 1
            # spread the fanout vias over a staggered area so every via has
            # open B.Cu around it for its signal to leave
            if side == "L" and ref == "U4":
                vx, vy = cx - 6.5 - 0.5 * (idx % 13), ey
            elif side == "R" and ref == "U4":
                vx, vy = cx + 6.5 + 0.5 * (idx % 13), ey
            elif side == "L":
                vx, vy = 18.5 - 0.5 * (idx % 7), ey
            elif side == "R":
                vx, vy = 33.0 + 0.5 * (idx % 9), ey
            elif side == "T":
                vx, vy = ex, 63.0 - 0.5 * (idx % 4)
            else:
                vx, vy = ex, 77.0 + 0.5 * (idx % 4)
            add_track(px, py, ex, ey, 0.20, F_CU, net)
            add_track(ex, ey, vx, vy, 0.20, F_CU, net)
            add_via(vx, vy, net, VIA_D, VIA_DRILL)
            breakout[(ref, num)] = {"endpoint": (vx, vy), "via": (vx, vy), "stub": (ex, ey),
                                    "layer": B_CU, "dir": (dx, dy), "side": side, "ref": ref,
                                    "num": num, "net": net}

    print("breakouts", len(breakout))

    # ---------------------------------------------------------------- plane pad connections
    def connect_plane_pads():
        processed = set()
        for ref, pad in all_pads():
            net = pad.GetNetname()
            if net not in ("GND", "+24V") or is_pth(pad) or not net:
                continue
            key = (ref, pad.GetNumber(), round(pad.GetPosition().x / 1e6, 3), round(pad.GetPosition().y / 1e6, 3))
            if key in processed:
                continue
            b = pad_box(pad)
            px, py = (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0
            w, h = b[2] - b[0], b[3] - b[1]
            layer = pad_layer(pad)
            done = False

            # U1 / U4 fanout vias already land on the planes
            if ref in ("U1", "U4") and (ref, pad.GetNumber()) in breakout:
                processed.add(key)
                continue

            # high current pads get via arrays into the solid planes
            if ref in ("Q1", "Q3", "Q5") and pad.GetNumber() == "2" and w > 4.0:
                for ox, oy in ((-1.8, -1.5), (0.0, -1.5), (1.8, -1.5),
                               (-1.8, 1.5), (0.0, 1.5), (1.8, 1.5)):
                    add_via(px + ox, py + oy, net, 0.9, 0.5)
                done = True
            elif ref == "Q6" and pad.GetNumber() == "3":
                for ox in (-0.45, 0.45):
                    add_via(px + ox, py, net, 0.6, 0.3)
                done = True
            elif ref in ("R19", "R20") and pad.GetNumber() == "2" and max(w, h) > 2.0:
                # Shunt ground return: six 0.8/0.4 vias into In1/In4 GND, with
                # short 0.8 mm F.Cu stubs from the pad so the return does not
                # rely on the pad edge. Bottom row stays clear of PHASE_A.
                row = [(px - 1.15, py + 2.6), (px - 0.5, py + 2.6), (px + 0.15, py + 2.6),
                       (px - 1.15, py + 3.8), (px - 0.5, py + 3.8), (px + 0.15, py + 3.8)]
                for vx, vy in row:
                    add_via(vx, vy, net, 0.8, 0.4)
                for vx, vy in row:
                    add_track(px, py + 1.6, vx, vy, 0.8, layer, net)
                done = True
            elif ref == "Q7" and pad.GetNumber() == "3":
                done = True
            elif ref == "U4" and pad.GetNumber() == "57":
                for ox, oy in ((-0.8, -2.2), (0.8, -2.2), (-0.8, 0.0), (0.8, 0.0),
                               (-0.8, 2.2), (0.8, 2.2)):
                    add_via(px + ox, py + oy, net, 0.8, 0.4)
                done = True

            if not done:
                tw = max(0.35, min(0.6, min(w, h) * 0.45))
                r0 = max(w, h) / 2.0 + 0.95
                dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (0.707, 0.707), (0.707, -0.707), (-0.707, 0.707), (-0.707, -0.707)]
                for r in (r0, r0 + 0.55, r0 + 1.1, r0 + 1.65, r0 + 2.2):
                    for ux, uy in dirs:
                        vx, vy = px + ux * r, py + uy * r
                        if via_clear(vx, vy, net) and track_clear(px, py, vx, vy, tw, net):
                            add_track(px, py, vx, vy, tw, layer, net)
                            add_via(vx, vy, net)
                            done = True
                            break
                    if done:
                        break
            if not done:
                print("  WARN could not place plane via for", ref, pad.GetNumber(), net, f"({px:.2f},{py:.2f})")
            processed.add(key)

    # ---------------------------------------------------------------- rev B power buses
    def add_power_buses():
        # +24V_IN: J1 to Q7 drain tab, 4.6 mm B.Cu. The path goes below the
        # J1 GND pin and enters the Q7 tab from below, clear of Q7 gate and +24V.
        pts = [(14.0, 25.0), (14.0, 34.0), (38.26, 34.0), (38.26, 20.5)]
        for a, b in zip(pts, pts[1:]):
            add_track(a[0], a[1], b[0], b[1], PW, B_CU, "+24V_IN")
        for ox, oy in ((-1.6, -1.5), (0.0, -1.5), (1.6, -1.5),
                       (-1.6, 1.5), (0.0, 1.5), (1.6, 1.5)):
            add_via(38.26 + ox, 20.0 + oy, "+24V_IN", 0.9, 0.5)
        add_track(32.7, 20.0, 35.5, 20.0, 1.4, F_CU, "+24V_IN")

        # Q7 output +24V: short 4.6 mm B.Cu bus from the source lead to a
        # plane via cluster. The DPAK source lead is the local bottleneck.
        add_via(31.96, 22.28, "+24V", 0.6, 0.3)
        add_track(31.96, 22.28, 31.96, 26.8, PW, B_CU, "+24V")
        for ox, oy in ((-1.1, -0.9), (1.1, -0.9), (-1.1, 1.2), (1.1, 1.2), (0.0, 0.2)):
            add_via(31.96 + ox, 26.8 + oy, "+24V", 0.7, 0.4)

        # Phase buses, 4.6 mm B.Cu from the high-side source pin and the
        # low-side drain tab to J5. The three centerlines follow nested
        # quadratic curves from y=25 to y=48 so their horizontal spacing stays
        # at least 5.08 mm (the J5 pitch) the whole way; a sharp fan came
        # closer than 4.6 mm at the corners and shorted.
        phase_buses = [
            ("PHASE_A", (48.96, 17.28), (52.74, 25.0), 38.26, 91.0),
            ("PHASE_B", (66.96, 17.28), (70.74, 25.0), 25.34, 96.08),
            ("PHASE_C", (84.96, 17.28), (88.74, 25.0), 12.42, 101.16),
        ]
        for net, src, tab, shift, xpin in phase_buses:
            add_via(src[0], src[1], net, 0.8, 0.4)
            add_track(src[0], src[1] + 1.72, tab[0], tab[1], PW, B_CU, net)
            prev = tab
            for i in range(1, 24):
                y = 25.0 + i
                u = (y - 25.0) / 23.0
                x = xpin - shift * (1.0 - u) ** 2
                add_track(prev[0], prev[1], x, y, PW, B_CU, net)
                prev = (x, y)
            for ox, oy in ((-1.6, -1.5), (0.0, -1.5), (1.6, -1.5),
                           (-1.6, 1.5), (0.0, 1.5), (1.6, 1.5)):
                add_via(tab[0] + ox, tab[1] + oy, net, 0.8, 0.4)

        # Low side shunt feeds, 4.6 mm F.Cu from the FET source pin to the shunt
        # pad. The route clears the gate pad and the drain pin by coming up
        # first, then down beside the gate.
        sense_buses = [
            ("SENSE_A_L", [(59.04, 21.8), (59.04, 20.5), (63.0, 20.5), (63.0, 31.2), (56.04, 31.2), (56.04, 35.8)]),
            ("SENSE_B_L", [(77.04, 21.8), (77.04, 20.5), (81.0, 20.5), (81.0, 31.2), (74.04, 31.2), (74.04, 35.8)]),
        ]
        for net, pts in sense_buses:
            for a, b in zip(pts, pts[1:]):
                add_track(a[0], a[1], b[0], b[1], PW, F_CU, net)

        # Plane stitching vias. GND ties In1 and In4 together; +24V adds
        # parallel paths into In3 around the power stage and decoupling.
        for x, y in [(8, 8), (50, 8), (100, 8), (8, 55), (8, 82), (50, 82),
                     (100, 55), (100, 30), (60, 70), (75, 72), (30, 58),
                     (42, 31), (46, 34), (103, 10), (20, 50)]:
            if via_clear(x, y, "GND"):
                add_via(x, y, "GND", 0.9, 0.5)

    add_power_buses()
    connect_plane_pads()
    print("plane and power copper", len(tracks), len(vias), f"t={time.time()-t0:.1f}s")


    # ---------------------------------------------------------------- occupancy grids
    BLOCK = 255
    occ = {L: bytearray(NX * NY) for L in SIG_LAYERS}
    via_occ = bytearray(NX * NY)

    def gidx(ix, iy):
        return iy * NX + ix

    def apply_cell(grid, idx, netid):
        v = grid[idx]
        if v == 0 or v == netid:
            grid[idx] = netid
        else:
            grid[idx] = BLOCK

    def mark_circle(grid, x, y, radius, netid):
        ix0 = max(0, int((x - radius) / GRID))
        ix1 = min(NX - 1, int((x + radius) / GRID) + 1)
        iy0 = max(0, int((y - radius) / GRID))
        iy1 = min(NY - 1, int((y + radius) / GRID) + 1)
        r2 = radius * radius
        for iy in range(iy0, iy1 + 1):
            cy = iy * GRID
            for ix in range(ix0, ix1 + 1):
                cx = ix * GRID
                if (cx - x) ** 2 + (cy - y) ** 2 < r2:
                    apply_cell(grid, gidx(ix, iy), netid)

    def mark_segment(grid, x1, y1, x2, y2, radius, netid):
        length = math.hypot(x2 - x1, y2 - y1)
        n = max(1, int(length / (GRID * 0.5)) + 1)
        for i in range(n + 1):
            t = i / n
            mark_circle(grid, x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, radius, netid)

    def mark_rect(grid, b, margin, netid):
        x0, y0, x1, y1 = b[0] - margin, b[1] - margin, b[2] + margin, b[3] + margin
        ix0 = max(0, int(x0 / GRID))
        ix1 = min(NX - 1, int(x1 / GRID) + 1)
        iy0 = max(0, int(y0 / GRID))
        iy1 = min(NY - 1, int(y1 / GRID) + 1)
        for iy in range(iy0, iy1 + 1):
            cy = iy * GRID
            if not (y0 <= cy <= y1):
                continue
            for ix in range(ix0, ix1 + 1):
                cx = ix * GRID
                if x0 <= cx <= x1:
                    apply_cell(grid, gidx(ix, iy), netid)

    net_name = {v: k for k, v in ((name, i + 1) for i, name in enumerate(netmap.keys()))}
    net_id = {name: i + 1 for i, name in enumerate(netmap.keys())}

    # board edge and mounting holes
    for layer in SIG_LAYERS:
        g = occ[layer]
        for iy in range(NY):
            for ix in range(NX):
                x, y = ix * GRID, iy * GRID
                if x < 1.0 or x > BOARD_W - 1.0 or y < 1.0 or y > BOARD_H - 1.0:
                    g[gidx(ix, iy)] = BLOCK
    for hx, hy in MOUNT_CENTERS:
        for layer in SIG_LAYERS:
            mark_circle(occ[layer], hx, hy, 2.2, BLOCK)
        mark_circle(via_occ, hx, hy, 2.5, BLOCK)

    # pads
    for ref, pad in all_pads():
        pn = pad.GetNetname()
        nid = net_id.get(pn, BLOCK) if pn else BLOCK
        b = pad_box(pad)
        layers = list(SIG_LAYERS) if is_pth(pad) else [pad_layer(pad)]
        for layer in layers:
            mark_rect(occ[layer], b, 0.27, nid)
        mark_rect(via_occ, b, 0.42, nid)

    # tracks and vias already on the board (breakouts and plane connections)
    for (x1, y1, x2, y2, w, layer, pn) in tracks:
        nid = net_id[pn]
        mark_segment(occ[layer], x1, y1, x2, y2, w / 2.0 + TW / 2.0 + CLEAR + 0.01, nid)
        mark_segment(via_occ, x1, y1, x2, y2, w / 2.0 + VIA_R + CLEAR + 0.01, nid)
    for (vx, vy, vd, pn) in vias:
        nid = net_id[pn]
        for layer in SIG_LAYERS:
            mark_circle(occ[layer], vx, vy, vd / 2.0 + TW / 2.0 + CLEAR - 0.01, nid)
        mark_circle(via_occ, vx, vy, vd / 2.0 + VIA_R + CLEAR + 0.02, nid)

    print("occupancy built", f"t={time.time()-t0:.1f}s")

    # anchor definitions per net
    def anchor_cells_for_pad(ref, pad, netname):
        """Return list of (layer, ix, iy) anchor states and a set of group cells."""
        if (ref, pad.GetNumber()) in pad_via:
            vx, vy = pad_via[(ref, pad.GetNumber())]
            ix, iy = int(round(vx / GRID)), int(round(vy / GRID))
            if all(occ[L][gidx(ix, iy)] in (0, net_id[netname]) for L in SIG_LAYERS):
                states = [(L, ix, iy) for L in SIG_LAYERS]
                return states, set(states)
        if ref in ("U1", "U4"):
            num = pad.GetNumber()
            if (ref, num) in breakout:
                ex, ey = breakout[(ref, num)]["endpoint"]
                ix, iy = int(round(ex / GRID)), int(round(ey / GRID))
                if all(occ[L][gidx(ix, iy)] in (0, net_id[netname]) for L in SIG_LAYERS):
                    states = [(L, ix, iy) for L in SIG_LAYERS]
                    return states, set(states)
                # fallback to the F.Cu stub cell if the via cell is blocked
                sx, sy = breakout[(ref, num)]["stub"]
                six, siy = int(round(sx / GRID)), int(round(sy / GRID))
                if occ[F_CU][gidx(six, siy)] in (0, net_id[netname]):
                    return [(F_CU, six, siy)], {(F_CU, six, siy)}
            return [], set()
        layer = pad_layer(pad)
        b = pad_box(pad)
        px, py = (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0
        # candidate cells inside actual pad copper
        best = None
        ix0, ix1 = int(math.ceil(b[0] / GRID)), int(math.floor(b[2] / GRID))
        iy0, iy1 = int(math.ceil(b[1] / GRID)), int(math.floor(b[3] / GRID))
        for iy in range(max(0, iy0), min(NY - 1, iy1) + 1):
            for ix in range(max(0, ix0), min(NX - 1, ix1) + 1):
                if occ[layer][gidx(ix, iy)] not in (0, net_id[netname]):
                    continue
                d = (ix * GRID - px) ** 2 + (iy * GRID - py) ** 2
                if best is None or d < best[0]:
                    best = (d, ix, iy)
        if best is None:
            # allow nearest passable cell within 1 mm (for edge pads / round pads)
            cx, cy = int(round(px / GRID)), int(round(py / GRID))
            for r in range(1, 6):
                for dy in range(-r, r + 1):
                    for dx in range(-r, r + 1):
                        ix, iy = cx + dx, cy + dy
                        if 0 <= ix < NX and 0 <= iy < NY and occ[layer][gidx(ix, iy)] in (0, net_id[netname]):
                            d = dx * dx + dy * dy
                            if best is None or d < best[0]:
                                best = (d, ix, iy)
                if best:
                    break
        if best is None:
            return [], set()
        _, ix, iy = best
        states = [(layer, ix, iy)]
        group = {(layer, ix, iy)}
        if is_pth(pad):
            for other in SIG_LAYERS:
                if other != layer:
                    states.append((other, ix, iy))
                    group.add((other, ix, iy))
        return states, group

    # build pins for every net except planes
    pins_by_net = {}
    for ref, pad in all_pads():
        pn = pad.GetNetname()
        if not pn or pn in ("GND", "+24V"):
            continue
        states, group = anchor_cells_for_pad(ref, pad, pn)
        if not states:
            print("  WARN no anchor for", ref, pad.GetNumber(), pn)
            continue
        pins_by_net.setdefault(pn, []).append({"ref": ref, "pad": pad.GetNumber(), "states": states, "group": group,
                                               "pos": (states[0][1] * GRID, states[0][2] * GRID)})

    # initial connected copper from breakouts? handled via pins groups.

    # name generator expects enumerate order; keep consistent
    id_to_net = {i + 1: name for i, name in enumerate(netmap.keys())}

    def route_net(netname):
        nid = net_id[netname]
        pins = pins_by_net.get(netname, [])
        if len(pins) < 2:
            return True
        pins = sorted(pins, key=lambda p: (p["pos"][0], p["pos"][1]))
        root = pins[0]
        connected = set(root["group"])
        remaining = pins[1:]
        total_new = 0
        while remaining:
            # choose pin nearest to connected bbox centre (cheap ordering)
            xs = [c[1] for c in connected]
            ys = [c[2] for c in connected]
            cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
            remaining.sort(key=lambda p: (p["pos"][0] - cx * GRID) ** 2 + (p["pos"][1] - cy * GRID) ** 2)
            pin = remaining.pop(0)
            if any(s in connected for s in pin["group"]):
                continue
            # bbox of goals
            gminx = min(c[1] for c in connected)
            gmaxx = max(c[1] for c in connected)
            gminy = min(c[2] for c in connected)
            gmaxy = max(c[2] for c in connected)

            def h(ix, iy):
                dx = gminx - ix if ix < gminx else (ix - gmaxx if ix > gmaxx else 0)
                dy = gminy - iy if iy < gminy else (iy - gmaxy if iy > gmaxy else 0)
                return (max(dx, dy) * 10 + min(dx, dy) * 4)

            start_states = [s for s in pin["states"] if occ[s[0]][gidx(s[1], s[2])] in (0, nid)]
            if not start_states:
                print("  FAIL", netname, pin["ref"], pin["pad"], "start blocked")
                return False
            openh = []
            gscore = {}
            parent = {}
            for s in start_states:
                layer, ix, iy = s
                gscore[s] = 0
                heapq.heappush(openh, (h(ix, iy), 0, layer, ix, iy))
            found = None
            closed = set()
            while openh:
                f, g, layer, ix, iy = heapq.heappop(openh)
                state = (layer, ix, iy)
                if state in closed:
                    continue
                closed.add(state)
                if state in connected:
                    found = state
                    break
                grid = occ[layer]
                # 8 directions
                for dx, dy, cost in ((1, 0, 10), (-1, 0, 10), (0, 1, 10), (0, -1, 10),
                                     (1, 1, 14), (1, -1, 14), (-1, 1, 14), (-1, -1, 14)):
                    nx, ny = ix + dx, iy + dy
                    if not (0 <= nx < NX and 0 <= ny < NY):
                        continue
                    idx = gidx(nx, ny)
                    if grid[idx] not in (0, nid):
                        continue
                    if barrier[idx]:
                        continue
                    if zone_grid[idx] != 255:
                        z = ZONES[zone_grid[idx]]
                        if nid not in z["allowed"]:
                            continue
                    cost2 = cost
                    if zone_grid[idx] != 255:
                        z = ZONES[zone_grid[idx]]
                        if z["perp"] == "h" and dy != 0:
                            cost2 += 6
                        elif z["perp"] == "v" and dx != 0:
                            cost2 += 6
                    if protect[idx] and nid not in protect_net.get(idx, ()):
                        cost2 += int(os.environ.get("PROT_COST", "150"))
                    if dx and dy:
                        if occ[layer][gidx(ix + dx, iy)] not in (0, nid) or occ[layer][gidx(ix, iy + dy)] not in (0, nid):
                            continue
                        if zone_grid[gidx(ix + dx, iy)] != 255 and nid not in ZONES[zone_grid[gidx(ix + dx, iy)]]["allowed"]:
                            continue
                        if zone_grid[gidx(ix, iy + dy)] != 255 and nid not in ZONES[zone_grid[gidx(ix, iy + dy)]]["allowed"]:
                            continue
                    ns = (layer, nx, ny)
                    if ns in closed:
                        continue
                    ng = g + cost2
                    if ng < gscore.get(ns, 1 << 60):
                        gscore[ns] = ng
                        parent[ns] = state
                        heapq.heappush(openh, (ng + h(nx, ny), ng, layer, nx, ny))
                # via
                idx = gidx(ix, iy)
                if via_occ[idx] in (0, nid):
                    for other in SIG_LAYERS:
                        if other == layer:
                            continue
                        if occ[other][idx] in (0, nid):
                            ns = (other, ix, iy)
                            if ns not in closed:
                                ng = g + int(os.environ.get("VIA_COST", "10"))
                                if ng < gscore.get(ns, 1 << 60):
                                    gscore[ns] = ng
                                    parent[ns] = state
                                    heapq.heappush(openh, (ng + h(ix, iy), ng, other, ix, iy))
            if found is None:
                gs = list(connected)[:6]
                g0 = gs[0]
                nb = [[occ[g0[0]][gidx(g0[1] + dx, g0[2] + dy)] for dx in (-1, 0, 1)] for dy in (-1, 0, 1)]
                s0 = start_states[0]
                snb = [[occ[s0[0]][gidx(s0[1] + dx, s0[2] + dy)] for dx in (-1, 0, 1)] for dy in (-1, 0, 1)]
                print("  FAIL no path", netname, pin["ref"], pin["pad"], "closed", len(closed),
                      "start", start_states, "start_nb", snb, "goals", gs,
                      "goal_occ", [(s[0], occ[s[0]][gidx(s[1], s[2])]) for s in gs], "nid", nid,
                      "goal_nb", nb, "pins", [(p["ref"], p["pad"], p["pos"]) for p in pins])
                return False
            # reconstruct
            path = []
            cur = found
            while cur is not None:
                path.append(cur)
                cur = parent.get(cur)
            path.reverse()
            # emit tracks and vias
            nnew = 0
            placed_vias = set()
            k = 0
            while k < len(path):
                layer, ix, iy = path[k]
                j = k + 1
                prev_dx = prev_dy = None
                while j < len(path) and path[j][0] == layer:
                    dx = path[j][1] - path[j - 1][1]
                    dy = path[j][2] - path[j - 1][2]
                    if prev_dx is None:
                        prev_dx, prev_dy = dx, dy
                    elif (dx, dy) != (prev_dx, prev_dy):
                        break
                    j += 1
                end = path[j - 1]
                if (end[1], end[2]) != (ix, iy):
                    x1, y1 = ix * GRID, iy * GRID
                    x2, y2 = end[1] * GRID, end[2] * GRID
                    add_track(x1, y1, x2, y2, TW, layer, netname)
                    mark_segment(occ[layer], x1, y1, x2, y2, TW / 2.0 + TW / 2.0 + CLEAR + 0.01, nid)
                    mark_segment(via_occ, x1, y1, x2, y2, TW / 2.0 + VIA_R + CLEAR + 0.01, nid)
                    for q in range(k, j):
                        connected.add(path[q])
                    nnew += 1
                else:
                    connected.add(path[k])
                if j < len(path) and path[j][0] != layer:
                    vx, vy = path[j][1] * GRID, path[j][2] * GRID
                    if (round(vx, 3), round(vy, 3)) not in placed_vias:
                        placed_vias.add((round(vx, 3), round(vy, 3)))
                        add_via(vx, vy, netname, VIA_D, VIA_DRILL)
                        mark_circle(via_occ, vx, vy, VIA_R + VIA_R + CLEAR + 0.01, nid)
                        nnew += 1
                    for l2 in SIG_LAYERS:
                        mark_circle(occ[l2], vx, vy, VIA_R + TW / 2.0 + CLEAR - 0.01, nid)
                    connected.add(path[j])
                    k = j
                elif j < len(path):
                    # same layer, direction turns at path[j]; the next run
                    # starts at path[j-1] so the corner is shared and no
                    # grid step is lost
                    k = j - 1
                else:
                    k = j
            connected.update(pin["group"])
            total_new += nnew
        return True

    # escape corridors for the fine pitch fanouts: only the nets with a pin
    # in a corridor may route on F.Cu inside it, and sideways moves cost more
    ZONES = []
    zone_grid = bytearray([255]) * (NX * NY)

    def add_zone(name, x0, y0, x1, y1, perpendicular):
        allowed = set()
        for (ref, num), bi in breakout.items():
            ex, ey = bi["via"]
            if x0 <= ex <= x1 and y0 <= ey <= y1:
                net = parts_by_ref[ref]["pins"].get(num)
                if net:
                    allowed.add(net_id[net])
        zid = len(ZONES)
        ZONES.append({"name": name, "allowed": allowed, "perp": perpendicular})
        ix0, ix1 = int(round(x0 / GRID)), int(round(x1 / GRID))
        iy0, iy1 = int(round(y0 / GRID)), int(round(y1 / GRID))
        for yy in range(iy0, iy1 + 1):
            for xx in range(ix0, ix1 + 1):
                if 0 <= xx < NX and 0 <= yy < NY:
                    zone_grid[gidx(xx, yy)] = zid

    add_zone("U4_left", 26.0, 33.25, 36.0, 48.25, "h")
    add_zone("U4_right", 46.0, 33.25, 56.0, 48.25, "h")
    add_zone("U1_left", 15.0, 66.75, 20.0, 73.25, "h")
    add_zone("U1_right", 32.0, 66.75, 39.0, 73.25, "h")
    add_zone("U1_bottom", 21.5, 76.25, 32.0, 79.0, "v")
    add_zone("U1_top", 21.0, 59.0, 31.0, 63.75, "v")
    print("zones", [(z["name"], len(z["allowed"])) for z in ZONES])

    # keepout ring: inside the IC fanout boxes only the side escape zones may
    # be used, so a routed net cannot slip through a gap and wall a fanout in
    barrier = bytearray(NX * NY)

    # soft protection around every IC fanout via so other nets do not wall it in
    protect = bytearray(NX * NY)
    protect_net = {}
    for (r, num), bi in breakout.items():
        pn = parts_by_ref[r]["pins"].get(num)
        if not pn:
            continue
        vx, vy = bi["via"]
        ix, iy = int(round(vx / GRID)), int(round(vy / GRID))
        pnid = net_id[pn]
        for yy in range(iy - 5, iy + 6):
            for xx in range(ix - 5, ix + 6):
                if 0 <= xx < NX and 0 <= yy < NY and (xx - ix) ** 2 + (yy - iy) ** 2 <= 25:
                    idx = gidx(xx, yy)
                    protect[idx] = 1
                    protect_net.setdefault(idx, set()).add(pnid)
    own_protect_cells = {}

    # route order: rails first, then everything else by pin count/spread
    names = [n for n in pins_by_net if len(pins_by_net[n]) >= 2]
    rails = {"+5V", "+3V3", "+24V_IN"}
    def score(n):
        pins = pins_by_net[n]
        span = max(p["pos"][0] for p in pins) - min(p["pos"][0] for p in pins)
        span += max(p["pos"][1] for p in pins) - min(p["pos"][1] for p in pins)
        sides = set()
        for p in pins:
            bi = breakout.get((p["ref"], p["pad"]))
            if bi and bi.get("ref") == "U1":
                sides.add(bi["side"])
        prio = set(filter(None, os.environ.get("PRIORITY", "").split(",")))
        if n in prio:
            tier = -1
        elif n in F_ONLY:
            tier = -2
        elif n in rails:
            tier = int(os.environ.get("RAIL_TIER", "2"))
        elif sides & {"L", "T"}:
            tier = 0
        elif any(p["ref"] in ("U1", "U4") for p in pins):
            tier = 1
        else:
            tier = 3
        return (tier, -len(pins), span)
    random.seed(int(os.environ.get("SEED", "1")))
    names.sort(key=lambda n: (score(n)[0], random.random() if os.environ.get("SHUFFLE") else score(n)[2], score(n)[2]))
    failed = []
    for i, n in enumerate(names):
        ok = route_net(n)
        if not ok:
            failed.append(n)
        print(f"route {i+1}/{len(names)} {n}: {'ok' if ok else 'FAIL'} ({len(pins_by_net[n])} pins)")
    print("routing done failed:", failed, f"t={time.time()-t0:.1f}s")

    # drop duplicate vias placed on the same spot by two connection passes
    seen_v = set()
    removed_v = 0
    for t in list(board.GetTracks()):
        if isinstance(t, P.PCB_VIA):
            key = (t.GetNetname(), round(t.GetPosition().x / 1e6, 3), round(t.GetPosition().y / 1e6, 3))
            if key in seen_v:
                board.Remove(t)
                removed_v += 1
            else:
                seen_v.add(key)
    print("duplicate vias removed", removed_v)
    # drop unused fanout vias on signal nets: a via must touch copper on two
    # or more layers (tracks or pads) to join layers; otherwise it is redundant
    segs = [t for t in board.GetTracks() if not isinstance(t, P.PCB_VIA)]
    pads_all = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            pn = pad.GetNetname()
            if not pn:
                continue
            bb = pad.GetBoundingBox()
            ls = pad.GetLayerSet()
            pads_all.append((pn, bb.GetLeft() / 1e6 - 0.02, bb.GetTop() / 1e6 - 0.02,
                             bb.GetRight() / 1e6 + 0.02, bb.GetBottom() / 1e6 + 0.02,
                             ls.Contains(F_CU), ls.Contains(B_CU), pad.GetAttribute() in (P.PAD_ATTRIB_PTH, P.PAD_ATTRIB_NPTH)))
    removed_d = 0
    for t in list(board.GetTracks()):
        if not isinstance(t, P.PCB_VIA):
            continue
        vn = t.GetNetname()
        if vn in ("GND", "+24V"):
            continue
        vx, vy = t.GetPosition().x / 1e6, t.GetPosition().y / 1e6
        tl = set()
        for sg in segs:
            if sg.GetNetname() != vn:
                continue
            sx1, sy1 = sg.GetStart().x / 1e6, sg.GetStart().y / 1e6
            sx2, sy2 = sg.GetEnd().x / 1e6, sg.GetEnd().y / 1e6
            if seg_point_dist(vx, vy, sx1, sy1, sx2, sy2) < sg.GetWidth() / 1e6 / 2.0 + 0.25:
                tl.add(sg.GetLayer())
        for (pn, x0, y0, x1, y1, has_f, has_b, is_th) in pads_all:
            if pn == vn and x0 <= vx <= x1 and y0 <= vy <= y1:
                if has_f or is_th:
                    tl.add(F_CU)
                if has_b or is_th:
                    tl.add(B_CU)
                if is_th:
                    tl.add(IN1_CU)
        if len(tl) < 2:
            board.Remove(t)
            removed_d += 1
    print("dangling vias removed", removed_d)

    # prune dead-end signal track stubs whose free end touches no pad, via or
    # another track of the same net. Keep power and plane nets untouched.
    for _ in range(4):
        removed_s = 0
        cur_segs = [t for t in board.GetTracks() if not isinstance(t, P.PCB_VIA)]
        cur_vias = [(t.GetNetname(), t.GetPosition().x / 1e6, t.GetPosition().y / 1e6)
                    for t in board.GetTracks() if isinstance(t, P.PCB_VIA)]
        for sg in list(cur_segs):
            sn = sg.GetNetname()
            if sn in ("GND", "+24V", "+24V_IN", "PHASE_A", "PHASE_B", "PHASE_C",
                      "SENSE_A_L", "SENSE_B_L", "+5V", "+3V3"):
                continue
            ends = [(sg.GetStart().x / 1e6, sg.GetStart().y / 1e6),
                    (sg.GetEnd().x / 1e6, sg.GetEnd().y / 1e6)]
            dead = False
            for i in (0, 1):
                ex, ey = ends[i]
                on_pad = False
                for (pn, x0, y0, x1, y1, has_f, has_b, is_th) in pads_all:
                    if pn == sn and x0 <= ex <= x1 and y0 <= ey <= y1:
                        on_pad = True
                        break
                if on_pad:
                    continue
                if any(vn == sn and abs(vx - ex) < 0.06 and abs(vy - ey) < 0.06 for vn, vx, vy in cur_vias):
                    continue
                touching = False
                for s2 in cur_segs:
                    if s2 is sg or s2.GetNetname() != sn:
                        continue
                    for p in (s2.GetStart(), s2.GetEnd()):
                        if abs(p.x / 1e6 - ex) < 0.06 and abs(p.y / 1e6 - ey) < 0.06:
                            touching = True
                            break
                    if touching:
                        break
                    if seg_point_dist(ex, ey, s2.GetStart().x / 1e6, s2.GetStart().y / 1e6,
                                      s2.GetEnd().x / 1e6, s2.GetEnd().y / 1e6) <= s2.GetWidth() / 1e6 / 2.0 + 0.08:
                        touching = True
                        break
                if not touching:
                    dead = True
                    break
            if dead:
                board.Remove(sg)
                removed_s += 1
        if not removed_s:
            break
    print("dangling track stubs removed", removed_s)
    # DRV_OCTW breakout stub overlapping the router track from (35.0,36.25)
    # to (34.0,36.25): remove the redundant 0.5 mm segment so its free end
    # does not show as a dangling track.
    for sg in list(board.GetTracks()):
        if isinstance(sg, P.PCB_VIA) or sg.GetNetname() != "DRV_OCTW" or sg.GetLayer() != F_CU:
            continue
        e1 = (round(sg.GetStart().x / 1e6, 1), round(sg.GetStart().y / 1e6, 1))
        e2 = (round(sg.GetEnd().x / 1e6, 1), round(sg.GetEnd().y / 1e6, 1))
        if {e1, e2} == {(35.0, 36.2), (34.5, 36.2)} or {e1, e2} == {(35.0, 36.3), (34.5, 36.3)}:
            board.Remove(sg)

    # revision mark on the top silkscreen
    rev = P.PCB_TEXT(board)
    rev.SetText("REV B")
    rev.SetLayer(P.F_SilkS)
    rev.SetPosition(V(92.0, 88.0))
    rev.SetTextSize(P.VECTOR2I(mm(1.4), mm(1.4)))
    rev.SetTextThickness(mm(0.25))
    try:
        rev.SetHorizJustify(P.GR_TEXT_H_ALIGN_CENTER)
    except Exception:
        pass
    board.Add(rev)

    P.ZONE_FILLER(board).Fill(board.Zones())
    P.SaveBoard(OUT, board)
    print("saved", OUT, os.path.getsize(OUT), "tracks", len(tracks), "vias", len(vias))


if __name__ == "__main__":
    main()
