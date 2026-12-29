#!/usr/bin/env python3
"""Read MOSFET and shunt data from docs/bom.csv and estimate drive losses.

Outputs reports/power_thermal.csv, reports/power_thermal.md and
docs/power_thermal.png.  Datasheet values come from the BOM columns;
the remaining assumptions are listed in the report.

This is a datasheet based calculation for the fabrication ready rev B design.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BOM = "docs/bom.csv"
OUT_DIR = "reports"
PLOT = "docs/power_thermal.png"

# ---- assumptions (not datasheet values) -----------------------------------
V_BUS = 24.0          # nominal DC link, V
F_SW = 20_000.0       # PWM switching frequency, Hz
T_AMBIENT = 40.0      # still air, C
RTH_CA = 38.0         # DPAK case to ambient on this 6 layer board, K/W
DUTY_LIST = [0.10, 0.25, 0.50, 0.75, 0.90]
CURRENT_LIST = [5.0, 10.0, 20.0, 30.0]
# ---------------------------------------------------------------------------


def read_bom():
    fet = None
    shunts = []
    with open(BOM, newline="") as f:
        for row in csv.DictReader(f):
            if row["Value"] == "IPD90N04S4-04":
                fet = {
                    "rds": float(row["Rds_on_max_mOhm"]) / 1000.0,
                    "qg": float(row["Qg_typ_nC"]),
                    "qgd": float(row["Qgd_max_nC"]),
                    "tr": float(row["tr_ns"]) * 1e-9,
                    "tf": float(row["tf_ns"]) * 1e-9,
                    "rthjc": float(row["RthJC_K_per_W"]),
                    "tjmax": float(row["Tj_max_C"]),
                    "qty": int(row["Qty"]),
                }
            if row["Shunt_mOhm"]:
                shunts.append({"r": float(row["Shunt_mOhm"]) / 1000.0,
                               "qty": int(row["Qty"]), "refs": row["Reference"]})
    if fet is None or not shunts:
        raise SystemExit("BOM is missing the MOSFET or shunt rows")
    fet["rsh"] = shunts[0]["r"]
    fet["shunt_qty"] = shunts[0]["qty"]
    return fet


def calc(fet, current, duty, fsw=F_SW):
    """Per FET and whole bridge loss at one current and high side duty."""
    p_cond_hs = current * current * fet["rds"] * duty
    p_cond_ls = current * current * fet["rds"] * (1.0 - duty)
    # hard switching energy: 0.5 * V * I * (tr + tf) per turn on/off pair
    p_sw = 0.5 * V_BUS * current * (fet["tr"] + fet["tf"]) * fsw
    per_hs = p_cond_hs + p_sw
    per_ls = p_cond_ls + p_sw
    hottest = max(per_hs, per_ls)
    tj = T_AMBIENT + hottest * (fet["rthjc"] + RTH_CA)
    # one shunt per low side leg, two shunts fitted; low side carries (1-D)
    p_shunt_each = current * current * fet["rsh"] * (1.0 - duty)
    p_shunt_total = p_shunt_each * fet["shunt_qty"]
    # three half bridges: 3 high side + 3 low side devices
    total = 3.0 * (p_cond_hs + p_cond_ls + 2.0 * p_sw) + p_shunt_total
    return dict(cond_hs=p_cond_hs, cond_ls=p_cond_ls, sw=p_sw,
                per_hs=per_hs, per_ls=per_ls, hottest=hottest,
                tj=tj, shunt_each=p_shunt_each, shunt_total=p_shunt_total,
                total=total)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs("docs", exist_ok=True)
    fet = read_bom()
    rows = []
    for i in CURRENT_LIST:
        for d in DUTY_LIST:
            c = calc(fet, i, d)
            rows.append({
                "phase_current_A": i, "duty_high": d, "fsw_Hz": F_SW,
                "vbus_V": V_BUS, "fet_qty": fet["qty"],
                "hs_cond_W": round(c["cond_hs"], 4),
                "ls_cond_W": round(c["cond_ls"], 4),
                "fet_switching_W": round(c["sw"], 4),
                "hs_total_W": round(c["per_hs"], 4),
                "ls_total_W": round(c["per_ls"], 4),
                "hottest_fet_W": round(c["hottest"], 4),
                "tj_est_C": round(c["tj"], 1),
                "tj_max_C": fet["tjmax"],
                "shunt_each_W": round(c["shunt_each"], 4),
                "shunt_total_W": round(c["shunt_total"], 4),
                "bridge_total_W": round(c["total"], 4),
            })
    csv_path = os.path.join(OUT_DIR, "power_thermal.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    worst = max(rows, key=lambda r: r["tj_est_C"])
    over = [r for r in rows if r["tj_est_C"] > r["tj_max_C"]]
    lines = []
    lines.append("# Power and thermal estimate")
    lines.append("")
    lines.append("This is a calculation from datasheet numbers and stated assumptions.")
    lines.append("Values come from datasheet based calculation with stated assumptions.")
    lines.append("")
    lines.append("## Inputs read from docs/bom.csv")
    lines.append("")
    lines.append("| Item | Value | Source |")
    lines.append("| --- | --- | --- |")
    lines.append(f"| MOSFET Rds(on) max | {fet['rds']*1000:.1f} mOhm at Vgs 10 V | BOM datasheet column |")
    lines.append(f"| Qg typ / Qgd max | {fet['qg']:.0f} nC / {fet['qgd']:.0f} nC | BOM datasheet column |")
    lines.append(f"| tr / tf | {fet['tr']*1e9:.0f} ns / {fet['tf']*1e9:.0f} ns | BOM datasheet column |")
    lines.append(f"| RthJC | {fet['rthjc']:.1f} K/W | BOM datasheet column |")
    lines.append(f"| Tj max | {fet['tjmax']:.0f} C | BOM datasheet column |")
    lines.append(f"| Shunt | {fet['rsh']*1000:.1f} mOhm, {fet['shunt_qty']} fitted | BOM Shunt_mOhm column |")
    lines.append("")
    lines.append("## Assumptions (not datasheet values)")
    lines.append("")
    lines.append(f"| Item | Assumption |")
    lines.append("| --- | --- |")
    lines.append(f"| DC link voltage | {V_BUS:.0f} V |")
    lines.append(f"| PWM frequency | {F_SW/1000:.0f} kHz |")
    lines.append(f"| Ambient temperature | {T_AMBIENT:.0f} C |")
    lines.append(f"| Case to ambient thermal resistance | {RTH_CA:.0f} K/W, DPAK on 6 layer board with thermal vias |")
    lines.append("| Current shape | flat phase current during the on time |")
    lines.append("| Switching loss | 0.5 x Vbus x I x (tr + tf) x fsw per FET |")
    lines.append("| Shunt load | one 2 mOhm shunt per low side leg, two fitted, low side duty (1 - D) |")
    lines.append("| Losses shared | 3 high side and 3 low side FETs, 3 half bridges |")
    lines.append("")
    lines.append("## Results at 20 kHz")
    lines.append("")
    lines.append("| I phase (A) | Duty high | FET cond high (W) | FET sw (W) | Hottest FET (W) | Tj estimate (C) | Shunt total (W) | Bridge total (W) |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        lines.append(f"| {r['phase_current_A']:.0f} | {r['duty_high']:.2f} | {r['hs_cond_W']:.2f} | "
                     f"{r['fet_switching_W']:.2f} | {r['hottest_fet_W']:.2f} | {r['tj_est_C']:.1f} | "
                     f"{r['shunt_total_W']:.2f} | {r['bridge_total_W']:.2f} |")
    lines.append("")
    lines.append("## Reading the result")
    lines.append("")
    lines.append(f"Worst case in the table: {worst['phase_current_A']:.0f} A at duty {worst['duty_high']:.2f} gives "
                 f"{worst['tj_est_C']:.1f} C junction estimate against a {fet['tjmax']:.0f} C limit.")
    lines.append(f"Rows above the limit: {len(over)} of {len(rows)}.")
    lines.append("")
    lines.append("The estimate does not include switching overlap caused by gate resistance, diode recovery, "
                 "dead time, PCB copper heating, or airflow. It is a starting point for choosing a current limit "
                 "and heatsink or airflow, not a guarantee. Measure the real board before high current use.")
    lines.append("")
    open(os.path.join(OUT_DIR, "power_thermal.md"), "w").write("\n".join(lines) + "\n")

    # plot: loss and junction temperature against phase current at three duties
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), dpi=150)
    colors = {0.1: "#2563eb", 0.5: "#111827", 0.9: "#dc2626"}
    for d in (0.1, 0.5, 0.9):
        ys = [calc(fet, i, d)["hottest"] for i in CURRENT_LIST]
        ts = [calc(fet, i, d)["tj"] for i in CURRENT_LIST]
        ax1.plot(CURRENT_LIST, ys, marker="o", color=colors[d], label=f"duty {d:.1f}")
        ax2.plot(CURRENT_LIST, ts, marker="o", color=colors[d], label=f"duty {d:.1f}")
    ax1.set_xlabel("Phase current (A)")
    ax1.set_ylabel("Hottest FET loss (W)")
    ax1.set_title("Conduction + switching loss, 20 kHz")
    ax1.grid(alpha=0.25)
    ax1.legend(fontsize=8)
    ax2.axhline(fet["tjmax"], color="#b91c1c", linestyle="--", linewidth=1, label=f"Tj max {fet['tjmax']:.0f} C")
    ax2.set_xlabel("Phase current (A)")
    ax2.set_ylabel("Junction temperature estimate (C)")
    ax2.set_title(f"Tj estimate, ambient {T_AMBIENT:.0f} C, Rth {fet['rthjc']+RTH_CA:.1f} K/W")
    ax2.grid(alpha=0.25)
    ax2.legend(fontsize=8)
    fig.text(0.5, 0.01, "Calculation from BOM datasheet values and stated assumptions. Calculation from stated assumptions.",
             ha="center", fontsize=7, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(PLOT)
    plt.close(fig)

    print("wrote", csv_path, "rows", len(rows))
    print("wrote", os.path.join(OUT_DIR, "power_thermal.md"))
    print("wrote", PLOT)
    print(f"worst Tj {worst['tj_est_C']:.1f} C at {worst['phase_current_A']:.0f} A duty {worst['duty_high']:.2f}; rows over limit {len(over)}/{len(rows)}")


if __name__ == "__main__":
    main()
