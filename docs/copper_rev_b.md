# Rev B copper and layer note

This note says which width each power net got and why. It is a sizing calculation, not a measurement. The six layer rev B design is fabrication ready.

## Design point

Design current is 16 A continuous. That is the UL rating of the J5 terminal block and the current used in the copper table. Copper weight is 2 oz on the outer layers and 2 oz on the inner layers. Allowed copper rise is 20 C above a 40 C ambient, so copper stays below 60 C in still air.

The script is `tools/trace_width.py`. It uses the IPC 2221A relation A = (I / (k x dT^0.44))^(1/0.725) with k = 0.048 for external copper and k = 0.024 for internal copper. At 2 oz and 20 C rise, 16 A needs 4.52 mm on an outer layer and 11.75 mm on an inner layer. The full table for 5, 10, 20 and 30 A at 1 oz and 2 oz is in `reports/trace_width.md` and `reports/trace_width.csv`.

## Width per net

| Net | Width or form set | Reason |
| --- | --- | --- |
| +24V_IN | 4.6 mm B.Cu bus from J1 to the Q7 tab | 16 A input current; outer copper needs 4.52 mm; 4.6 mm gives margin |
| +24V | Solid In3 plane; 4.6 mm B.Cu feed from Q7 source to a via cluster | Plane is over 90 mm wide and beats the 11.75 mm inner value; the Q7 feed matches 4.52 mm |
| PHASE_A | 4.6 mm B.Cu bus from Q1 source and Q2 tab to J5 pin 1 | 16 A phase current; outer copper needs 4.52 mm |
| PHASE_B | 4.6 mm B.Cu bus from Q3 source and Q4 tab to J5 pin 2 | 16 A phase current; outer copper needs 4.52 mm |
| PHASE_C | 4.6 mm B.Cu bus from Q5 source and Q6 tab to J5 pin 3 | 16 A phase current; outer copper needs 4.52 mm |
| SENSE_A_L | 4.6 mm F.Cu link from Q2 source to R19 pad 1 | 16 A low side current; outer copper needs 4.52 mm |
| SENSE_B_L | 4.6 mm F.Cu link from Q4 source to R20 pad 1 | 16 A low side current; outer copper needs 4.52 mm |
| GND | Solid In1 and In4 planes; via arrays | Planes are over 90 mm wide and beat the 11.75 mm inner value |
| +5V | 0.2 mm routed track on F.Cu, B.Cu and In2.Cu | Logic load assumed 0.5 A; 2 oz needs 0.12 mm; 0.2 mm carries about 1.7 A at 20 C rise |
| +3V3 | 0.2 mm routed track on F.Cu, B.Cu and In2.Cu | Logic load assumed 0.3 A; 2 oz needs 0.09 mm; 0.2 mm carries about 1.7 A at 20 C rise |

Thin 0.2 mm tracks on the power nets are control or sense taps and redundant router stitching, for example the U4 phase sense pins and bootstrap taps. They are not counted as current paths. The current path is the 4.6 mm bus, the via arrays and the planes.

The 30 A row needs 10.75 mm outer and 27.96 mm inner at 2 oz and 20 C rise. Rev B does not carry 30 A continuous. That is outside the 16 A terminal rating and the 4.6 mm copper.

## Layer use

| Layer | Use |
| --- | --- |
| F.Cu | Components, SENSE_A_L and SENSE_B_L 4.6 mm links, short gate and sense taps |
| In1.Cu | Solid GND plane |
| In2.Cu | Signal routing |
| In3.Cu | Solid +24V plane |
| In4.Cu | Solid GND plane |
| B.Cu | Signal routing, +24V_IN bus, Q7 +24V feed and PHASE_A, PHASE_B and PHASE_C buses |

The two GND planes are tied by stitching vias. High current pads use thermal relief into the zones plus solid via arrays, so the load current does not depend on one thin spoke.

The three phase buses follow smooth nested curves from the low side FET tabs at y = 25 mm to J5 at y = 48 mm. The curves keep at least 5.08 mm between centerlines so the 4.6 mm copper keeps clearance all the way to the 5.08 mm terminal pitch. A sharp fan was tried first and failed DRC because the corners came closer than 4.6 mm.

## Gate loops

R7, R9 and R11 sit above Q1, Q3 and Q5. R8, R10 and R12 sit between the high side and low side FET rows. U4 is close to the power stage. This keeps the gate drive loop short. The solid GND planes and via arrays give the gate return path under the gate traces. This is a layout check, not a measurement of loop inductance.

## Shunt sense and differential pair check

The DRV8301 has two internal shunt amplifiers. SN1 and SN2 are on the shunt phase side and SP1 and SP2 are tied to GND. The board does not route a separate Kelvin pair from the two terminals of R19 and R20 to SP and SN. SP and SN are not a true differential pair at the shunt. The amplifier outputs ISENSE_A_RAW and ISENSE_B_RAW pass through R21 and R22 to the MCU as two single ended, matched filtered signals. So the shunt sense path is not a proper differential pair to the MCU. The DRV8301 architecture does not provide a differential output to the MCU. A next revision should either add an external differential amplifier with a Kelvin pair at each shunt and a matched differential route to the MCU, or state the single ended filtered path as the design intent.

## Via arrays and thermal relief

1. R19 and R20 ground pads each have six 0.8 mm vias with 0.4 mm drill and short 0.8 mm stubs into In1 and In4 GND.
2. High side FET tabs Q1, Q3 and Q5 each have six 0.9 mm vias into the +24V plane.
3. Q7 has a six via cluster on the B.Cu +24V feed and a six via cluster at the input tab.
4. Q6 ground pad has two 0.6 mm vias. The U4 thermal pad has six 0.8 mm vias. The low side phase tabs each have six 0.8 mm vias.
5. The plane zones use thermal relief with a 0.3 mm gap and a 0.8 mm spoke.

## Remaining risks

1. 30 A continuous is outside the 16 A terminal rating, the 4.6 mm buses and the Q7 DPAK source pin. The loss table also shows over temperature at 30 A on the worst duty.
2. The Q7 source pin is the local bottleneck on the +24V output path. The wide B.Cu feed does not widen the package lead.
3. The shunt ground return relies on six 0.8 mm vias per shunt. That is a parallel path, not a measured current rating.
4. The shunt amplifier path is not a Kelvin differential pair. See the section above.
5. +5V and +3V3 copper width assumes logic loads of 0.5 A and 0.3 A. These are estimates until the real loads are measured.
6. The thermal and loss numbers are calculated from datasheet values for the fabrication ready six layer rev B design.

Calculation result for the fabrication ready six layer rev B design.
