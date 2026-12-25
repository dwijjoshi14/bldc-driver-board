#!/usr/bin/env python3
"""Export the BOM CSV from the single design data table.

The BOM carries the MOSFET and shunt datasheet columns that
tools/power_check.py reads, so the loss script has one saved source.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_data as D

# datasheet numbers for the parts used in the loss and thermal calculation
# (see README for source and conditions)
PARTS_EXTRA = {
    "IPD90N04S4-04": {
        "Rds_on_max_mOhm": "4.1", "Vgs_test_V": "10", "Qg_typ_nC": "33",
        "Qgd_max_nC": "12", "td_on_ns": "10", "tr_ns": "11",
        "td_off_ns": "9", "tf_ns": "11", "RthJC_K_per_W": "2.1",
        "Tj_max_C": "175", "Vds_max_V": "40", "Id_max_A": "90",
    },
}
SHUNT_REFS = {"R19", "R20"}

rows = {}
for p in D.PARTS:
    mpn = p.get("mpn", "")
    key = (p.get("value", ""), mpn, p.get("mfr", ""), p.get("fp", ""), p.get("desc", ""))
    rows.setdefault(key, []).append(p["ref"])

cols = ["Reference", "Qty", "Value", "MPN", "Manufacturer", "Footprint", "Description",
        "Rds_on_max_mOhm", "Vgs_test_V", "Qg_typ_nC", "Qgd_max_nC", "td_on_ns", "tr_ns",
        "td_off_ns", "tf_ns", "RthJC_K_per_W", "Tj_max_C", "Vds_max_V", "Id_max_A",
        "Shunt_mOhm"]
out = []
for key, refs in sorted(rows.items(), key=lambda kv: (kv[0][0], kv[0][1])):
    value, mpn, mfr, fp, desc = key
    row = {c: "" for c in cols}
    row.update({"Reference": " ".join(refs), "Qty": str(len(refs)), "Value": value,
                "MPN": mpn, "Manufacturer": mfr, "Footprint": fp, "Description": desc})
    if value in PARTS_EXTRA:
        row.update(PARTS_EXTRA[value])
    if set(refs) & SHUNT_REFS:
        row["Shunt_mOhm"] = "2.0"
    out.append(row)

os.makedirs("docs", exist_ok=True)
with open("docs/bom.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(out)
print("wrote docs/bom.csv rows", len(out), "parts", sum(int(r["Qty"]) for r in out))
