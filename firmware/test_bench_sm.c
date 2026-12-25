#include <stdio.h>
#include <string.h>

#include "bench_sm.h"

static int checks = 0;
static int failures = 0;

#define CHECK(cond, msg) do { \
    checks++; \
    if (!(cond)) { \
        failures++; \
        printf("FAIL line %d: %s\n", __LINE__, msg); \
    } \
} while (0)

static bench_inputs_t healthy(void) {
    bench_inputs_t in = { true, true, true, false, false, false };
    return in;
}

static bench_outputs_t run(bench_sm_t *sm, bench_inputs_t *in, int ms) {
    bench_outputs_t out = { 0 };
    for (int i = 0; i < ms; i++) out = bench_sm_step(sm, in, 1);
    return out;
}

static void bring_to_ready(bench_sm_t *sm) {
    bench_inputs_t in = healthy();
    run(sm, &in, 20);
    run(sm, &in, 50);
}

int main(void) {
    bench_sm_t sm;
    bench_inputs_t in;
    bench_outputs_t out;

    /* 1. Start state and outputs. */
    bench_sm_init(&sm);
    in = healthy();
    out = bench_sm_step(&sm, &in, 1);
    CHECK(out.state == BENCH_INIT, "start in INIT");
    CHECK(!out.gate_enable && !out.pwm_enable && !out.precharge_enable && !out.fault_latched, "all outputs off at start");

    /* 2. Supply must be good for 20 ms before precharge. */
    in = healthy();
    in.supply_ok = false;
    out = run(&sm, &in, 10);
    CHECK(out.state == BENCH_INIT, "no precharge without supply");
    in.supply_ok = true;
    out = run(&sm, &in, 19);
    CHECK(out.state == BENCH_INIT, "19 ms supply good stays in INIT");
    out = run(&sm, &in, 1);
    CHECK(out.state == BENCH_PRECHARGE && out.precharge_enable, "20 ms supply good enters PRECHARGE");

    /* 3. Precharge lasts 50 ms and then reaches READY with gate off. */
    out = run(&sm, &in, 49);
    CHECK(out.state == BENCH_PRECHARGE, "49 ms precharge still active");
    out = run(&sm, &in, 1);
    CHECK(out.state == BENCH_READY, "50 ms precharge reaches READY");
    CHECK(!out.precharge_enable && !out.gate_enable && !out.pwm_enable, "READY keeps all outputs off");

    /* 4. Enable in READY turns on gate and PWM. */
    in.enable = true;
    out = bench_sm_step(&sm, &in, 1);
    CHECK(out.state == BENCH_PWM && out.gate_enable && out.pwm_enable, "enable enters PWM");

    /* 5. Releasing enable returns to READY. */
    in.enable = false;
    out = bench_sm_step(&sm, &in, 1);
    CHECK(out.state == BENCH_READY && !out.gate_enable && !out.pwm_enable, "enable low returns to READY");

    /* 6. E stop in PWM latches a fault and turns outputs off. */
    in.enable = true;
    run(&sm, &in, 1);
    in.estop_ok = false;
    out = bench_sm_step(&sm, &in, 1);
    CHECK(out.state == BENCH_FAULT && out.fault == BENCH_FAULT_ESTOP && out.fault_latched, "E stop latches fault");
    CHECK(!out.gate_enable && !out.pwm_enable && !out.precharge_enable, "fault turns outputs off");

    /* 7. Clear while E stop is still pressed is refused. */
    in.clear = true;
    in.enable = false;
    out = run(&sm, &in, 5);
    CHECK(out.state == BENCH_FAULT && out.fault == BENCH_FAULT_ESTOP, "clear refused while E stop active");

    /* 8. Clear with enable high is refused. */
    in.estop_ok = true;
    in.enable = true;
    out = run(&sm, &in, 2);
    CHECK(out.state == BENCH_FAULT, "clear refused while enable high");

    /* 9. Clear with enable low and all healthy returns to INIT. */
    in.enable = false;
    out = bench_sm_step(&sm, &in, 1);
    CHECK(out.state == BENCH_INIT && out.fault == BENCH_FAULT_NONE && !out.fault_latched, "clear returns to INIT");
    in.clear = false;

    /* 10. Gate driver nFAULT latches a fault. */
    bench_sm_init(&sm);
    bring_to_ready(&sm);
    in = healthy();
    in.nfault_ok = false;
    out = bench_sm_step(&sm, &in, 1);
    CHECK(out.state == BENCH_FAULT && out.fault == BENCH_FAULT_NFAULT, "nFAULT latches fault");

    /* 11. Overcurrent latches a fault. */
    bench_sm_init(&sm);
    bring_to_ready(&sm);
    in = healthy();
    in.overcurrent = true;
    out = bench_sm_step(&sm, &in, 1);
    CHECK(out.state == BENCH_FAULT && out.fault == BENCH_FAULT_OVERCURRENT, "overcurrent latches fault");

    /* 12. Supply loss in READY latches a fault. */
    bench_sm_init(&sm);
    bring_to_ready(&sm);
    in = healthy();
    in.supply_ok = false;
    out = bench_sm_step(&sm, &in, 1);
    CHECK(out.state == BENCH_FAULT && out.fault == BENCH_FAULT_SUPPLY_LOST, "supply loss latches fault");

    /* 13. A fault during precharge latches. */
    bench_sm_init(&sm);
    in = healthy();
    run(&sm, &in, 20);
    in.overcurrent = true;
    out = bench_sm_step(&sm, &in, 1);
    CHECK(out.state == BENCH_FAULT && out.fault == BENCH_FAULT_OVERCURRENT, "fault during precharge latches");

    /* 14. A supply dip during the 20 ms qualification restarts the timer. */
    bench_sm_init(&sm);
    in = healthy();
    in.supply_ok = false;
    run(&sm, &in, 2);
    in.supply_ok = true;
    run(&sm, &in, 15);
    in.supply_ok = false;
    out = bench_sm_step(&sm, &in, 1);
    CHECK(out.state == BENCH_INIT, "supply dip restarts qualification");
    in.supply_ok = true;
    out = run(&sm, &in, 19);
    CHECK(out.state == BENCH_INIT, "timer restarted from zero");
    out = run(&sm, &in, 1);
    CHECK(out.state == BENCH_PRECHARGE, "precharge after full 20 ms requalification");

    printf("%d checks, %d failures\n", checks, failures);
    return failures ? 1 : 0;
}
