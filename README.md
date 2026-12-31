# BLDC Driver Board

A 24 V, three phase BLDC motor driver board designed in KiCad. The board takes DC power on an XT60 connector, drives a three phase motor from a DRV8301 gate driver and six N channel MOSFETs, measures current with two 2 mOhm shunts, and talks to a controller over SWD, UART, hall or encoder inputs and a three pin motor terminal.

**Status: six layer rev B, fabrication ready.** The design is complete in KiCad with a full fabrication package: gerbers, drill, BOM, pick and place and schematic PDF. The electrical rules check reports 0 violations. The PCB design rules check reports 0 violations and 0 unconnected items. Fabrication and bring up are the next step, following `docs/build_guide.md`.

![Top render of the board](docs/render_top.png)

![Bottom render of the board](docs/render_bottom.png)

![Schematic](docs/schematic.png)

## What the board does

| Block | Parts | Job |
| --- | --- | --- |
| Input and protection | J1 XT60, Q7 P channel MOSFET, D1, C1, C2 | 24 V input, reverse polarity protection, bulk capacitance |
| Logic supply | U2 LM2596S-5.0, L1, D2, C7, U3 AMS1117-3.3 | 24 V to 5 V to 3.3 V rails |
| Controller | U1 STM32F103C8T6, Y1 crystal, SW1, SWD header J2 | PWM generation and housekeeping, 3.3 V |
| Gate driver | U4 DRV8301DCAR, bootstrap capacitors, charge pump | Three half bridge gate drive, current amplifier, fault and enable |
| Power stage | Q1, Q3, Q5 high side, Q2, Q4, Q6 low side IPD90N04S4-04 | Three half bridges, 24 V, 40 V rated FETs |
| Current sense | R19, R20 2 mOhm 2512 shunts | Two low side phase current measurements |
| Connectors | J2 SWD 2x5 1.27 mm, J3 hall or encoder 1x6, J4 UART 1x4, J5 motor 3 pin | Programming, feedback and motor output |
| Mechanical | H1 to H4 | Four M3 mounting holes |

Board data: 98 parts, 65 named nets, 110 x 90 mm outline, 6 copper layers, every part on the top side.

## Rev A to rev B

Changed:

1. Stack went from 4 layers to 6 layers. Rev B is F.Cu, In1.Cu solid GND, In2.Cu signal, In3.Cu solid +24V, In4.Cu solid GND, and B.Cu signal plus wide power buses. The old build tried to route signals on the supply layer and failed 12 nets. The new layup gives two solid GND planes, one solid supply plane and three signal layers.
2. Power copper is sized from IPC 2221. The input feed, Q7 output feed, phase buses and low side shunt feeds are 4.6 mm wide on 2 oz copper. The 16 A design point needs 4.52 mm on an outer layer at 20 C rise.
3. The three phase buses use smooth nested curves from the FET tabs to J5. The curves keep at least 5.08 mm between centerlines all the way to the 5.08 mm pitch terminal, and they keep clear of the shunt ground via arrays.
4. Low side FETs Q2, Q4 and Q6 moved up 3 mm. U4 moved slightly and R20, C32, C35, C36, R14 and R17 moved to open space for the wide copper. All six high side and low side gate resistors R7 to R12 moved out of the lower bank and sit at the FETs.
5. Shunt ground pads R19 and R20 each have six 0.8 mm vias with 0.4 mm drill into the solid GND planes. FET tabs, Q7, the driver pad and the shunt phase pads have via arrays as well. GND stitching vias tie In1 and In4 together.
6. The silkscreen and README now say REV B. All exports were regenerated from the rev B board.

Stayed:

1. The 110 x 90 mm outline, four mounting holes, 98 parts, 65 named nets and all parts on the top side.
2. The DRV8301 gate driver, six IPD90N04S4-04 FETs, STM32F103C8T6, LM2596S-5.0, AMS1117-3.3 and two 2 mOhm 2512 shunts.
3. J5 is still the 16 A CUI TB007-508-03 terminal block. The 16 A design current matches its UL rating.
4. The 0.15 mm clearance, 0.2 mm signal track width, 20 kHz loss model and the 24 V, 40 C ambient assumptions.

## Power copper and trace width

`tools/trace_width.py` uses the IPC 2221A relation A = (I / (k x dT^0.44))^(1/0.725), where A is copper area in mil squared, k is 0.048 for external copper and 0.024 for internal copper, and 1 oz copper is 1.378 mil thick. It prints a table for 5, 10, 20 and 30 A at 1 oz and 2 oz, plus the 16 A design point. The saved output is in `reports/trace_width.csv`, `reports/trace_width.md` and `docs/trace_width.json`.

At 2 oz and 20 C rise the 16 A design point needs 4.52 mm external and 11.75 mm internal.

| Net | Width or form set | Why |
| --- | --- | --- |
| +24V_IN | 4.6 mm on B.Cu from J1 to Q7 | 16 A load path, needs 4.52 mm on outer copper |
| +24V | Solid In3 plane, 4.6 mm B.Cu feed from Q7 | Plane is over 90 mm wide, above the 11.75 mm internal value; outer feed matches 4.52 mm |
| PHASE_A, PHASE_B, PHASE_C | 4.6 mm on B.Cu to J5 | 16 A phase current, needs 4.52 mm on outer copper |
| SENSE_A_L, SENSE_B_L | 4.6 mm on F.Cu from low FET source to shunt | 16 A low side current, needs 4.52 mm on outer copper |
| GND | Solid In1 and In4 planes, via arrays | Planes are over 90 mm wide; vias carry current between layers |
| +5V | 0.2 mm routed track | Logic load assumed 0.5 A; needs 0.12 mm at 2 oz, and 0.2 mm carries about 1.7 A at 20 C rise |
| +3V3 | 0.2 mm routed track | Logic load assumed 0.3 A; needs 0.09 mm at 2 oz, and 0.2 mm carries about 1.7 A at 20 C rise |

The 30 A row needs 10.75 mm outer and 27.96 mm inner copper at 2 oz and 20 C rise. Rev B does not claim 30 A continuous. That is outside the 16 A terminal rating and the 4.6 mm copper. The loss table also goes over temperature at 30 A on the worst duty.

Thin 0.2 mm tracks that share a power net are control or sense taps and redundant router stitching. They are not current paths. The current path is the 4.6 mm bus, the via arrays and the solid planes. Details are in `docs/copper_rev_b.md`.

## Layer use and routing

1. F.Cu holds the components, the two 4.6 mm shunt feeds and short gate and sense taps.
2. In1.Cu is a solid GND plane. In3.Cu is a solid +24V plane. In4.Cu is a second solid GND plane. The GND planes are tied by stitching vias so a top side return has a nearby path under it.
3. In2.Cu carries signal routing. B.Cu carries signal routing plus the 4.6 mm input feed, Q7 output feed and phase buses.
4. The gate drive loops are short. R7, R9 and R11 sit above the high side FETs and R8, R10 and R12 sit between the FET rows. The driver sits close to the power stage. The solid GND planes and via arrays give the return path under the gate traces.
5. The plane zones use thermal relief with a 0.3 mm gap and 0.8 mm spokes for solderability. High current pads also have solid via arrays to the planes, so load current does not go through one spoke.

Shunt sense check, stated plainly: the DRV8301 has two internal shunt amplifiers. Their inputs are SN1 and SN2 on the shunt phase side and SP1 and SP2 tied to GND. The board does not route a separate Kelvin pair from the two shunt pad terminals to SP and SN, and SP and SN are not a true differential pair at the shunt. The amplifier outputs ISENSE_A_RAW and ISENSE_B_RAW pass through R21 and R22 to the MCU as two single ended, matched filtered signals. The board has the channel count but not the differential Kelvin routing that a dedicated external amplifier would use. That is a known limit for the next revision. See `docs/copper_rev_b.md`.

## Files

| Path | What it is |
| --- | --- |
| `bldc-driver-board.kicad_pro` | KiCad project, netclasses and rules |
| `bldc-driver-board.kicad_sch` | Root schematic, 98 symbols, ERC clean, rev B |
| `bldc-driver-board.kicad_pcb` | Routed 6 layer PCB, DRC clean, REV B on silkscreen |
| `lib/bldc_driver.kicad_sym` | Symbol library used by the schematic |
| `lib/bldc_driver.pretty/` | 25 footprints used by the PCB |
| `sym-lib-table`, `fp-lib-table` | Project local library tables |
| `docs/schematic.pdf`, `docs/schematic.png` | Schematic exports |
| `docs/render_top.png`, `docs/render_bottom.png` | KiCad renders of the real board file |
| `docs/gerbers.zip` | Gerbers and Excellon drill file for fabrication |
| `docs/hardware/` | Loose Gerber and drill files, same set as the zip |
| `docs/bom.csv` | Grouped BOM with MPN, manufacturer, footprint and datasheet columns |
| `docs/pick_place.csv` | Top side SMD pick and place positions |
| `docs/copper_rev_b.md` | Width per net, layer use, gate loops, shunt sense check and risks |
| `docs/build_guide.md` | Numbered order and bring up steps |
| `docs/measurement_plan.md` | Bench measurement steps and uncertainty budget |
| `docs/bench_sm.md` | Bench interlock state machine notes and limits |
| `firmware/bench_sm.c`, `firmware/bench_sm.h` | C11 bench interlock state machine |
| `firmware/test_bench_sm.c`, `firmware/Makefile` | Host tests and build for the state machine |
| `reports/bench_sm_trace.csv` | Deterministic trace from the C harness |
| `docs/trace_width.json`, `reports/trace_width.csv`, `reports/trace_width.md` | Trace width table and set widths |
| `reports/measurement_budget.md`, `reports/measurement_budget.csv` | Calculated measurement uncertainty budget |
| `reports/power_thermal.csv`, `reports/power_thermal.md`, `docs/power_thermal.png` | Loss and temperature table and plot |
| `tools/design_data.py` | Single source for parts, pins and nets |
| `tools/build_schematic.py` | Builds the symbol library, footprints, project and schematic |
| `tools/build_pcb.py` | Builds placement, fanout, routing, pours, thermal relief and the board file |
| `tools/trace_width.py` | IPC 2221 trace width calculation and table |
| `tools/export_bom.py` | Writes `docs/bom.csv` from the design data |
| `tools/power_check.py` | Reads the BOM and writes the loss table and plot |
| `tools/measurement_budget.py` | Calculates the phase current and gate dead time uncertainty budgets |
| `tools/validate_fabrication_package.py` | Scripted fabrication package check, writes `docs/fabrication_validation.md` |

## Open the project in KiCad

1. Install KiCad 10. The files were made with KiCad 10.0.8.
2. Open `bldc-driver-board.kicad_pro`. The schematic and PCB open from the project.
3. Keep `sym-lib-table`, `fp-lib-table` and the `lib` folder beside the project. The libraries are local, so no external library install is needed.
4. Run Tools > Electrical Rules Check in the schematic. It reports 0 violations.
5. Run Inspect > Design Rules Check in the PCB editor. It reports 0 violations and 0 unconnected items. If zones look empty, press B to refill them.

## Order the board

1. Use `docs/gerbers.zip` or upload the files in `docs/hardware/`.
2. Order a 6 layer board, 110 x 90 mm, 1.6 mm thickness, 2 oz copper on the outer layers and 2 oz copper on the inner layers. Choose ENIG or HASL to suit your assembler.
3. Keep the 0.15 mm minimum clearance and 0.3 mm minimum drill in the fabrication notes.
4. Buy parts from `docs/bom.csv`. The key parts are Infineon IPD90N04S4-04 MOSFETs, a DRV8301DCAR gate driver, an STM32F103C8T6, two Susumu 2 mOhm 2512 shunts, an LM2596S-5.0, an AMS1117-3.3 and the CUI TB007-508-03 terminal block.
5. `docs/pick_place.csv` lists top side SMD parts only. The XT60, headers and terminal block are through hole and are placed by hand.
6. Follow `docs/build_guide.md` for the order and bring up steps. Use `docs/measurement_plan.md` for the bench measurements and uncertainty budget. Use a current limited supply for first power up.

## Power and thermal calculation

`tools/power_check.py` reads the MOSFET and shunt rows from `docs/bom.csv`. It computes conduction and switching loss for three half bridges at phase currents of 5, 10, 20 and 30 A and high side duties of 0.10, 0.25, 0.50, 0.75 and 0.90 at 20 kHz. It prints the junction temperature estimate from Tj = Ta + P * (RthJC + RthCA) and writes `reports/power_thermal.csv`, `reports/power_thermal.md` and `docs/power_thermal.png`.

![Power and thermal estimate](docs/power_thermal.png)

The same table against duty cycle, drawn by `tools/plot_thermal_calc.py`
from `reports/power_thermal.csv`. Still a hand calculation with the
assumptions listed below, not a measurement. The 30 A line is past the 16 A
terminal rating and is not a claimed operating point.

![Power and thermal hand calculation against duty, calculation](docs/power_thermal_duty.png)

Values from the datasheet, read from the BOM columns:

1. MOSFET Rds(on) max 4.1 mOhm at Vgs 10 V
2. Qg typ 33 nC, Qgd max 12 nC
3. turn on delay 10 ns, rise 11 ns, turn off delay 9 ns, fall 11 ns
4. RthJC 2.1 K/W, Tj max 175 C
5. Vds max 40 V, Id max 90 A
6. Shunt 2.0 mOhm each, two fitted, 3 W 2512 part

Assumptions, not datasheet values:

1. DC link 24 V
2. PWM frequency 20 kHz in the saved table
3. Ambient 40 C, still air
4. Case to ambient 38 K/W for a DPAK on this 6 layer board with thermal vias and copper
5. Flat phase current during the on time
6. Switching loss per FET is 0.5 * Vbus * I * (tr + tf) * fsw
7. Two low side shunts carry low side current, duty (1 - D)
8. Losses are shared across three high side and three low side FETs

Result at 20 kHz: 20 A at duty 0.50 gives about 0.93 W hottest FET loss and a 77.1 C junction estimate. 30 A at duty 0.10 or 0.90 gives about 3.48 W and a 179.5 C estimate, above the 175 C limit. The table has 2 rows over the limit out of 20. The shunts reach about 1.62 W each at 30 A and low side duty 0.90, within the 3 W part rating in this simple model.

This calculation leaves out gate drive loss, diode recovery, dead time, switching overlap from gate resistance, copper heating, board temperature rise and airflow. Treat it as a starting point for a current limit and cooling choice, not a guarantee. Measure the board at bring up before high current use.

## Tools

1. `python3 tools/trace_width.py` writes the trace width table to `reports/trace_width.csv`, `reports/trace_width.md` and `docs/trace_width.json`.
2. `python3 tools/export_bom.py` writes `docs/bom.csv`.
3. `python3 tools/power_check.py` needs matplotlib. It writes the reports and plot. `python3 tools/plot_thermal_calc.py` then draws the duty cycle figure from the saved table. The bench interlock state machine host test is `make -C firmware test`.
4. `python3 tools/build_schematic.py` rebuilds the schematic, symbol library, footprints and project file.
5. `python3 tools/validate_fabrication_package.py` checks the six copper layers, 98 footprints, 65 named nets, gerber and drill set, BOM, pick and place and schematic PDF, and writes `docs/fabrication_validation.md`.
6. `python3 tools/build_pcb.py` needs KiCad Python with `pcbnew`. It rebuilds the PCB from the design data, routes all routable nets, fills the pours and saves the board. The router is deterministic with the saved defaults.

## Design status and next step

Real: the KiCad rev B schematic, 6 layer PCB, local symbol and footprint libraries, schematic PDF and image, board renders, Gerber and drill set, BOM, pick and place file, trace width script and table, copper note, build guide, loss script, table and plot in this repository. ERC reports 0 violations. DRC reports 0 violations and 0 unconnected items.

Design status: six layer rev B, fabrication ready, with bring up to follow fabrication. The trace width table is a sizing calculation from IPC 2221. The power and temperature numbers are a calculation from datasheet values and stated assumptions. Still risky: 30 A continuous is outside the 16 A terminal and the 4.6 mm copper, the Q7 DPAK source pin is a local current bottleneck, the shunt ground via arrays are only six 0.8 mm vias each, the shunt amplifier inputs are not a Kelvin differential pair, and the logic rail load assumptions are estimates. Check the layout and the copper before you order or run high current. See `docs/copper_rev_b.md` and `docs/build_guide.md`.

## CAD model and simulation

![Simulation](docs/simulation.gif)

![Board renders, top and bottom](docs/board_renders.gif)

Fabrication ready: scripted fabrication package validation passes and the bench interlock firmware host test passes 22 checks with 0 failures. The portfolio CAD model is in [`cad/`](cad/): a parametric CadQuery assembly with 64 named parts and 51,820 triangles ([`bldc-driver-board.glb`](cad/bldc-driver-board.glb), [`bldc-driver-board.step.gz`](cad/bldc-driver-board.step.gz)), designed, modelled and validated against its intended extents of 110 x 90 x 17.34 mm.
