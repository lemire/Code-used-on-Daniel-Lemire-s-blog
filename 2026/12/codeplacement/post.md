# Same instructions, different speed: code placement

It can happen that by making trivial changes to your code, you drastically change the performance. Each function may still be compiled to the same machine instructions, but they are laid out differently. That's often called *code placement*.

Code placement can impact your performance in different ways.

1. Branch predictors. To run quickly, our processors try to predict upcoming branches. The `if` clause that you put in your code? The processor might predict it before it can evaluate the predicate. The predictor may keep its statistics in tables indexed by a hash of the branch address and of the recent history of branches. Two branches can land in the same entry and harm branch prediction and, thus, drastically reduce the performance. Move the code and you change which branches collide.
2. Reading instructions. Instructions are fetched in blocks. A loop that straddles a boundary may need one more fetch per iteration.

When a small change produces a speed difference, be suspicious. Check the instruction count. If it is the same, you may be measuring an effect due to code placement.

Let me measure the second one on an Apple M4 Max. The function below starts on a 16 KB page. The padding puts the first instruction of the loop on the last four bytes of that page.

```c
__attribute__((noinline, aligned(16384)))
uint64_t kernel(uint64_t n) {
  // The function itself starts on a page. Skip 16368 bytes so the add
  // below is four bytes before the next page.
  asm volatile("b 1f\n\t.fill 16368,1,0\n1:");
  uint64_t s = 0;
  for (uint64_t i = 0; i < n; i++) {
    asm volatile("add %[s], %[s], #1" : [s] "+r"(s));
  }
  return s;
}
```

Apple Clang 17 at `-O3` compiles the loop to `add`, `subs`, `b.ne`. The `add` is the last instruction of the page:

```
0x100007ffc   add    x8, x8, #1
0x100008000   subs   x0, x0, #1
0x100008004   b.ne   0x100007ffc
```

On a performance core, this takes 0.45 ns per iteration. We can do better.

The `-falign-loops=N` flag tells the compiler to start each loop at an address that is a multiple of N bytes. If the loop would begin in the middle of that block, the compiler adds padding before it.

The loop starts at `0x100007ffc`. The next multiple of 8 is `0x100008000`, four bytes later, and that address is the first byte of the next page. I pass `-falign-loops=8` to move the loop there. The padding is one `nop`.

```
0x100007ffc   nop
0x100008000   add    x8, x8, #1
0x100008004   subs   x0, x0, #1
0x100008008   b.ne   0x100008000
```

![Before, the branch returns across the 16 KB page on every iteration. With -falign-loops=8, the nop stays behind and the loop stays on the next page.](layout.webp)

The same three instructions then take 0.23 ns per iteration, about one cycle. The 0.45 ns result is about two cycles. Our code crossed a memory page (16 KB on this machine), thus causing a one-cycle penalty.

![Nanoseconds per iteration](page.webp)

Calling `-falign-loops` on every file pads every loop, by up to N-1 bytes. Those bytes sit in the instruction cache. They may cause other performance issues. Thus it is not likely true that adding `-falign-loops` as a compiler flag is helpful. However, in this one case, it illustrates the effect of code placement.

Triggering branch mispredictions due to code placement is harder to simulate, but it definitely does happen. All of a sudden, your code gets terrible at predicting a given branch and your code stalls.

It can be tricky to solve code placement issues. Thankfully, the effect is often small, a few percentage points. Profile-guided optimization (PGO) might help.

[My source code is available](https://github.com/lemire/Code-used-on-Daniel-Lemire-s-blog/tree/master/2026/12/codeplacement).
