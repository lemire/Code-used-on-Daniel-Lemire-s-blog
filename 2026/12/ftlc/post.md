# A C++ compiler that is 40 times faster than GCC

A few hours ago, a compiler called [FTLC](https://github.com/rysana-os/ftlc) appeared. It promises to compile C and C++ much faster. 
FTLC is an unusual compiler. An object file (`.o`) contains your source code, and the machine code is generated when you link. The compiler sees the whole program at once. It optimizes maximally (`-O3`) by default, and the result is a static executable.

I compiled my main C and C++ libraries with it, and I compared it with GCC 16.2. I used version 0.4.24 of FTLC on a server with an Intel Xeon Gold 6548N processor (Emerald Rapids) under Linux. Both compilers get the same flags: `-O3 -march=native`.

For each library, I compile the library and a benchmark program. I use a single core, and I turn off FTLC's cache.

| library | GCC 16 | FTLC | ratio |
|---|---|---|---|
| CRoaring | 18.0 s | 0.25 s | 72 |
| SIMDCompressionAndIntersection | 37.6 s | 0.61 s | 61 |
| simdutf | 10.2 s | 0.22 s | 46 |
| FastPFOR | 36.6 s | 0.87 s | 42 |
| ada | 21.5 s | 0.52 s | 41 |
| streamvbyte | 2.6 s | 0.07 s | 40 |
| fast_float | 8.8 s | 0.26 s | 34 |
| EWAHBoolArray | 2.8 s | 0.09 s | 32 |
| simdcomp | 17.4 s | 0.64 s | 27 |
| simdjson | 10.7 s | 0.41 s | 26 |
| fastmod | 0.80 s | 0.05 s | 18 |
| fastbase64 | 0.82 s | 0.05 s | 15 |
| xor_singleheader | 1.0 s | 0.07 s | 15 |
| **total** | **169 s** | **4.1 s** | **41** |

![GCC compile time divided by FTLC compile time for each library](compile.webp)

What if you tell GCC not to optimize? With `-O0`, GCC needs 78 seconds in total. FTLC with full optimization is still 19 times faster than GCC without optimization.

With all cores available, GCC needs 75 seconds in total and FTLC needs 2.4 seconds. My libraries often have one large source file, and GCC compiles a file on a single core. FTLC does not have this limitation.

I also compiled a complete application: FTLC itself. It is about 225,000 lines of C++ in a single translation unit.

| compiler | time | memory |
|---|---|---|
| GCC 16, `-O3` | 483 s | 6.9 GB |
| FTLC, `-O3`, one core | 11.7 s | 1.4 GB |
| FTLC, `-O3`, all cores | 2.3 s | 2.9 GB |

It is again a factor of 41 on one core. We go from eight minutes to two seconds if we use all cores.

How fast are my libraries? I ran the benchmarks three times with each compiler, alternating, on one core, and I kept the best results. Each library has several benchmarks (from 3 to hundreds), and I report the geometric mean.

![Speed of the FTLC build relative to the GCC 16 build for each library](speed.webp)

For most libraries, FTLC is within 6% of GCC. On average over the 13 libraries, the code is 8% slower.

It is not uniform. Here are a few specific results.

| benchmark | GCC 16 | FTLC |
|---|---|---|
| simdjson, DOM parsing, `twitter.json` | 5.0 GB/s | 4.4 GB/s |
| simdjson, On-Demand, partial tweets | 8.4 GB/s | 7.8 GB/s |
| fast_float, `canada.txt`, 64-bit | 1630 MB/s | 1190 MB/s |
| ada, `url_aggregator` | 68 ns/url | 61 ns/url |
| ada, `can_parse` | 19 ns/url | 24 ns/url |
| CRoaring, successive unions, `census1881` | 393 µs | 242 µs |
| CRoaring, intersection size, `weather_sept_85` | 1.6 ms | 33 ms |

The number parsing in fast_float suffers the most: FTLC executes 55% more instructions than GCC over the whole benchmark.

The worst case happens in CRoaring. Computing the size of the intersection between Roaring bitmaps is about 20 times slower with FTLC. Thankfully, it is a specific bug in FTLC that is easy to fix. Intel processors have two ways to encode the 128-bit instructions: the old one (SSE) and the new one (AVX). If you use the old encoding while the upper part of a wide register is in use, the processor can stall. 
FTLC is open source and it compiles itself in seconds, so I tried to fix it. With the patch, CRoaring as a whole goes from 20% slower than GCC to 4% faster. [My patch is available](https://github.com/lemire/Code-used-on-Daniel-Lemire-s-blog/blob/master/2026/12/ftlc/patches/ftlc-croaring.patch). It is not actually a production-ready patch, but it illustrates that the issue is fixable.

Is FTLC correct? Mostly. FTLC says that it is compatible with GCC 16, but my libraries did not all build out of the box. Five built without any change: EWAHBoolArray, fast_double_parser, fastmod, streamvbyte and xor_singleheader. For the others, I had to use a small wrapper script or edit a few lines. Then I ran our tests.

| library | tests passing with FTLC |
|---|---|
| fast_float | 19 of 19 |
| ada | 386 of 462 |
| simdutf | 93 of 96 |
| simdjson | 156 of 180 |
| CRoaring | 15 of 27 |

Nearly all the missing tests are in programs that FTLC refuses to build. For ada, two test programs do not build, and they hold 76 tests. Only one simdjson test builds and then gives the wrong answer; it simulates memory allocation failures. Two more simdjson tests check that incorrect code is rejected, and FTLC fails them. 

These are some of the issues I found ([small programs to reproduce them](https://github.com/lemire/Code-used-on-Daniel-Lemire-s-blog/tree/master/2026/12/ftlc/bugs)):

- A C function declared inside a C++ namespace, with a parameter type from that namespace, is not matched with its definition in a C file. Most of the missing CRoaring tests fail because of it.
- A `typedef` for a function type in a namespace is an error if two source files include it. This breaks Google Benchmark.
- The `_mm512_setr4_epi32` intrinsic is missing.
- Including `<linux/perf_event.h>` silently gives you nothing.

There are other limitations: FTLC does not produce shared libraries, you cannot link with a library that you only have in binary form, and it has no address sanitizer.

I would not ship software compiled with FTLC today. But a compiler that is 40 times faster than GCC, while generating code that is only 8% slower on average, is impressive.

[My source code is available](https://github.com/lemire/Code-used-on-Daniel-Lemire-s-blog/tree/master/2026/12/ftlc).
