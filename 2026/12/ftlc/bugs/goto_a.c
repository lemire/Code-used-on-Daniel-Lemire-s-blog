#include "goto.h"
#include <stdio.h>
extern inline size_t nx(const uint64_t*,size_t,size_t*,size_t);
size_t q(const uint64_t*,size_t*);
int main(){uint64_t a[2]={3,4};size_t b[9];printf("%zu\n",nx(a,2,b,2)+q(a,b));}
