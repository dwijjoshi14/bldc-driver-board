#!/usr/bin/env python3
"""Plot the power and thermal calculation against duty cycle.

    python3 tools/power_check.py       # refresh reports/power_thermal.csv
    python3 tools/plot_thermal_calc.py

Reads reports/power_thermal.csv and writes docs/power_thermal_duty.png.

This is a hand calculation, not a measurement and not a simulation of
the routed board. The board is the six layer rev B design, fabrication ready,
assembled or tested. Inputs are the datasheet values in docs/bom.csv
plus the assumptions printed on the figure, the biggest of which is the
assumed 38 K/W case to ambient figure. The 30 A rows are shown to mark
where the estimate runs out; the design point is 16 A, set by the motor
terminal rating, and 30 A continuous is not claimed.
"""

import csv
import pathlib
import sys
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "reports" / "power_thermal.csv"
OUT = ROOT / "docs" / "power_thermal_duty.png"


def main() -> int:
    if not DATA.exists():
        print(f"missing {DATA}, run tools/power_check.py first",
              file=sys.stderr)
        return 1
    with DATA.open(newline="") as handle:
        rows = list(csv.DictReader(handle))

    by_current = defaultdict(list)
    for row in rows:
        by_current[float(row["phase_current_A"])].append(row)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharex=True)
    for current, group in sorted(by_current.items()):
        group.sort(key=lambda r: float(r["duty_high"]))
        duty = [float(r["duty_high"]) for r in group]
        label = f"{current:g} A phase"
        if current == 30.0:
            label += " (not claimed, past the 16 A terminal)"
        axes[0].plot(duty, [float(r["tj_est_C"]) for r in group],
                     marker="o", label=label)
        axes[1].plot(duty, [float(r["bridge_total_W"]) for r in group],
                     marker="o", label=label)

    axes[0].axhline(175, color="#b42318", linestyle="--", linewidth=1.0)
    axes[0].annotate("Tj max 175 C (datasheet)", xy=(0.11, 178),
                     fontsize=8, color="#b42318")
    axes[0].set_xlabel("high side duty")
    axes[0].set_ylabel("hottest FET junction estimate (C)")
    axes[0].set_title("Junction temperature estimate", loc="left",
                      fontsize=10)

    axes[1].set_xlabel("high side duty")
    axes[1].set_ylabel("bridge loss estimate (W)")
    axes[1].set_title("Total bridge loss estimate", loc="left",
                      fontsize=10)

    for ax in axes:
        ax.grid(True, color="#d8dce2", linewidth=0.6)
        ax.legend(frameon=False, fontsize=8, loc="center", bbox_to_anchor=(0.5, 0.32))
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)

    fig.suptitle(
        "Power and thermal hand calculation, rev B calculation or "
        "measured\n24 V bus, 20 kHz, 40 C ambient, assumed 38 K/W case "
        "to ambient, datasheet Rds(on) from docs/bom.csv",
        fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(OUT, dpi=160)
    print(f"wrote {OUT.relative_to(ROOT)} from {len(rows)} table rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
