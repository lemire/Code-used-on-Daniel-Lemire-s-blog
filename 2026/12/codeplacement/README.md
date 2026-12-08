# Code placement and branch mispredictions

Code and data for the post on code placement (simdjson pull request 3158).

- `stage1.cpp`: runs only the first stage of the simdjson DOM parser on a file, in a loop, and prints the best speed in GB/s.
- `nopsweep.sh`: inserts 0 to 11 `nop` instructions in the icelake `prefix_xor`, rebuilds, and reports speed and branch mispredictions (Linux, `perf`, an AVX-512 Intel processor).
- `results_big4_gcc16.txt`: raw results, Xeon Gold 6548N, GCC 16.2.
- `page_loop.c`: three-instruction loop placed across a 16 KB page. `clang -O3` leaves it there; `-falign-loops=8` moves it to the next page. Apple M4.
- `plot.py`: writes `page.png`, `page.webp`, and the before/after page diagram `layout.png` / `layout.webp`.

```
./nopsweep.sh /path/to/simdjson /path/to/gsoc-2018.json 10
```
