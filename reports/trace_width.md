# Trace width check for rev B power copper

IPC-2221A relation: A = (I / (k x dT^0.44))^(1/0.725), where A is copper area in mil squared. k is 0.048 for external copper and 0.024 for internal copper. 1 oz copper is 1.378 mil thick. This is a sizing calculation, not a measurement.

Board order: 2 oz outer copper, 2 oz inner copper. Design current: 16 A continuous. Allowed copper rise: 20 C above a 40 C ambient.

| Copper | Current (A) | Rise (C) | External width (mm) | Internal width (mm) |
| --- | --- | --- | --- | --- |
| 1 oz | 5 | 20 | 1.82 | 4.72 |
| 1 oz | 10 | 20 | 4.72 | 12.29 |
| 1 oz | 16 | 20 | 9.03 | 23.50 |
| 1 oz | 20 | 20 | 12.29 | 31.97 |
| 1 oz | 30 | 20 | 21.50 | 55.92 |
| 2 oz | 5 | 20 | 0.91 | 2.36 |
| 2 oz | 10 | 20 | 2.36 | 6.14 |
| 2 oz | 16 (design point) | 20 | 4.52 | 11.75 |
| 2 oz | 20 | 20 | 6.14 | 15.98 |
| 2 oz | 30 | 20 | 10.75 | 27.96 |

Design point: 16 A at 2 oz and 20 C rise needs 4.52 mm on an outer layer and 11.75 mm on an inner layer.

Widths set in rev B:

| Net | Width set (mm) | Layer and form | Reason |
| --- | --- | --- | --- |
| +24V_IN | 4.6 | B.Cu wide bus from J1 to Q7 | 16 A load path, outer copper needs 4.53 mm; rounded up |
| +24V | 4.6 | solid In3 plane and 4.6 mm B.Cu feed from Q7 | plane is over 90 mm wide, far above the 11.76 mm inner requirement; outer feed matches 4.52 mm |
| PHASE_A, PHASE_B, PHASE_C | 4.6 | B.Cu wide buses to J5 | 16 A phase current, outer copper needs 4.53 mm |
| SENSE_A_L, SENSE_B_L | 4.6 | F.Cu wide links from low FET source to shunt | 16 A low side current, outer copper needs 4.53 mm |
| GND | 4.6 | solid In1 and In4 planes and 4.6 mm outer pads/pours | planes are over 90 mm wide; via arrays carry current between layers |
| +5V | 0.2 | routed 0.2 mm track on F.Cu, B.Cu and In2.Cu | logic load assumed 0.5 A; 2 oz outer copper needs 0.04 mm; 0.2 mm carries about 1.7 A at 20 C rise |
| +3V3 | 0.2 | routed 0.2 mm track on F.Cu, B.Cu and In2.Cu | logic load assumed 0.3 A; 2 oz outer copper needs 0.02 mm; 0.2 mm carries about 1.7 A at 20 C rise |

The 30 A row needs 10.75 mm outer and 27.96 mm inner copper at 20 C rise on 2 oz. Rev B does not carry 30 A continuously. That is outside the 16 A terminal rating and the 4.6 mm copper. The loss table also shows over temperature at 30 A on the worst duty.

Thin 0.2 mm tracks that share a power net are control or sense taps and redundant router stitching, for example the U4 phase sense pins and bootstrap taps. They are not counted as current paths. The main current paths are the 4.6 mm buses, the via arrays and the two solid planes.

Thermal relief: plane zones use thermal relief spokes for solderability. High current pads also get via arrays that connect solid to the planes, so the load current does not go through a single thin spoke.

Calculation result for the fabrication ready six layer rev B design.
