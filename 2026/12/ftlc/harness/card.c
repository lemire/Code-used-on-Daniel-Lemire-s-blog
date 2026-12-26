#include "roaring/roaring.h"
#include <stdio.h>
#include <time.h>
int main(void){ roaring_bitmap_t*a=roaring_bitmap_create(),*b=roaring_bitmap_create();
 for(uint32_t i=0;i<3000;i++){roaring_bitmap_add(a,i*20+1);roaring_bitmap_add(b,i*21+1);}
 struct timespec s,e; uint64_t t=0; double best=1e9;
 for(int r=0;r<200;r++){clock_gettime(CLOCK_MONOTONIC,&s); for(int k=0;k<100;k++)t+=roaring_bitmap_and_cardinality(a,b); clock_gettime(CLOCK_MONOTONIC,&e); double d=((e.tv_sec-s.tv_sec)*1e9+e.tv_nsec-s.tv_nsec)/100; if(d<best)best=d;}
 printf("%.0f ns per call, %llu\n",best,(unsigned long long)t);}
