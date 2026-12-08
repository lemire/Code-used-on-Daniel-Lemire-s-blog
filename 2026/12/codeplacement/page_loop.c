// A three-instruction loop whose first instruction is the last instruction
// of a 16 KB page. clang -O3 -falign-loops=8 moves the loop to the next page.
//
//   clang -O3 -falign-loops=8 page_loop.c
#include <stdint.h>
#include <stdio.h>
#include <mach/mach_time.h>
#include <pthread/qos.h>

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

int main(void) {
  pthread_set_qos_class_self_np(QOS_CLASS_USER_INTERACTIVE, 0);
  const uint64_t n = 200000000ull;
  kernel(n / 10);
  mach_timebase_info_data_t tb;
  mach_timebase_info(&tb);
  uint64_t best = ~0ull;
  for (int r = 0; r < 7; r++) {
    uint64_t t0 = mach_absolute_time();
    uint64_t s = kernel(n);
    uint64_t t1 = mach_absolute_time();
    if (s != n) return 2;
    if (t1 - t0 < best) best = t1 - t0;
  }
  double ns = (double)best * tb.numer / tb.denom / (double)n;
  printf("%.3f ns/iter\n", ns);
  return 0;
}
