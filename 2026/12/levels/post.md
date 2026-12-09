# The x86-64 levels do not match the hardware

When you compile code for x86-64 processors, you must decide which instructions the compiler may use. If you target the oldest x86-64 processors, your binary runs everywhere, but it cannot use most of what recent processors offer. If you target a recent processor, your binary may crash on an older machine.

In 2020, AMD, Intel, Red Hat and SUSE agreed on four *microarchitecture levels*. They are part of the x86-64 psABI, and both GCC and LLVM accept them as `-march=x86-64-v2`, `-march=x86-64-v3` and so forth.

| Level | Main additions | Roughly |
|-------|----------------|---------|
| v1 | SSE, SSE2, CMOV | the first x86-64 processors (2003) |
| v2 | SSE3, SSSE3, SSE4.1, SSE4.2, POPCNT, CMPXCHG16B | Intel Nehalem (2008) |
| v3 | AVX, AVX2, BMI1, BMI2, FMA, LZCNT, MOVBE, F16C | Intel Haswell (2013) |
| v4 | AVX-512 F, BW, CD, DQ, VL | Intel Skylake-X (2017) |

The idea is sound. Instead of saying "this binary needs AVX2, BMI2, FMA and LZCNT", a Linux distribution can say "this binary needs v3". Red Hat Enterprise Linux 10 requires v3, for example.

Unfortunately, the levels were drawn in the wrong places. They do not match the hardware that people actually own.


Take v3. It describes Haswell. But Haswell supports the carry-less multiplication instruction (PCLMULQDQ) and the AES instructions. In fact, Intel added both with Westmere, in 2010, three years before Haswell. AMD has had them since Bulldozer. I am not aware of a v3 processor shipped without carry-less multiplication. AES was left off a few mobile parts, such as the Core i3-4000M, which still has carry-less multiplication.

Yet v3 does not include them. If you compile with `-march=x86-64-v3`, the compiler will not emit `pclmulqdq` or `aesenc`, and your code cannot use the corresponding intrinsics without extra flags.

Why should you care? Carry-less multiplication is not just for cryptography. In the simdjson library, we use it to find which characters are inside a string: a prefix XOR over a 64-bit mask is a single carry-less multiplication by all ones. It is also how fast CRC32 computations are done. Without it, a "Haswell" binary must fall back on slower code on every machine that has the instruction.

So v3 is not Haswell. It is a processor that never existed.

The v4 level is worse. It is defined by the first AVX-512 subsets: F, BW, CD, DQ and VL. That is what the Skylake-X and Skylake-SP processors offered in 2017, along with their successors, Cascade Lake and Cooper Lake.

These processors have a known problem. When they run heavy 512-bit instructions, the core lowers its clock frequency, and it stays at the lower frequency for some time after the 512-bit code is done. If only a small part of your program uses AVX-512, you may make the rest of the program slower. The compiler writers know it: when you tune for `skylake-avx512`, both GCC and LLVM prefer 256-bit vectors by default.

Later processors fixed this. On Ice Lake and later Intel processors, the frequency penalty is small. On AMD Zen 4 and Zen 5, there is none to speak of. These later processors also brought the instructions that make AVX-512 useful: VBMI and VBMI2 (byte permutations, compress and expand on bytes and words), BITALG, VPOPCNTDQ, IFMA, VNNI, GFNI, VAES and VPCLMULQDQ.

So the v4 level includes the early processors where you may not want to use AVX-512, and it leaves out the instructions that make AVX-512 worth using. In simdjson, our AVX-512 kernel (`icelake`) requires VBMI2. We do not run it on Skylake-X: on those processors, we use our AVX2 kernel (`haswell`). simdjson compiled for v4 gains nothing from it.


I propose to fix the levels by adding what the real processors have. I call them v2+, v3+ and v4+.

| Level | Definition | Flags | processors |
|-------|------------|-------|-----------------|
| v2+ | v2 + PCLMUL + AES | `-march=x86-64-v2 -mpclmul -maes` | Intel Westmere (2010) |
| v3+ | v3 + PCLMUL + AES | `-march=x86-64-v3 -mpclmul -maes` | Intel Haswell (2013) |
| v4+ | v4 + VBMI, VBMI2, BITALG, VPOPCNTDQ, VNNI, IFMA, GFNI, VAES, VPCLMULQDQ | `-march=x86-64-v4 -mavx512vbmi -mavx512vbmi2 -mavx512bitalg -mavx512vpopcntdq -mavx512vnni -mavx512ifma -mgfni -mvaes -mvpclmulqdq -mpclmul -maes` | Intel Ice Lake (2019) |


What do you lose?

- With v2+, you leave out Nehalem and a few low-end Pentium and Celeron parts that had AES disabled. These are old machines.
- With v3+, you leave out those few mobile parts.
- With v4+, you leave out Skylake-X, Cascade Lake and Cooper Lake. Those processors can still run your v3+ binary at full speed, and possibly faster than they would run AVX-512 code.

What do you get? With v4+, you target Ice Lake, Tiger Lake, Rocket Lake, Sapphire Rapids, Emerald Rapids, Granite Rapids, and AMD Zen 4 and Zen 5. That is most of the AVX-512 hardware sold today, and all of the AVX-512 hardware where AVX-512 is clearly a win.

