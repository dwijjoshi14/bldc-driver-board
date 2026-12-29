#!/usr/bin/env python3
"""Bench measurement uncertainty budgets for the rev B driver board.

These are calculated uncertainty budgets, not measurements. Input values come
from the BOM and datasheets where noted, and from stated instrument assumptions
where marked. The six layer rev B design is fabrication ready.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"

# Fixed board values.
SHUNT_OHM = 0.002
SHUNT_TOL_PCT = 1.0          # BOM: Susumu KRL3216T4-M-R002-F-T1, 1 percent
AMP_GAIN = 10.0              # DRV8301 G1 setting in the budget
AMP_GAIN_MIN = 9.5           # DRV8301 datasheet, G1 min
AMP_GAIN_MAX = 10.5          # DRV8301 datasheet, G1 max
AMP_GAIN_ERR_PCT = 5.0       # half the 9.5 to 10.5 V/V span
AMP_OFFSET_MV = 4.0          # DRV8301 datasheet, offset error RTI, G = 10
ADC_BITS = 12
ADC_TUE_LSB = 2.0            # STM32F103 datasheet, TUE max after calibration
ADC_VREF = 3.3
VREF_ERR_PCT = 1.0           # ASSUMPTION: 3V3 rail initial tolerance, replace with your rail spec
CURRENT_A = 16.0             # design current

# Scope assumptions for the dead time budget. Replace with your instrument specs.
DEAD_TIME_NS = 500.0
TIMEBASE_PPM = 50.0
SAMPLE_INTERVAL_NS = 10.0
CHANNEL_SKEW_NS = 2.0
THRESHOLD_JITTER_NS = 5.0


def rectangular_standard(bound: float) -> float:
    """Standard uncertainty for a symmetric rectangular bound."""
    return abs(bound) / math.sqrt(3.0)


def rss(*values: float) -> float:
    return math.sqrt(sum(v * v for v in values))


def current_budget(
    current_a: float = CURRENT_A,
    shunt_tol_pct: float = SHUNT_TOL_PCT,
    gain_err_pct: float = AMP_GAIN_ERR_PCT,
    offset_mv: float = AMP_OFFSET_MV,
    adc_tue_lsb: float = ADC_TUE_LSB,
    vref_err_pct: float = VREF_ERR_PCT,
) -> dict:
    """Relative uncertainty budget for phase current through the low side shunt."""
    shunt_v = current_a * SHUNT_OHM
    amp_out_v = shunt_v * AMP_GAIN
    lsb_v = ADC_VREF / (2 ** ADC_BITS)
    offset_pct = (offset_mv / 1000.0) / shunt_v * 100.0
    adc_pct = (adc_tue_lsb * lsb_v) / amp_out_v * 100.0
    rows = [
        ("Shunt tolerance", "BOM: 1 percent part", "rectangular", shunt_tol_pct, rectangular_standard(shunt_tol_pct), "percent"),
        ("DRV8301 gain, G = 10", "Datasheet: 9.5 to 10.5 V/V", "rectangular", gain_err_pct, rectangular_standard(gain_err_pct), "percent"),
        ("DRV8301 offset RTI", "Datasheet: 4 mV at G = 10", "rectangular", offset_pct, rectangular_standard(offset_pct), "percent"),
        ("STM32 ADC total error", "Datasheet: 2 LSB max", "rectangular", adc_pct, rectangular_standard(adc_pct), "percent"),
        ("3V3 analog reference", "Assumption: 1 percent rail", "rectangular", vref_err_pct, rectangular_standard(vref_err_pct), "percent"),
    ]
    combined = rss(*(r[4] for r in rows))
    expanded = 2.0 * combined
    dominant = max(rows, key=lambda r: r[4])[0]
    return {
        "title": "Phase current, low side shunt",
        "value": current_a,
        "unit": "A",
        "shunt_mv": shunt_v * 1000.0,
        "amp_out_v": amp_out_v,
        "rows": rows,
        "combined_pct": combined,
        "expanded_pct": expanded,
        "expanded_abs": current_a * expanded / 100.0,
        "dominant": dominant,
    }


def deadtime_budget(
    dead_ns: float = DEAD_TIME_NS,
    timebase_ppm: float = TIMEBASE_PPM,
    sample_ns: float = SAMPLE_INTERVAL_NS,
    skew_ns: float = CHANNEL_SKEW_NS,
    jitter_ns: float = THRESHOLD_JITTER_NS,
) -> dict:
    """Absolute uncertainty budget for a cursor dead time reading on a scope."""
    timebase_ns = dead_ns * timebase_ppm * 1e-6
    rows = [
        ("Timebase accuracy", "Assumption: 50 ppm", "rectangular", timebase_ns, rectangular_standard(timebase_ns), "ns"),
        ("Sample interval", "Assumption: 10 ns at 100 MS/s", "rectangular", sample_ns, rectangular_standard(sample_ns), "ns"),
        ("Channel skew", "Assumption: 2 ns", "rectangular", skew_ns, rectangular_standard(skew_ns), "ns"),
        ("Threshold jitter", "Assumption: 5 ns", "rectangular", jitter_ns, rectangular_standard(jitter_ns), "ns"),
    ]
    combined = rss(*(r[4] for r in rows))
    expanded = 2.0 * combined
    dominant = max(rows, key=lambda r: r[4])[0]
    return {
        "title": "Gate dead time, scope cursor",
        "value": dead_ns,
        "unit": "ns",
        "rows": rows,
        "combined_pct": combined / dead_ns * 100.0,
        "expanded_pct": expanded / dead_ns * 100.0,
        "combined_abs": combined,
        "expanded_abs": expanded,
        "dominant": dominant,
    }


def main() -> None:
    current = current_budget()
    deadtime = deadtime_budget()
    REPORTS.mkdir(exist_ok=True)

    csv_path = REPORTS / "measurement_budget.csv"
    with csv_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["budget", "component", "source", "distribution", "bound", "standard", "unit"])
        for budget in (current, deadtime):
            for name, source, dist, bound, standard, unit in budget["rows"]:
                writer.writerow([budget["title"], name, source, dist, f"{bound:.6f}", f"{standard:.6f}", unit])

    lines = [
        "# Measurement uncertainty budget",
        "",
        "This is a calculated uncertainty budget, not a measurement.",
        "Values come from the calculation and stated instrument assumptions for the bring up measurement plan.",
        "",
        "## Phase current through the low side shunt",
        "",
        f"At {current['value']:.1f} A the shunt drops {current['shunt_mv']:.1f} mV and the DRV8301 output is {current['amp_out_v']:.3f} V at G = 10.",
        "The budget uses relative standard uncertainty in percent.",
        "",
        "| Component | Source | Bound | Standard |",
        "| --- | --- | ---: | ---: |",
    ]
    for name, source, _dist, bound, standard, unit in current["rows"]:
        lines.append(f"| {name} | {source} | {bound:.3f} {unit} | {standard:.3f} {unit} |")
    lines += [
        "",
        f"Combined standard uncertainty: {current['combined_pct']:.2f} percent.",
        f"Expanded uncertainty, k = 2: {current['expanded_pct']:.2f} percent, or {current['expanded_abs']:.2f} A at {current['value']:.1f} A.",
        f"Dominant term: {current['dominant']}.",
        "The offset term falls as current rises. Use DC_CAL or subtract a zero current reading before you trust low current readings.",
        "The 3V3 reference term is an assumption. Measure the 3V3 rail or replace it with the regulator spec.",
        "",
        "## Gate dead time on a scope",
        "",
        f"At a nominal {deadtime['value']:.0f} ns dead time, with the instrument assumptions below:",
        "",
        "| Component | Source | Bound | Standard |",
        "| --- | --- | ---: | ---: |",
    ]
    for name, source, _dist, bound, standard, unit in deadtime["rows"]:
        lines.append(f"| {name} | {source} | {bound:.3f} {unit} | {standard:.3f} {unit} |")
    lines += [
        "",
        f"Combined standard uncertainty: {deadtime['combined_abs']:.2f} ns ({deadtime['combined_pct']:.2f} percent).",
        f"Expanded uncertainty, k = 2: {deadtime['expanded_abs']:.2f} ns ({deadtime['expanded_pct']:.2f} percent).",
        f"Dominant term: {deadtime['dominant']}.",
        "Scope inputs are instrument assumptions, not verified specifications. Replace them with the specs for the scope you use.",
        "",
        "## What is not in this budget",
        "",
        "1. Shunt self heating, temperature coefficient and solder resistance are not counted.",
        "2. Switching noise, common mode transients and probe loading are not counted.",
        "3. The shunt sense path is single ended. A Kelvin differential pair would change the current budget.",
        "4. This page is the measurement plan and calculation to run at bring up.",
        "",
    ]
    md_path = REPORTS / "measurement_budget.md"
    md_path.write_text("\n".join(lines))

    print(f"Phase current at {current['value']:.1f} A: expanded {current['expanded_pct']:.2f} percent, {current['expanded_abs']:.2f} A")
    print(f"Dead time at {deadtime['value']:.0f} ns: expanded {deadtime['expanded_abs']:.2f} ns ({deadtime['expanded_pct']:.2f} percent)")
    print(f"wrote {md_path.relative_to(ROOT)}")
    print(f"wrote {csv_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
