// Shared timing helper: best-of-N wall-clock time, prints "name value unit".
#pragma once
#include <algorithm>
#include <chrono>
#include <cstdio>
template <class F> double best_ns(F f, double min_total_ns = 3e8) {
  using clk = std::chrono::steady_clock;
  double best = 1e300, total = 0;
  for (int i = 0; i < 3; i++) f();
  int n = 0;
  while (total < min_total_ns || n < 20) {
    auto t0 = clk::now(); f(); auto t1 = clk::now();
    double t = std::chrono::duration<double, std::nano>(t1 - t0).count();
    best = std::min(best, t); total += t; n++;
  }
  return best;
}
