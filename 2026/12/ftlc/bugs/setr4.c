#include <immintrin.h>
int main(void) { __m512i v = _mm512_setr4_epi32(1, 2, 3, 4); return _mm512_reduce_add_epi32(v) - 40; }
