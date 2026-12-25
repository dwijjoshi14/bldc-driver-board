# BLDC Driver Board

A 24 V, three phase BLDC motor driver board designed in KiCad. The board takes DC power on an XT60 connector, drives a three phase motor from a DRV8301 gate driver and six N channel MOSFETs, measures current with two 2 mOhm shunts, and talks to a controller over SWD, UART, hall/encoder inputs and a three pin motor terminal.

**Status: design files only.** The board has not been fabricated, assembled or tested. No measurement exists. The electrical rules check reports 0 violations. The PCB design rules check reports 0 violations and 0 unconnected items. Those checks prove the files are consistent, not that the board works.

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
| Connectors | J2 SWD 2x5 1.27 mm, J3 hall/encoder 1x6, J4 UART 1x4, J5 motor 3 pin | Programming, feedback and motor output |
| Mechanical | H1 to H4 | Four M3 mounting holes |

Board data: 98 parts, 65 named nets, 110 x 90 mm outline, 4 copper layers, every part on the top side.

## Files

| Path | What it is |
| --- | --- |
| `bldc-driver-board.kicad_pro` | KiCad project, netclasses and rules |
| `bldc-driver-board.kicad_sch` | Root schematic, 98 symbols, ERC clean |
| `bldc-driver-board.kicad_pcb` | Routed 4 layer PCB, DRC clean |
| `lib/bldc_driver.kicad_sym` | Symbol library used by the schematic |
| `lib/bldc_driver.pretty/` | 25 footprints used by the PCB |
| `sym-lib-table`, `fp-lib-table` | Project local library tables |
| `docs/schematic.pdf`, `docs/schematic.png` | Schematic exports |
| `docs/render_top.png`, `docs/render_bottom.png` | KiCad renders of the real board file |
| `docs/gerbers.zip` | Gerbers and Excellon drill file for fabrication |
| `docs/hardware/` | Loose Gerber and drill files, same set as the zip |
| `docs/bom.csv` | Grouped BOM with MPN, manufacturer, footprint and datasheet columns |
| `docs/pick_place.csv` | Top side SMD pick and place positions |
| `reports/power_thermal.csv` | Loss and temperature table at several currents and duties |
| `reports/power_thermal.md` | Same table with datasheet and assumption columns |
| `docs/power_thermal.png` | Loss and junction temperature plot |
| `tools/design_data.py` | Single source for parts, pins and nets |
| `tools/build_schematic.py` | Builds the symbol library, footprints, project and schematic |
| `tools/build_pcb.py` | Builds placement, fanout, routing, pours and the board file |
| `tools/export_bom.py` | Writes `docs/bom.csv` from the design data |
| `tools/power_check.py` | Reads the BOM and writes the loss table and plot |

## Open the project in KiCad

1. Install KiCad 10. The files were made with KiCad 10.0.8.
2. Open `bldc-driver-board.kicad_pro`. The schematic and PCB open from the project.
3. Keep `sym-lib-table`, `fp-lib-table` and the `lib` folder beside the project. The libraries are local, so no external library install is needed.
4. Run Tools > Electrical Rules Check in the schematic. It reports 0 violations.
5. Run Inspect > Design Rules Check in the PCB editor. It reports 0 violations and 0 unconnected items. If zones look empty, press B to refill them.

Layout notes:

- Layer stack: F.Cu signal and components, In1.Cu solid GND plane, In2.Cu +24V pour with signal tracks where the outer layers were full, B.Cu signal.
- Rules: 0.2 mm track, 0.5 mm via with 0.3 mm drill, 0.15 mm clearance.
- Signal nets route on F.Cu, B.Cu and In2.Cu. The +24V pour is cut into slots by some In2 tracks, and a short F.Cu feed brings the input capacitor C2 into the pour. The GND plane is one solid inner layer.
- All small passive parts are on the top side with vias in their pads to reach the inner layers. Check assembly and solder wicking with your assembler before production.
- Power terminals, phase outputs and shunts use the same 0.2 mm signal track width in most places, plus copper pours and thermal via arrays at the FET tabs and the driver pad. This is a prototype and bench test layout. Review and widen the power copper before running high current for long periods.

## Order the board

1. Use `docs/gerbers.zip` or upload the files in `docs/hardware/`. The set includes F.Cu, B.Cu, In1.Cu, In2.Cu, masks, silkscreen, paste, edge cuts, courtyard and the drill file.
2. Order a 4 layer board, 110 x 90 mm, 1.6 mm thickness, 1 oz copper as a starting point. Choose ENIG or HASL to suit your assembler.
3. Keep the 0.15 mm minimum clearance and 0.3 mm minimum drill in the fabrication notes.
4. Buy parts from `docs/bom.csv`. The key parts are Infineon IPD90N04S4-04 MOSFETs, a DRV8301DCAR gate driver, an STM32F103C8T6, two Susumu 2 mOhm 2512 shunts, an LM2596S-5.0 and an AMS1117-3.3.
5. `docs/pick_place.csv` lists top side SMD parts only. The XT60, headers and terminal block are through hole and are placed by hand.
6. Check the board against the schematic before you apply power. Add current limiting on the bench supply for the first power up.

## Power and thermal calculation

`tools/power_check.py` reads the MOSFET and shunt rows from `docs/bom.csv`. It computes conduction and switching loss for three half bridges at phase currents of 5, 10, 20 and 30 A and high side duties of 0.10, 0.25, 0.50, 0.75 and 0.90 at 20 kHz. It prints the junction temperature estimate from `Tj = Ta + P * (RthJC + RthCA)` and writes `reports/power_thermal.csv`, `reports/power_thermal.md` and `docs/power_thermal.png`.

![Power and thermal estimate](docs/power_thermal.png)

Values from the datasheet, read from the BOM columns:

- MOSFET Rds(on) max 4.1 mOhm at Vgs 10 V
- Qg typ 33 nC, Qgd max 12 nC
- turn on delay 10 ns, rise 11 ns, turn off delay 9 ns, fall 11 ns
- RthJC 2.1 K/W, Tj max 175 C
- Vds max 40 V, Id max 90 A
- Shunt 2.0 mOhm each, two fitted, 3 W 2512 part

Assumptions, not datasheet values:

- DC link 24 V
- PWM frequency 20 kHz in the saved table
- Ambient 40 C, still air
- Case to ambient 38 K/W for a DPAK on this 4 layer board with thermal vias and copper
- Flat phase current during the on time
- Switching loss per FET is 0.5 * Vbus * I * (tr + tf) * fsw
- Two low side shunts carry low side current, duty (1 - D)
- Losses are shared across three high side and three low side FETs

Result at 20 kHz: 20 A at duty 0.50 gives about 0.93 W hottest FET loss and a 77.1 C junction estimate. 30 A at duty 0.10 or 0.90 gives about 3.48 W and a 179.5 C estimate, above the 175 C limit. The table has 2 rows over the limit out of 20. The shunts reach about 1.62 W each at 30 A and low side duty 0.90, within the 3 W part rating in this simple model.

This calculation leaves out gate drive loss, diode recovery, dead time, switching overlap from gate resistance, copper heating, board temperature rise and airflow. Treat it as a starting point for a current limit and cooling choice, not a guarantee. Measure the real board before high current use.

## Tools

- `python3 tools/export_bom.py` writes `docs/bom.csv`.
- `python3 tools/power_check.py` needs matplotlib. It writes the reports and plot.
- `python3 tools/build_schematic.py` rebuilds the schematic, symbol library, footprints and project file.
- `python3 tools/build_pcb.py` needs KiCad's Python with `pcbnew`. It rebuilds the PCB from the design data, routes all 63 nets and fills the pours. The router is deterministic with the saved defaults.

## Honest line

Real: the KiCad schematic, PCB, local symbol and footprint libraries, schematic PDF and image, board renders, Gerber and drill set, BOM, pick and place file, loss script, table and plot in this repository.

Not real yet: no board was fabricated, no parts were assembled and no motor was driven. The power and temperature numbers are a calculation from datasheet values and stated assumptions, not a bench measurement. Check the layout and the power copper before you order or run high current.
