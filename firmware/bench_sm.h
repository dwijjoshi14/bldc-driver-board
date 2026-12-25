#ifndef BENCH_SM_H
#define BENCH_SM_H

#include <stdbool.h>
#include <stdint.h>

typedef enum {
    BENCH_INIT = 0,
    BENCH_PRECHARGE,
    BENCH_READY,
    BENCH_PWM,
    BENCH_FAULT
} bench_state_t;

typedef enum {
    BENCH_FAULT_NONE = 0,
    BENCH_FAULT_ESTOP,
    BENCH_FAULT_NFAULT,
    BENCH_FAULT_OVERCURRENT,
    BENCH_FAULT_SUPPLY_LOST
} bench_fault_t;

typedef struct {
    bool supply_ok;
    bool estop_ok;
    bool nfault_ok;
    bool overcurrent;
    bool enable;
    bool clear;
} bench_inputs_t;

typedef struct {
    bench_state_t state;
    bench_fault_t fault;
    uint32_t state_ms;
    uint32_t supply_good_ms;
} bench_sm_t;

typedef struct {
    bench_state_t state;
    bench_fault_t fault;
    uint32_t state_ms;
    bool precharge_enable;
    bool gate_enable;
    bool pwm_enable;
    bool fault_latched;
} bench_outputs_t;

void bench_sm_init(bench_sm_t *sm);
bench_outputs_t bench_sm_step(bench_sm_t *sm, const bench_inputs_t *in, uint32_t dt_ms);

#endif
