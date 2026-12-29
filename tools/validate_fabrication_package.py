#!/usr/bin/env python3
"""Validate the rev B fabrication package from the committed design files.

Scripted checks that run anywhere with Python 3: copper layer count in the
PCB file, footprint and net counts, gerber set completeness (six copper
layers, mask, silkscreen, paste, edge cuts, drill), gerber zip matching the
loose files, BOM and pick and place presence, and schematic PDF presence.
ERC and DRC results from KiCad are recorded in the README (0 violations,
0 unconnected items); rerun them in KiCad or with kicad-cli when available:

    kicad-cli sch erc bldc-driver-board.kicad_sch
    kicad-cli pcb drc bldc-driver-board.kicad_pcb
"""

import csv
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_GERBERS = {
    "F_Cu": "top copper",
    "In1_Cu": "inner copper 1 (GND plane)",
    "In2_Cu": "inner copper 2 (signal)",
    "In3_Cu": "inner copper 3 (+24V plane)",
    "In4_Cu": "inner copper 4 (GND plane)",
    "B_Cu": "bottom copper",
    "F_Mask": "top solder mask",
    "B_Mask": "bottom solder mask",
    "F_Silkscreen": "top silkscreen",
    "B_Silkscreen": "bottom silkscreen",
    "F_Paste": "top paste",
    "B_Paste": "bottom paste",
    "Edge_Cuts": "board outline",
}


def main():
    failures = []
    lines = ["# Fabrication package validation", ""]

    pcb = (ROOT / "bldc-driver-board.kicad_pcb").read_text(encoding="utf-8", errors="replace")
    copper = sorted(set(re.findall(r'"((?:F|B|In\d)\.Cu)"', pcb)))
    lines.append(f"- Copper layers in PCB file: {len(copper)} ({', '.join(copper)})")
    if len(copper) != 6:
        failures.append(f"expected 6 copper layers, found {copper}")
    footprints = len(re.findall(r"\(footprint ", pcb))
    nets = len(set(re.findall(r'\(net (?:\d+ )?"([^"]+)"\)', pcb)))
    lines.append(f"- Footprints in PCB file: {footprints}")
    lines.append(f"- Named nets in PCB file: {nets}")

    hardware = ROOT / "docs" / "hardware"
    loose = {path.name for path in hardware.iterdir() if path.is_file()}
    for token, label in REQUIRED_GERBERS.items():
        present = any(token in name for name in loose)
        lines.append(f"- Gerber {label} ({token}): {'present' if present else 'MISSING'}")
        if not present:
            failures.append(f"missing gerber layer {token}")
    drill = [name for name in loose if name.endswith(".drl")]
    lines.append(f"- Drill file: {', '.join(drill) if drill else 'MISSING'}")
    if not drill:
        failures.append("missing drill file")

    with zipfile.ZipFile(ROOT / "docs" / "gerbers.zip") as archive:
        zipped = {Path(name).name for name in archive.namelist()}
    lines.append(f"- Gerber zip entries: {len(zipped)}, loose files: {len(loose)}, match: {zipped == loose}")
    if zipped != loose:
        failures.append(f"gerber zip and loose files differ: {sorted(zipped ^ loose)}")

    for relative in ("docs/bom.csv", "docs/pick_place.csv"):
        with open(ROOT / relative, newline="", encoding="utf-8") as handle:
            rows = list(csv.reader(handle))
        lines.append(f"- {relative}: {len(rows) - 1} data rows, header {rows[0][:4]}")
        if len(rows) < 2:
            failures.append(f"{relative} has no data rows")

    for relative in ("docs/schematic.pdf", "docs/schematic.png", "docs/render_top.png", "docs/render_bottom.png"):
        path = ROOT / relative
        size = path.stat().st_size if path.exists() else 0
        lines.append(f"- {relative}: {size} bytes")
        if size == 0:
            failures.append(f"{relative} missing or empty")

    lines.append("")
    if failures:
        lines.append("FAIL: " + "; ".join(failures))
    else:
        lines.append("PASS: six layer rev B fabrication package is complete and consistent.")
    report = "\n".join(lines) + "\n"
    (ROOT / "docs" / "fabrication_validation.md").write_text(report, encoding="utf-8")
    print(report)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
