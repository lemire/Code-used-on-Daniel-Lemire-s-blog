#!/usr/bin/env python3
"""driver.py build <cc> | time | run <cc>   (cc: gcc or ftlc)
Same sources and flags (-O3 -march=native) for both compilers."""
import sys, os, subprocess, time, json, glob, concurrent.futures as cf
H = os.path.expanduser("~/ftlcbench"); S = H + "/srcp"; B = H + "/bench"; HN = B + "/harness"
G = os.path.expanduser("~/opt/gcc-16.2.0/bin/"); F = H + "/scripts/ftlc-wrap.py"
def g(*p): return sorted(sum((glob.glob(S + "/" + x) for x in p), []))
CT = S + "/counters/include"
def drop(l, *names): return [x for x in l if os.path.basename(x) not in names]
SD = S + "/SIMDCompressionAndIntersection"; FP = S + "/FastPFOR"
LIBSD = [f"{SD}/src/{x}" for x in "bitpacking.cpp integratedbitpacking.cpp simdbitpacking.cpp usimdbitpacking.cpp simdintegratedbitpacking.cpp intersection.cpp varintdecode.c streamvbyte.c simdpackedsearch.c simdpackedselect.c frameofreference.cpp for.c codecfactory.cpp".split()]
LIBFP = [f"{FP}/src/{x}" for x in "bitpacking.cpp bitpackingaligned.cpp bitpackingunaligned.cpp codecfactory.cpp horizontalbitpacking.cpp simdbitpacking.cpp simdunalignedbitpacking.cpp streamvbyte.c varintdecode.c".split()]
DATA = S + "/simdjson/jsonexamples"
T = {  # name: (sources, include dirs, extra flags, run command arguments)
 "simdjson": ([HN + "/simdjson_bench.cpp", S + "/simdjson/singleheader/simdjson.cpp"], [S + "/simdjson/singleheader", HN], [], [DATA + "/twitter.json", DATA + "/citm_catalog.json"]),
 "simdutf": ([HN + "/simdutf_bench.cpp", S + "/simdutf/src/simdutf.cpp"], [S + "/simdutf/include", S + "/simdutf/src"], [], [os.path.expanduser("~/subench/data")]),
 "ada": ([HN + "/ada_bench.cpp", S + "/ada/src/ada.cpp"], [S + "/ada/include", S + "/ada/src", HN], [], [H + "/build/gcc/ada/_deps/url-dataset-src/out.txt"]),
 "fast_float": ([S + "/fast_float/benchmarks/benchmark.cpp", S + "/fast_float/benchmarks/benchmark_hints.cpp"], [S + "/fast_float/include", CT], ["-DBENCHMARK_DATA_DIR=\"" + H + "/build/gcc/fast_float/benchmarks/data\""], []),
 "CRoaring": ([HN + "/croaring_bench.c"] + g("CRoaring/src/*.c", "CRoaring/src/*/*.c"), [S + "/CRoaring/include", S + "/CRoaring/include/roaring"], [], [S + "/CRoaring/benchmarks/realdata"]),
 "FastPFOR": ([FP + "/src/codecs.cpp"] + LIBFP, [FP + "/headers", CT], [], ["--clusterdynamicsmall"]),
 "SIMDCompAndInter": ([SD + "/src/benchintersection.cpp"] + LIBSD, [SD + "/include"], [], ["-u", "-S", "18", "-l", "3"]),
 "simdcomp": ([S + "/simdcomp/benchmarks/bitpackingbenchmark.cpp"] + g("simdcomp/src/*.c"), [S + "/simdcomp/include", CT], [], []),
 "streamvbyte": ([S + "/streamvbyte/tests/perf.c"] + [f"{S}/streamvbyte/src/{x}.c" for x in "streamvbyte_encode streamvbyte_decode streamvbytedelta_encode streamvbytedelta_decode streamvbyte_0124_encode streamvbyte_0124_decode streamvbyte_zigzag".split()], [S + "/streamvbyte/include", S + "/streamvbyte/src", S + "/sea_counters/include"], [], []),
 "xor_singleheader": ([S + "/xor_singleheader/benchmarks/bench.c"], [S + "/xor_singleheader/include"], [], []),
 "fastmod": ([S + "/fastmod/tests/modnbenchmark.cpp"], [S + "/fastmod/include"], [], []),
 "EWAHBoolArray": ([S + "/EWAHBoolArray/benchmarks/benchmark.cpp"], [S + "/EWAHBoolArray/include"], [], []),
 "fastbase64": ([S + "/fastbase64/benchmarks/basic_benchmark.c"] + [f"{S}/fastbase64/src/{x}.c" for x in "chromiumbase64 quicktimebase64 scalarbase64 klompavxbase64 fastavxbase64".split()], [S + "/fastbase64/include"], ["-DHAVE_AVX2"], []),
}
FL = ["-include", HN + "/samerand.h", "-O3", "-march=native", "-w", "-DNDEBUG"]
def cc(s, c): return F if c == "ftlc" else (G + ("gcc" if s.endswith(".c") else "g++"))
def std(s): return "-std=gnu17" if s.endswith(".c") else "-std=c++20"
def env(): e = dict(os.environ); e["LD_LIBRARY_PATH"] = os.path.expanduser("~/opt/gcc-16.2.0/lib64"); return e
def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env())
    if r.returncode: raise RuntimeError(" ".join(cmd)[:300] + "\n" + r.stdout[-300:] + r.stderr[-1800:])
def build(name, c, jobs, out):
    src, inc, ex, _ = T[name]; I = [f"-I{i}" for i in inc]
    if c == "ftlc":  # whole program in one command, as its documentation recommends
        sh([F, "--cache=off", "-j", str(jobs)] + (FL if all(x.endswith(".c") for x in src) else FL + ["-std=c++20"]) + ex + I + src + ["-o", out]); return
    od = out + ".o.d"; os.makedirs(od, exist_ok=True)
    cs = [([cc(s, c), std(s)] + FL + ex + I + ["-c", s, "-o", f"{od}/{i}.o"]) for i, s in enumerate(src)]
    with cf.ThreadPoolExecutor(jobs) as p: list(p.map(sh, cs))
    sh([G + "g++", *[f"{od}/{i}.o" for i in range(len(src))], "-o", out, "-lm", "-lpthread"])
def main():
    mode = sys.argv[1]
    if mode == "build":
        c = sys.argv[2]; os.makedirs(f"{B}/bin/{c}", exist_ok=True)
        def one(n):
            try: build(n, c, 4, f"{B}/bin/{c}/{n}"); return f"{n} ok"
            except Exception as e: return f"{n} FAIL {e}"
        with cf.ThreadPoolExecutor(13) as p:
            for r in p.map(one, T): print(c, r, flush=True)
    elif mode == "time":
        reps = int(sys.argv[2]); jobs = int(sys.argv[3]); res = {}
        os.makedirs(B + "/tmp", exist_ok=True)
        for n in (sys.argv[4:] or T):
            for c in ("gcc", "ftlc"):
                ts = []
                for _ in range(reps):
                    t = time.perf_counter(); build(n, c, jobs, f"{B}/tmp/{n}.{c}.{jobs}"); ts.append(time.perf_counter() - t)
                print(f"{n}\t{c}\tj{jobs}\t{min(ts):.3f}\t{sorted(ts)[len(ts)//2]:.3f}\t{os.path.getsize(f'{B}/tmp/{n}.{c}.{jobs}')}", flush=True)
    elif mode == "run":
        c, tag = sys.argv[2], sys.argv[3]; os.makedirs(f"{B}/res", exist_ok=True)
        for n in (sys.argv[4:] or T):
            r = subprocess.run([f"{B}/bin/{c}/{n}"] + T[n][3], capture_output=True, text=True, env=env(), cwd=S + "/" + {"SIMDCompAndInter": "SIMDCompressionAndIntersection"}.get(n, n), timeout=600)
            open(f"{B}/res/{n}.{c}.{tag}.txt", "w").write(r.stdout + "\n#stderr\n" + r.stderr[-3000:] + f"\n#rc {r.returncode}\n")
            print(n, c, "rc", r.returncode, flush=True)
main()
