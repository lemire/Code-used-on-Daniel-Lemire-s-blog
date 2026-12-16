# Instructions per cycle on AMD Zen 6

Our processors work in cycles. Instructions are issued and retired each cycle. We have billions of cycles per second.

To go faster, our processors execute several instructions at once, even on just a single core. We say that our processors are superscalar.

How many depends on the processor and on the software. It used to be that regular code could hardly reach 2 instructions per cycle. Things have changed dramatically over time.

Arguably, the best x64 processors available today are the Zen 6 processors. Let me take them for a spin.

I use fast JSON parsing as a test.  Thanks to [Erwan Velu](https://x.com/erwanaliasr1), I have results from our simdjson benchmarks on an AMD EPYC 9996 (Zen 6c). I also ran the same benchmarks on two older processors.

| processor | core | released |
|---|---|---|
| AMD EPYC 9R14 (AWS c7a) | Zen 4 | 2022 |
| AMD EPYC 9R45 (AWS c8a) | Zen 5 | 2024 (design) |
| AMD EPYC 9996 | Zen 6c, the dense variant | 2026 |

All three processors support advanced data parallelism (AVX-512 instructions), which allows us to process data in blocks of 64 bytes.

Let us look at five JSON parsing tasks. The first three read the same file of tweets: `json2msgpack` converts it all to another format, `partial_tweets` extracts a few fields from each tweet, and `find_tweet` looks for a single tweet. The last two, `kostya` and `large_random`, read many floating-point numbers.

![Instructions per cycle for simdjson On-Demand on five tasks](simdjson.webp)

On average, Zen 4 reaches 3.8 instructions per cycle, Zen 5 reaches 4.7, and Zen 6c reaches 5.0. From Zen 4 to Zen 5 the gain is about 24%. From Zen 5 to Zen 6c it is about 7%.

Zen 6c is ahead of Zen 5 on four of the five tasks, and the gain is largest on `large_random`: 5.0 against 4.4, with Zen 4 at 3.7. The exception is `find_tweet`, where the Zen 5 processor does slightly better. Zen 4 is behind on every task.




AMD has claimed that its Zen 6 processors boost the number of instructions per cycle by almost 30%. We do not get close to such a high increase in this particular benchmark.

No matter. The important point is that we are sustaining 5 instructions per cycle.

Sustaining 5 instructions per cycle on real code (JSON parsing) is now possible on servers. Amazing.

*Credit*. Thanks to Erwan Velu ([@erwanaliasr1](https://x.com/erwanaliasr1) on X) for the access to the Zen 6 hardware.

[My source code is available](https://github.com/lemire/Code-used-on-Daniel-Lemire-s-blog/tree/master/2026/12/zen6).
