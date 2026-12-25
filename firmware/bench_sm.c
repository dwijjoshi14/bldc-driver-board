#include "bench_sm.h"

#define SUPPLY_GOOD_MS 20u
#define PRECHARGE_MS 50u

static bench_fault_t active_fault(const bench_inputs_t *in, bool check_supply) {
    if (!in->estop_ok) return BENCH_FAULT_ESTOP;
    if (!in->nfault_ok) return BENCH_FAULT_NFAULT;
    if (in->overcurrent) return BENCH_FAULT_OVERCURRENT;
    if (check_supply && !in->supply_ok) return BENCH_FAULT_SUPPLY_LOST;
    return BENCH_FAULT_NONE;
}

static void enter_fault(bench_sm_t *sm, bench_fault_t fault) {
    sm->state = BENCH_FAULT;
    sm->fault = fault;
    sm->state_ms = 0;
    sm->supply_good_ms = 0;
}

void bench_sm_init(bench_sm_t *sm) {
    sm->state = BENCH_INIT;
    sm->fault = BENCH_FAULT_NONE;
    sm->state_ms = 0;
    sm->supply_good_ms = 0;
}

bench_outputs_t bench_sm_step(bench_sm_t *sm, const bench_inputs_t *in, uint32_t dt_ms) {
    bench_outputs_t out;
    bool check_supply = (sm->state != BENCH_INIT && sm->state != BENCH_FAULT);
    bench_fault_t fault = active_fault(in, check_supply);

    if (sm->state == BENCH_FAULT) {
        /* Clear is accepted only when every fault source is healthy and enable is low. */
        if (in->clear && !in->enable && active_fault(in, true) == BENCH_FAULT_NONE) {
            sm->state = BENCH_INIT;
            sm->fault = BENCH_FAULT_NONE;
            sm->state_ms = 0;
            sm->supply_good_ms = 0;
        }
    } else if (fault != BENCH_FAULT_NONE) {
        enter_fault(sm, fault);
    } else if (sm->state == BENCH_INIT) {
        sm->state_ms = 0;
        if (in->supply_ok) {
            sm->supply_good_ms += dt_ms;
        } else {
            sm->supply_good_ms = 0;
        }
        if (sm->supply_good_ms >= SUPPLY_GOOD_MS) {
            sm->state = BENCH_PRECHARGE;
            sm->state_ms = 0;
            sm->supply_good_ms = 0;
        }
    } else {
        sm->state_ms += dt_ms;
        if (sm->state == BENCH_PRECHARGE) {
            if (sm->state_ms >= PRECHARGE_MS) {
                sm->state = BENCH_READY;
                sm->state_ms = 0;
            }
        } else if (sm->state == BENCH_READY) {
            if (in->enable) {
                sm->state = BENCH_PWM;
                sm->state_ms = 0;
            }
        } else if (sm->state == BENCH_PWM) {
            if (!in->enable) {
                sm->state = BENCH_READY;
                sm->state_ms = 0;
            }
        }
    }

    out.state = sm->state;
    out.fault = sm->fault;
    out.state_ms = sm->state_ms;
    out.precharge_enable = (sm->state == BENCH_PRECHARGE);
    out.gate_enable = (sm->state == BENCH_PWM);
    out.pwm_enable = (sm->state == BENCH_PWM);
    out.fault_latched = (sm->state == BENCH_FAULT);
    return out;
}
