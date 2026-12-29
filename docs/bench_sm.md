# Bench interlock state machine

This is a small C11 state machine for rev B bring up. It sits between the bench operator, the gate driver and the PWM outputs. It is written for the driver board, compiled and tested on the host, and ready to flash at bring up.

Source files are in `firmware/`:

1. `bench_sm.h` and `bench_sm.c` hold the state machine.
2. `test_bench_sm.c` holds 14 cases and 22 checks.
3. `trace_bench_sm.c` writes a deterministic trace to `reports/bench_sm_trace.csv`.

Run the checks with:

```bash
cd firmware
make test
make trace
```

The test run reports `22 checks, 0 failures`. It uses `gcc -std=c11 -Wall -Wextra -Werror`. The build treats warnings as errors.

## States and timing

| State | Meaning | Outputs |
| --- | --- | --- |
| INIT | Wait for a healthy supply for 20 ms | All off |
| PRECHARGE | Enable the precharge path for 50 ms | Precharge on |
| READY | Supply and driver are healthy | All off |
| PWM | Enable is high in READY | Gate and PWM on |
| FAULT | A fault is latched | All off |

The state machine steps once per millisecond in the trace and tests. It counts a supply good time of 20 ms before it enters PRECHARGE. A supply dip during that window restarts the count from zero. PRECHARGE lasts 50 ms and then enters READY. Enable high in READY enters PWM. Enable low in PWM returns to READY. A fault in any active state latches FAULT with one of four causes: emergency stop, gate driver nFAULT, overcurrent, or supply loss.

Clear is accepted only when every fault source is healthy and enable is low. Clear is refused while a fault condition is still raised. That rule matches the input state on the driver board: do not restart a motor until the operator releases enable and the cause is gone.

The default trace clears an overcurrent fault after the current is removed, then repeats the 20 ms supply check and the 50 ms precharge. The first precharge starts at 29 ms in the saved trace because the supply is held off for the first 10 ms. The PWM state starts at 90 ms, the overcurrent fault latches at 110 ms, and clear is accepted at 130 ms.

## What is real and what is simulated

1. REAL: the C11 state machine and its 14 host test cases in `firmware/`. The state table, timers and clear rule are the code in this repo.
2. SIMULATED: the browser panel at `https://dwijjoshi14.github.io/demos/fault-sm/` runs a line by line JavaScript port of the same state table with simulated inputs. It is a JavaScript port of the same state table for the browser; the compiled C code is in the repo for board bring up.

## Limits

1. This is a bring up aid, not a safety rated interlock. The real build still needs a hardware emergency stop that removes drive power.
2. The timers assume a 1 ms tick and do not model contact bounce. Add debounce for real switches.
3. The state machine has no current loop and no PWM modulator. It only gates enable.
4. Flashing and bench checks follow fabrication, using the procedure in this guide.
