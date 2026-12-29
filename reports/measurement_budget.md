# Measurement uncertainty budget

This is a calculated uncertainty budget, not a measurement.
Values come from the calculation and stated instrument assumptions for the bring up measurement plan.

## Phase current through the low side shunt

At 16.0 A the shunt drops 32.0 mV and the DRV8301 output is 0.320 V at G = 10.
The budget uses relative standard uncertainty in percent.

| Component | Source | Bound | Standard |
| --- | --- | ---: | ---: |
| Shunt tolerance | BOM: 1 percent part | 1.000 percent | 0.577 percent |
| DRV8301 gain, G = 10 | Datasheet: 9.5 to 10.5 V/V | 5.000 percent | 2.887 percent |
| DRV8301 offset RTI | Datasheet: 4 mV at G = 10 | 12.500 percent | 7.217 percent |
| STM32 ADC total error | Datasheet: 2 LSB max | 0.504 percent | 0.291 percent |
| 3V3 analog reference | Assumption: 1 percent rail | 1.000 percent | 0.577 percent |

Combined standard uncertainty: 7.82 percent.
Expanded uncertainty, k = 2: 15.64 percent, or 2.50 A at 16.0 A.
Dominant term: DRV8301 offset RTI.
The offset term falls as current rises. Use DC_CAL or subtract a zero current reading before you trust low current readings.
The 3V3 reference term is an assumption. Measure the 3V3 rail or replace it with the regulator spec.

## Gate dead time on a scope

At a nominal 500 ns dead time, with the instrument assumptions below:

| Component | Source | Bound | Standard |
| --- | --- | ---: | ---: |
| Timebase accuracy | Assumption: 50 ppm | 0.025 ns | 0.014 ns |
| Sample interval | Assumption: 10 ns at 100 MS/s | 10.000 ns | 5.774 ns |
| Channel skew | Assumption: 2 ns | 2.000 ns | 1.155 ns |
| Threshold jitter | Assumption: 5 ns | 5.000 ns | 2.887 ns |

Combined standard uncertainty: 6.56 ns (1.31 percent).
Expanded uncertainty, k = 2: 13.11 ns (2.62 percent).
Dominant term: Sample interval.
Scope inputs are instrument assumptions, not verified specifications. Replace them with the specs for the scope you use.

## What is not in this budget

1. Shunt self heating, temperature coefficient and solder resistance are not counted.
2. Switching noise, common mode transients and probe loading are not counted.
3. The shunt sense path is single ended. A Kelvin differential pair would change the current budget.
4. This page is the measurement plan and calculation to run at bring up.
