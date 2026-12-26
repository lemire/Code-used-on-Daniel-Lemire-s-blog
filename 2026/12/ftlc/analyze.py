#!/usr/bin/env python3
"""Reads res/<lib>.<cc>.r<k>.txt, keeps the best of the runs per metric, and prints
the speed of the FTLC build relative to the GCC build (above 1: FTLC is faster)."""
import re, sys, math, glob, os, collections
R = sys.argv[1] if len(sys.argv) > 1 else "res"
def parse(lib, text):
    """yields (metric, value, higher_is_better)"""
    out, err = (text.split("\n#stderr\n") + [""])[:2]; sec = ""
    n = collections.Counter()
    for l in out.splitlines():
        p = l.split()
        if lib == "simdjson" and l.endswith("GB/s"): yield p[0], float(p[1]), True
        elif lib == "simdutf" and l.endswith("GB/s"): yield p[0], float(p[-2]), True
        elif lib == "ada" and l.endswith("ns/url"): yield p[0], float(p[1]), False
        elif lib == "fast_float":
            m = re.match(r"# (?:reading .*/)?(\S+.*)", l)
            if l.startswith("# reading") or (l.startswith("# 1") and "price" in l): sec = p[-1].split("/")[-1] if "reading" in l else "prices"
            elif "volume" in l: enc = p[0]
            elif "MB/s" in l: yield f"{sec}/{enc}/{l.split(' :')[0].strip()}", float(re.search(r":\s+([\d.]+) MB/s", l)[1]), True
        elif lib == "CRoaring" and " us " in l: yield f"{p[0]}/{p[1]}", float(p[2]), False
        elif lib == "FastPFOR":
            if l.startswith("#test"): sec = p[1]
            m = re.match(r"#(\S+)\s+-1\s+(\S+)\s+(\S+)\s+-1\s", l)
            if m: yield f"{sec}/{m[1]}/enc", float(m[2]), True; yield f"{sec}/{m[1]}/dec", float(m[3]), True
        elif lib == "SIMDCompAndInter":
            if l.startswith("# size-ratio"): names = l[2:].split()[1:14]
            elif p and re.match(r"^[\d.]+$", p[0]) and len(p) >= 18:
                for k, v in zip(names, p[1:14]): yield f"{p[0]}/{k}", float(v), True
        elif lib == "simdcomp":
            if l.startswith("# ---"): sec = p[2]
            elif len(p) == 7 and p[0].isdigit(): yield f"{sec}/{p[0]}/pack", float(p[5]), True; yield f"{sec}/{p[0]}/unpack", float(p[6]), True
        elif lib == "streamvbyte":
            if l.startswith("=="): sec = l.strip("= ")
            elif "ns/op" in l: yield f"{sec}/{l.split('  ')[1].strip().split()[0]}/{n[sec]}", float(re.search(r"([\d.]+) ns/op", l)[1]), False; n[sec] += 1
        elif lib == "xor_singleheader":
            if l.startswith("testing"): sec = " ".join(p[1:-3])
            elif l.startswith("It took"): yield sec, float(p[2]), False
        elif lib == "EWAHBoolArray":
            if l.startswith("# sparsity"): sec = p[1]
            elif "bits" in l and len(p) == 3: enc = p[1]
            elif len(p) == 6 and p[0].isdigit():
                for k, v in zip(("create", "toarray", "or", "and"), p[1:5]): yield f"{sec}/{enc}/{k}", float(v), False
    if lib == "fastmod":
        for k, v in zip(("fastmod_u64", "modulo", "fastmod_const", "modulo_const", "mask"), re.findall(r"Time: (\d+)", err)): yield k, float(v), False
def load(lib, cc):
    best = {}
    for f in sorted(glob.glob(f"{R}/{lib}.{cc}.r*.txt")):
        for k, v, hi in parse(lib, open(f).read()):
            if v <= 0: continue
            o = best.get(k); best[k] = (v if o is None else (max if hi else min)(o[0], v), hi)
    return best
if __name__ == "__main__":
    libs = sorted({os.path.basename(f).split(".")[0] for f in glob.glob(R + "/*.r1.txt")})
    for lib in libs:
        g, f = load(lib, "gcc"), load(lib, "ftlc"); ks = [k for k in g if k in f]
        if not ks: print(lib, "no data"); continue
        r = {k: (f[k][0] / g[k][0] if g[k][1] else g[k][0] / f[k][0]) for k in ks}
        s = sorted(r, key=r.get); gm = math.exp(sum(map(math.log, r.values())) / len(r))
        print(f"{lib}\tn={len(r)} (gcc {len(g)}, ftlc {len(f)})\tgeomean={gm:.3f}\tmin={r[s[0]]:.3f} {s[0]}\tmax={r[s[-1]]:.3f} {s[-1]}")
        if "-v" in sys.argv:
            for k in ks: print(f"    {k:45s} gcc {g[k][0]:12.3f} ftlc {f[k][0]:12.3f} ratio {r[k]:.2f}")
