# With Zen 6, AMD remains the memory-level parallelism champion

Our processor loads memory from RAM in units of cache lines. On Intel and AMD systems, the cache lines are 64 bytes. To go faster, a processor core can send many memory requests at once. Maybe dozens.

In July I measured how many cache lines one core can keep in flight. AMD was the king. One Zen 5 core, an EPYC 9R45 on an AWS `m8a.large`, kept 58 lines in flight and reached 24.5 GiB/s. The best Intel core, a Granite Rapids Xeon 6975P-C, kept 30 and reached 13.3 GiB/s. Graviton 5 kept 19 and reached 12.0 GiB/s, at 96 ns. See my July post [Memory-level parallelism: AMD is the king](https://lemire.me/blog/2026/07/25/memory-level-parallelism-amd-is-the-king/) for details.

We have new processors. I tried a Zen 6c, a Zen 5c, and Intel's Clearwater Forest E-core. I added them to that chart. The blue lines are the July AWS runs. The orange line is the Zen 6c, the teal line is the Zen 5c, and the purple line is the Xeon 6990E+.

The Zen 6c is an AMD EPYC 9996: 256 cores, 600 W, and 16×64 GB of DDR5-8000. Thanks to [Erwan Velu](https://x.com/erwanaliasr1) for access to that machine.

The program is the same [testingmlp](https://github.com/lemire/testingmlp) pointer chase. We build an array of 1 GiB as one random cycle: each 64-bit word stores the index of the next word. The address of the next load is determined by reading the current position, so one pass over the chain measures memory latency. To benchmark memory-level parallelism, we do several passes at once, from different starting points. I call each pass a lane. Bandwidth increases with the number of lanes until the core can no longer scale.

![Bandwidth against the number of independent memory lanes, for Intel, AMD and Graviton, with a Zen 6c, a Zen 5c and a Xeon 6990E+ added to the July AWS runs](mlp-panels.webp)

| Processor | Machine | Latency | Peak bandwidth | Concurrency |
|---|---|---|---|---|
| AMD EPYC 9996, Zen 6c | December | 109 ns | 29.5 GiB/s | 54 |
| AMD EPYC 9R45, Zen 5 (Turin) | AWS `m8a.large` | 142 ns | 24.5 GiB/s | 58 |
| AMD EPYC 9845, Zen 5c | December | 145 ns | 17.6 GiB/s | 43 |
| Intel Xeon 6975P-C, Granite Rapids | AWS `m8i.large` | 133 ns | 13.3 GiB/s | 30 |
| AWS Graviton 5 | AWS `m9g.large` | 96 ns | 12.0 GiB/s | 19 |
| Intel Xeon 6990E+, Clearwater Forest | December | 110 ns | 11.8 GiB/s | 22 |

Concurrency is our estimate of the number of lanes that the core can sustain.

On the AMD panel the Zen 6c stays above the Zen 5 line. Near 90 lanes it reaches 29.5 GiB/s, about 20% above the AWS Zen 5 result. The latency of the Zen 6c machine is much better (109 ns against 142 ns). It sustains 54 misses in flight, which is slightly worse than the 58 on Zen 5.

*Credit*. Thanks to Erwan Velu ([@erwanaliasr1](https://x.com/erwanaliasr1) on X) for access to the EPYC 9996.

[My source code is available](https://github.com/lemire/Code-used-on-Daniel-Lemire-s-blog/tree/master/2026/12/mlp).
