// ada: parse real URLs (one per line). ns per URL.
#include "ada.h"
#include "timing.h"
#include <fstream>
#include <string>
#include <vector>
int main(int argc, char **argv) {
  std::ifstream in(argv[1]); std::vector<std::string> u; std::string l;
  while (std::getline(in, l)) u.push_back(l);
  size_t ok = 0, href = 0;
  double n = double(u.size());
  printf("url_aggregator %.1f ns/url\n", best_ns([&] { ok = href = 0; for (auto &s : u) { auto r = ada::parse<ada::url_aggregator>(s); if (r) { ok++; href += r->get_href().size(); } } }, 1e9) / n);
  printf("# %zu urls %zu ok %zu href bytes\n", u.size(), ok, href);
  printf("url %.1f ns/url\n", best_ns([&] { ok = href = 0; for (auto &s : u) { auto r = ada::parse<ada::url>(s); if (r) { ok++; href += r->get_href().size(); } } }, 1e9) / n);
  printf("# %zu ok %zu href bytes\n", ok, href);
  printf("can_parse %.1f ns/url\n", best_ns([&] { ok = 0; for (auto &s : u) ok += ada::can_parse(s); }, 1e9) / n);
  printf("# %zu ok\n", ok);
}
