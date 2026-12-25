# Rev B build guide

This guide is what a person does next. The board is not built or tested. Follow it in order.

## Safety first

1. The board works from a 24 V DC supply. Use a supply with a current limit and a clear voltage readout.
2. Do not touch the board while power is applied. The phase outputs, shunts and power stage can be hot.
3. Keep the motor shaft clear of wires, tools and hands. Clamp the motor body before the first spin.
4. Put a fuse or breaker in the 24 V feed. Start with a low current limit.
5. Stop at once if a part gets hot, smoke appears, or the supply goes into current limit.
6. The design is rated for 16 A continuous. Do not run 30 A continuous.

## Order the board

1. Use `docs/gerbers.zip` or upload the files in `docs/hardware/`.
2. Order 6 layers, 110 x 90 mm, 1.6 mm thickness, 2 oz copper on the outer layers and 2 oz copper on the inner layers.
3. Choose ENIG or HASL for the finish. Check that the fab can hold 0.15 mm clearance, 0.3 mm drill and 0.4 mm finished via holes.
4. Buy parts from `docs/bom.csv`. Check the CUI TB007-508-03 terminal block, the IPD90N04S4-04 FETs, the DRV8301DCAR, the STM32F103C8T6, the two 2 mOhm 2512 shunts, the LM2596S-5.0 and the AMS1117-3.3.
5. Use `docs/pick_place.csv` for the top side SMD assembly. Hand place the XT60, headers and terminal block.
6. Inspect the bare board before assembly. Check the phase buses, the solid planes, the vias and the silkscreen mark REV B.

## Visual check before power

1. Check for solder bridges on the six FET tabs, the DRV8301 pins and the two shunt pads.
2. Check that no via is blocked by solder.
3. Check that C1 and C2 are fitted the right way round.
4. Check J1 polarity: pin 1 is +24V_IN, pin 2 is GND.
5. Check J5 pin order: pin 1 is PHASE_A, pin 2 is PHASE_B, pin 3 is PHASE_C.
6. Check the board with a meter in resistance mode. Look for a short from +24V_IN to GND, from +24V to GND, and from each phase to GND. A short is a fault. Do not apply power.

## Bring up with a current limited supply

1. Leave the motor disconnected. Leave J3 and J4 disconnected. Do not fit a jumper on J2.
2. Set the bench supply to 24 V with the current limit at 50 mA. Set the supply to current limit before connecting it.
3. Connect J1 with the correct polarity. Watch the supply current. It should stay near zero.
4. If the supply goes into limit, switch off and find the short before you continue.
5. Raise the current limit to 100 mA and check the 5 V rail at TP2 or C7. Measure 5.0 V, within about 0.25 V.
6. Check the 3.3 V rail at TP3 or C10. Measure 3.3 V, within about 0.15 V.
7. Check the +24V rail at TP1. It should be near the supply voltage, about 24 V.
8. Check U4 GVDD and the gate driver supplies only if you have the schematic open and a safe probe point. Do not bridge pins with a probe.
9. Switch off. Discharge C1 and C2 through a resistor. Do not short them with a tool.

## Check the controller and gate driver

1. Connect the SWD header J2 to a programmer. Power the board at 24 V with the current limit at 100 mA.
2. Read the MCU ID and flash a simple blink or PWM test with the motor still disconnected.
3. Check that the 3.3 V rail stays at 3.3 V during programming.
4. Enable the gate driver only in the firmware test. Measure the six gate signals at the FET gate pins with a scope if available. Check that PWM_AH, PWM_BH and PWM_CH are high side and PWM_AL, PWM_BL and PWM_CL are low side. `docs/measurement_plan.md` gives the scope setup and the dead time uncertainty budget.
5. Check that a pair on the same half bridge never turns on together. This is a software and hardware check. Stop if it does. The bench interlock state machine in `firmware/bench_sm.c` shows the enable, precharge, fault latch and clear rules. Run `make test` in `firmware/` to check its 22 host assertions.
6. Measure the current drawn from the 24 V supply with the driver enabled and the motor disconnected. It should be small. Switch off on a fault.

## First motor test

1. Connect a small motor to J5 with the phase order A, B, C. Clamp the motor body.
2. Set the supply to 24 V with the current limit at 1 A.
3. Run a low duty PWM at low speed. If the motor does not turn, stop and check phase order and hall wiring.
4. Measure the supply current and the phase current. Verify the current reading in firmware against a meter or a current probe if you have one. Take a zero current reading first and follow the uncertainty budget in `docs/measurement_plan.md` before you trust low current readings.
5. Raise the current limit only after the low speed test passes without heat or faults.
6. Check the hottest FET case and the shunts with a thermal camera or a finger after a short low power run. Do not touch the board while it is powered.

## What to measure at each step

| Step | Test point | Expected value | If it is wrong |
| --- | --- | --- | --- |
| No load, 50 mA limit | Supply current | Near zero | Find the short before power |
| Logic supply | TP2 or C7 | 5.0 V | Check U2, L1, D2 and C7 |
| Logic supply | TP3 or C10 | 3.3 V | Check U3, C9 and C10 |
| Input supply | TP1 | About 24 V | Check J1, Q7 and D1 |
| Driver enabled | Supply current | Small, no limit | Check for a gate short |
| Motor at low duty | Phase current | Tracks firmware reading | Check shunt and sense path |
| 16 A continuous | FET case and shunt | Stable, no hot spot | Stop and lower the load |

## Limits and risks

1. Rev B is sized for 16 A continuous. The terminal block is rated 16 A UL and the phase buses are 4.6 mm on 2 oz copper.
2. 30 A continuous is not supported by the 4.6 mm copper, the 16 A terminal block or the Q7 source pin.
3. The shunt amplifier inputs are not a Kelvin differential pair. Treat the current reading as a filtered single ended measurement.
4. The board has not been tested. These steps are a plan, not a record of a tested board.
