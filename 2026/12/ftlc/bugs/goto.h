#include <stdint.h>
#include <stddef.h>
inline size_t nx(const uint64_t*a,size_t n,size_t*b,size_t cap){size_t h=0,x=0;uint64_t w=a[0];
 while(h<cap){while(w!=0){uint64_t t=w&(~w+1);b[h++]=__builtin_ctzll(w);if(h==cap)goto end;w^=t;} x++;if(x==n)break;w=a[x];}
end:
 if(h>0)b[0]+=0;
 return h;}
