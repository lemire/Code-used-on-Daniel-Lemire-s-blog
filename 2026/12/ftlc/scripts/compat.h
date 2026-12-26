#include <unistd.h>
#include <sys/syscall.h>
#define personality(x) ((int)syscall(135, (unsigned long)(x)))
#ifndef ADDR_NO_RANDOMIZE
#define ADDR_NO_RANDOMIZE 0x0040000
#endif
