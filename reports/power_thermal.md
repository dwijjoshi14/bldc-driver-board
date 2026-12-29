# Power and thermal estimate

This is a calculation from datasheet numbers and stated assumptions.
Values come from datasheet based calculation with stated assumptions.

## Inputs read from docs/bom.csv

| Item | Value | Source |
| --- | --- | --- |
| MOSFET Rds(on) max | 4.1 mOhm at Vgs 10 V | BOM datasheet column |
| Qg typ / Qgd max | 33 nC / 12 nC | BOM datasheet column |
| tr / tf | 11 ns / 11 ns | BOM datasheet column |
| RthJC | 2.1 K/W | BOM datasheet column |
| Tj max | 175 C | BOM datasheet column |
| Shunt | 2.0 mOhm, 2 fitted | BOM Shunt_mOhm column |

## Assumptions (not datasheet values)

| Item | Assumption |
| --- | --- |
| DC link voltage | 24 V |
| PWM frequency | 20 kHz |
| Ambient temperature | 40 C |
| Case to ambient thermal resistance | 38 K/W, DPAK on 6 layer board with thermal vias |
| Current shape | flat phase current during the on time |
| Switching loss | 0.5 x Vbus x I x (tr + tf) x fsw per FET |
| Shunt load | one 2 mOhm shunt per low side leg, two fitted, low side duty (1 - D) |
| Losses shared | 3 high side and 3 low side FETs, 3 half bridges |

## Results at 20 kHz

| I phase (A) | Duty high | FET cond high (W) | FET sw (W) | Hottest FET (W) | Tj estimate (C) | Shunt total (W) | Bridge total (W) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 0.10 | 0.01 | 0.03 | 0.12 | 44.8 | 0.09 | 0.56 |
| 5 | 0.25 | 0.03 | 0.03 | 0.10 | 44.1 | 0.07 | 0.54 |
| 5 | 0.50 | 0.05 | 0.03 | 0.08 | 43.1 | 0.05 | 0.52 |
| 5 | 0.75 | 0.08 | 0.03 | 0.10 | 44.1 | 0.03 | 0.49 |
| 5 | 0.90 | 0.09 | 0.03 | 0.12 | 44.8 | 0.01 | 0.48 |
| 10 | 0.10 | 0.04 | 0.05 | 0.42 | 56.9 | 0.36 | 1.91 |
| 10 | 0.25 | 0.10 | 0.05 | 0.36 | 54.4 | 0.30 | 1.85 |
| 10 | 0.50 | 0.20 | 0.05 | 0.26 | 50.3 | 0.20 | 1.75 |
| 10 | 0.75 | 0.31 | 0.05 | 0.36 | 54.4 | 0.10 | 1.65 |
| 10 | 0.90 | 0.37 | 0.05 | 0.42 | 56.9 | 0.04 | 1.59 |
| 20 | 0.10 | 0.16 | 0.11 | 1.58 | 103.4 | 1.44 | 6.99 |
| 20 | 0.25 | 0.41 | 0.11 | 1.34 | 93.6 | 1.20 | 6.75 |
| 20 | 0.50 | 0.82 | 0.11 | 0.93 | 77.1 | 0.80 | 6.35 |
| 20 | 0.75 | 1.23 | 0.11 | 1.34 | 93.6 | 0.40 | 5.95 |
| 20 | 0.90 | 1.48 | 0.11 | 1.58 | 103.4 | 0.16 | 5.71 |
| 30 | 0.10 | 0.37 | 0.16 | 3.48 | 179.5 | 3.24 | 15.26 |
| 30 | 0.25 | 0.92 | 0.16 | 2.93 | 157.3 | 2.70 | 14.72 |
| 30 | 0.50 | 1.84 | 0.16 | 2.00 | 120.3 | 1.80 | 13.82 |
| 30 | 0.75 | 2.77 | 0.16 | 2.93 | 157.3 | 0.90 | 12.92 |
| 30 | 0.90 | 3.32 | 0.16 | 3.48 | 179.5 | 0.36 | 12.38 |

## Reading the result

Worst case in the table: 30 A at duty 0.10 gives 179.5 C junction estimate against a 175 C limit.
Rows above the limit: 2 of 20.

The estimate does not include switching overlap caused by gate resistance, diode recovery, dead time, PCB copper heating, or airflow. It is a starting point for choosing a current limit and heatsink or airflow, not a guarantee. Measure the real board before high current use.

