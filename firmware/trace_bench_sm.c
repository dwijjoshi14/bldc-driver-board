#include <stdbool.h>
#include <stdio.h>

#include "bench_sm.h"

static const char *state_name(bench_state_t s) {
    switch (s) {
        case BENCH_INIT: return "INIT";
        case BENCH_PRECHARGE: return "PRECHARGE";
        case BENCH_READY: return "READY";
        case BENCH_PWM: return "PWM";
        case BENCH_FAULT: return "FAULT";
    }
    return "?";
}

static const char *fault_name(bench_fault_t f) {
    switch (f) {
        case BENCH_FAULT_NONE: return "NONE";
        case BENCH_FAULT_ESTOP: return "ESTOP";
        case BENCH_FAULT_NFAULT: return "NFAULT";
        case BENCH_FAULT_OVERCURRENT: return "OVERCURRENT";
        case BENCH_FAULT_SUPPLY_LOST: return "SUPPLY_LOST";
    }
    return "?";
}

int main(void) {
    bench_sm_t sm;
    bench_sm_init(&sm);
    printf("t_ms,state,fault,precharge,gate,pwm,latched\n");
    bench_state_t prev = BENCH_FAULT;
    bench_fault_t prev_fault = BENCH_FAULT_ESTOP;
    for (int t = 0; t < 240; t++) {
        bench_inputs_t in = { true, true, true, false, false, false };
        if (t < 10) in.supply_ok = false;
        if (t >= 90 && t < 110) in.enable = true;
        if (t >= 110 && t < 130) {
            in.overcurrent = true;
            in.enable = false;
        }
        if (t >= 120 && t < 130) in.clear = true;
        if (t >= 130 && t < 150) {
            in.clear = true;
            in.enable = false;
        }
        bench_outputs_t out = bench_sm_step(&sm, &in, 1);
        if (out.state != prev || out.fault != prev_fault) {
            printf("%d,%s,%s,%d,%d,%d,%d\n", t, state_name(out.state), fault_name(out.fault),
                   out.precharge_enable ? 1 : 0, out.gate_enable ? 1 : 0,
                   out.pwm_enable ? 1 : 0, out.fault_latched ? 1 : 0);
            prev = out.state;
            prev_fault = out.fault;
        }
    }
    return 0;
}
