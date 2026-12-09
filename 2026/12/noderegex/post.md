# Each extra a doubles the time of this regular expression

```js
/^(a+)+$/.test('a'.repeat(30) + 'b');
```

Thirty letters `a`, then a `b`. `(a+)+` is one or more groups, and each group is one or more `a`'s. The `^` and the `$` require the match to cover the whole string. The string ends in `b`, so the result is false. I timed it on an Apple M4 Max in Node.js 25.9.0 (V8 14.1.146). It takes 4.7 seconds.

Twenty-nine `a`'s take 2.3 seconds. Twenty-eight take 1.2 seconds. One fewer `a` cuts the time in half.

Let me vary the length. Call the number of `a`'s `k`.

```js
/^(a+)+$/.test('a'.repeat(k) + 'b');
```

The times are medians: seven runs up to 24 letters, five up to 27, and three after that.

| k | milliseconds |
|---:|---:|
| 20 | 4.48 |
| 21 | 9.35 |
| 22 | 18.3 |
| 23 | 36.0 |
| 24 | 71.6 |
| 25 | 145 |
| 26 | 289 |
| 27 | 580 |
| 28 | 1,172 |
| 29 | 2,346 |
| 30 | 4,715 |

![From 25 a's to 30, milliseconds to reject the string. Each bar is twice the bar above it.](times.webp)

That's called catastrophic backtracking. From thirty letters, ten more is a factor of 1,024. Forty `a`'s would take about 80 minutes. I stopped at thirty.

```js
/^(a+)+$/.test('a'.repeat(100000));
```

Without the `b`, the same pattern matches 100,000 `a`'s in 0.027 ms, median of seven runs. `a+` is greedy. The first group takes the whole run, the `$` succeeds, and the engine stops.

The `b` makes that greedy split fail. Backtracking then walks every split of the run. The string `aaab` has four of them, and the picture is in the order the engine tries them.

![The string aaab, and the four ways to split its three a's. Each split leaves the b, so the match fails.](splits.webp)

Between three letters there are two gaps. Each gap is a place where a group can end. Two independent choices give four splits, and the `b` rejects all four.

`k` letters have `k - 1` gaps, and 2^(k-1) splits. Thirty letters give 2^29 splits, which is 536,870,912. The measured 4,715 milliseconds over that many splits is 8.8 nanoseconds per split.

```js
/^a+$/.test('a'.repeat(100000) + 'b');
```

`a+` matches the same strings. One hundred thousand `a`'s followed by a `b` is rejected in 0.056 ms, median of seven runs.

[My source code is available](https://github.com/lemire/Code-used-on-Daniel-Lemire-s-blog/tree/master/2026/12/noderegex).
