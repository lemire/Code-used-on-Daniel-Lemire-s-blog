#!/usr/bin/env python3
# Thin wrapper around ftlc: drops GCC-only flags that FTLC rejects, exposes the
# system's Linux headers, and stubs personality() (used by Google Benchmark).
import os, sys
H = os.path.expanduser("~/ftlcbench")
DROP = {"-mno-avx256-split-unaligned-load", "-mno-avx256-split-unaligned-store", "-Werror"}
a = [x for x in sys.argv[1:] if x not in DROP]
extra = ["-idirafter", H + "/sysinc"]
if any(x.endswith(("benchmark.cc", "sysinfo.cc")) for x in a): extra += ["-include", H + "/scripts/compat.h"]
f = H + "/toolchain/ftlc"
os.execv(f, [f] + a + extra)
