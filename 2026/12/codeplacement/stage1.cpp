// usage: s1 file iterations  -> runs stage 1 only, prints ns/byte and GB/s (best of 10 chunks)
#include "simdjson.h"
#include <chrono>
#include <cstdio>
#include <cstdlib>
using namespace simdjson;
int main(int argc, char **argv) {
  padded_string json;
  if (padded_string::load(argv[1]).get(json)) { return 1; }
  long n = atol(argv[2]);
  dom::parser parser;
  if (parser.allocate(json.size())) { return 1; }
  double best = 0;
  for (int chunk = 0; chunk < 10; chunk++) {
    auto t0 = std::chrono::steady_clock::now();
    for (long i = 0; i < n / 10; i++) {
      if (parser.implementation->stage1((const uint8_t *)json.data(), json.size(), stage1_mode::regular)) { return 2; }
    }
    auto t1 = std::chrono::steady_clock::now();
    double gbs = double(json.size()) * (n / 10) / std::chrono::duration<double, std::nano>(t1 - t0).count();
    if (gbs > best) { best = gbs; }
  }
  printf("%.3f\n", best);
  return 0;
}
