#include <linux/perf_event.h>
int main(void) { struct perf_event_attr a; return sizeof(a) == 0; }
