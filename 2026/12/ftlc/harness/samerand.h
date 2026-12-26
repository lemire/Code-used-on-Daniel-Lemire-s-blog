/* Force-included in every translation unit so that both compilers see the same
 * pseudo-random inputs: FTLC's rand() is not glibc's. */
#ifndef SAMERAND_H
#define SAMERAND_H
#include <stdlib.h>
#include <stdint.h>
#ifdef __cplusplus
#include <cstdlib>
#include <random>
#include <algorithm>
#endif
static uint64_t samerand_state = 0x9E3779B97F4A7C15ULL;
static inline int samerand(void) {
  samerand_state ^= samerand_state << 13; samerand_state ^= samerand_state >> 7; samerand_state ^= samerand_state << 17;
  return (int)((samerand_state >> 20) & 0x7fffffff);
}
static inline void samesrand(unsigned s) { samerand_state = 0x9E3779B97F4A7C15ULL ^ ((uint64_t)s * 0x100000001b3ULL); }
#define rand samerand
#define srand samesrand
#endif
