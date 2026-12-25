CC ?= gcc
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -O2

.PHONY: test trace clean

test: build/test_bench_sm
	./build/test_bench_sm

build/test_bench_sm: bench_sm.c test_bench_sm.c bench_sm.h | build
	$(CC) $(CFLAGS) bench_sm.c test_bench_sm.c -o $@

trace: build/trace_bench_sm
	./build/trace_bench_sm > ../reports/bench_sm_trace.csv

build/trace_bench_sm: bench_sm.c trace_bench_sm.c bench_sm.h | build
	$(CC) $(CFLAGS) bench_sm.c trace_bench_sm.c -o $@

build:
	mkdir -p build

clean:
	rm -rf build
