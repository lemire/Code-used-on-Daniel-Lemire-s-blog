#!/bin/bash
# usage: nopsweep.sh SIMDJSON_TREE JSON_FILE CPU
# Inserts k nops at the start of the icelake prefix_xor, builds the library,
# and reports stage 1 speed and branch mispredictions per pass over the file.
set -e
TREE=$1; FILE=$2; CPU=${3:-10}
HERE=$(cd "$(dirname "$0")" && pwd)
for k in 0 1 3 6 11; do
  d=nop$k
  rm -rf $d-src && cp -r "$TREE" $d-src
  python3 - $d-src/include/simdjson/icelake/bitmask.h $k <<'PY'
import sys
p, k = sys.argv[1], int(sys.argv[2])
s = open(p).read()
h = "simdjson_inline uint64_t prefix_xor(const uint64_t bitmask) {"
i = s.index(h) + len(h)
if k > 0:
    s = s[:i] + "\n  asm volatile(\"" + "nop\\n" * k + "\");" + s[i:]
open(p, "w").write(s)
PY
  cmake -S $d-src -B $d -G Ninja -D CMAKE_BUILD_TYPE=Release > /dev/null
  cmake --build $d --target simdjson > /dev/null
  c++ -O2 -std=c++17 -I$d-src/include "$HERE/stage1.cpp" $d/libsimdjson.a -o stage1-$d -lpthread
  # Two run lengths: the difference removes loading and setup.
  for n in 100 1100; do
    perf stat -x, -o /tmp/nop$n.txt -e br_misp_retired.all_branches taskset -c $CPU ./stage1-$d "$FILE" $n > /dev/null
  done
  misp=$(awk -F, 'FNR==1{f++} /,,/{x[f]=$1} END{printf "%.0f", (x[2]-x[1])/1000}' /tmp/nop100.txt /tmp/nop1100.txt)
  echo "nops=$k GB/s=$(taskset -c $CPU ./stage1-$d "$FILE" 2000) mispredictions/pass=$misp"
done
