#!/bin/bash
# usage: ./check.sh compiler-for-c compiler-for-c++
C=$1; X=$2; T=$(mktemp -d)
t() { n=$1; shift; if "$@" -o $T/$n >$T/$n.log 2>&1 && $T/$n >/dev/null; then echo "$n ok"; else echo "$n FAIL: $(grep -m1 -E 'error|undefined' $T/$n.log | cut -c1-160)"; fi; }
$C -O2 -c ns_b.c -o $T/ns_b.o; $X -O2 -c ns_a.cpp -o $T/ns_a.o
t extern_c_in_namespace $X $T/ns_a.o $T/ns_b.o
t goto_in_inline $C -O2 goto_b.c goto_a.c
t function_typedef $X -O2 fntype_a.cpp fntype_b.cpp
t mm512_setr4_epi32 $C -O2 -march=native setr4.c
t linux_perf_event $C -O2 perf_event.c
rm -r $T
