# Bench measurement plan and uncertainty budget

This is a plan and a calculation. No scope, meter or probe has been connected to a board. The board is not fabricated or tested.

The budget code is `tools/measurement_budget.py`. It writes `reports/measurement_budget.md` and `reports/measurement_budget.csv`. The input values are from the BOM, the DRV8301 datasheet, the STM32F103 datasheet and stated instrument assumptions. They are not measured results.

## What to measure on rev B

| Item | Where | Nominal | Instrument | Check |
| --- | --- | --- | --- | --- |
| 5 V rail | TP2 or C7 | 5.0 V | Multimeter or scope | Within 0.25 V |
| 3V3 rail | TP3 or C10 | 3.3 V | Multimeter or scope | Within 0.15 V |
| +24V input | TP1 | 24 V | Multimeter | Close to supply |
| Gate dead time | FET gate pins, motor disconnected | 500 ns target | Scope, two channels | Both gates off before the other turns on |
| Phase current | Shunt output ISENSE_A or ISENSE_B | 2 mOhm shunt at G = 10 | Scope or DMM on filter output | Compare with a current probe or meter |
| FET case rise | Q1 to Q6 tab | 40.1 K/W model | Thermal camera | Stop on a hot spot |

Safety rules from `docs/build_guide.md` still apply. Use a current limited supply. Keep hands off the board while it is powered.

## Phase current setup

1. Leave the motor disconnected for the first gate and offset checks.
2. Power the board at 24 V with the current limit at 50 mA, then raise it only after the rails read correct.
3. Measure the ISENSE filter output with the motor current at zero. Record the zero reading. This is the offset term in the budget.
4. The DRV8301 has a DC_CAL function. Use it if you enable the gate driver and no load current is present. Read the DRV8301 datasheet for the pin or SPI sequence. The budget keeps the uncalibrated 4 mV input offset limit as a conservative default.
5. Apply a known load current with a current probe or a series meter. Keep the low side current within the 16 A design point.
6. Convert the ISENSE voltage to current with I = V / (0.002 ohm * 10 V/V). Record the meter reading and the scope reading at the same time.

The board uses G = 10 in this calculation. If the firmware selects another gain, change the gain value and its limits in `tools/measurement_budget.py`.

## Phase current budget at 16 A

Sources:

1. Shunt R19 and R20: Susumu KRL3216T4-M-R002-F-T1, 2 mOhm, 1 percent, from `docs/bom.csv`.
2. DRV8301 current shunt amplifier, G = 10 V/V, min 9.5 and max 10.5 V/V. TI datasheet SLOS719F section 6.6. The 5 percent bound is half the min to max span.
3. DRV8301 input offset error RTI, 4 mV at G = 10 with the input shorted. TI datasheet SLOS719F section 6.6.
4. STM32F103 ADC total unadjusted error, 2 LSB maximum after calibration. ST datasheet DS5319. One LSB at 3.3 V and 12 bits is 0.806 mV.
5. 3V3 analog reference tolerance: assumed 1 percent until the rail is measured. Replace this with the regulator specification or a measured rail voltage.

At 16 A the shunt voltage is 32 mV and the amplifier output is 0.320 V. The worst terms are the 4 mV offset, which is 12.5 percent of the shunt voltage, and the 5 percent gain span. The expanded uncertainty at k = 2 is 15.64 percent, or 2.50 A at 16 A. The offset term falls as current rises. Do not use this path for low current readings without a zero calibration.

The budget does not count shunt self heating, temperature coefficient, solder resistance, switching noise, probe loading or common mode transients. The shunt sense path is single ended. A Kelvin differential pair would change the budget.

## Gate dead time setup

1. Keep the motor disconnected. Connect a programmer and enable the gate driver only in the test firmware.
2. Connect two scope probes to the high side and low side gate pads of one half bridge. Use short ground leads. Check the probe voltage rating first.
3. Trigger on the high side falling edge. Measure the time from high side fall to low side rise, and the reverse direction. Set the scope timebase to 100 ns per division or finer.
4. Record the sample rate, timebase accuracy, channel skew and trigger jitter from the scope datasheet. Do not use assumed values in a final uncertainty claim.
5. Check that the two gates never overlap. Stop at once if they do.
6. The firmware target is 500 ns dead time. Compare each measurement with the command and with the gate resistor and FET delay values.

## Gate dead time budget at 500 ns

The defaults in `tools/measurement_budget.py` are instrument assumptions for an example 100 MS/s scope: 50 ppm timebase, 10 ns sample interval, 2 ns channel skew and 5 ns threshold jitter. Replace them with the specs for the scope in use. With those defaults the expanded uncertainty at k = 2 is 13.11 ns, or 2.62 percent at 500 ns. The sample interval is the largest term. A faster scope or an interpolated edge fit lowers it.

## What is real and what is simulated

1. REAL: the uncertainty calculation in `tools/measurement_budget.py`, the datasheet and BOM inputs listed above, and the live calculator at `https://dwijjoshi14.github.io/demos/measurement-budget/`. The calculation uses the GUM method for rectangular inputs and root sum square combination.
2. SIMULATED: no measurement exists. The board is not built. The scope values are instrument assumptions, and the page shows a calculated interval, not captured data.

## Sources

1. TI DRV8301 datasheet, SLOS719F: https://www.ti.com/lit/ds/symlink/drv8301.pdf
2. ST STM32F103x8 and STM32F103xB datasheet, DS5319: https://www.st.com/resource/en/datasheet/stm32f103c8.pdf
3. Board BOM: `docs/bom.csv`
