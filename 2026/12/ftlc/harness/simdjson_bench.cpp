// simdjson: DOM parsing, On Demand extraction, minify, UTF-8 validation. GB/s.
#include "simdjson.h"
#include "timing.h"
#include <cstdlib>
#include <string>
#include <string_view>
using namespace simdjson;
static uint64_t sink;
static double sum_all(ondemand::value v) {
  double s = 0;
  switch (v.type().value_unsafe()) {
  case ondemand::json_type::array: for (auto c : v.get_array()) { s += sum_all(c.value_unsafe()); } break;
  case ondemand::json_type::object: for (auto f : v.get_object()) { s += sum_all(f.value().value_unsafe()); } break;
  case ondemand::json_type::number: s += v.get_double().value_unsafe(); break;
  default: break;
  }
  return s;
}
static void row(const char *file, const char *what, size_t bytes, double ns) { printf("%s/%s %.3f GB/s\n", file, what, bytes / ns); }
int main(int argc, char **argv) {
  for (int i = 1; i < argc; i++) {
    padded_string json;
    if (padded_string::load(argv[i]).get(json)) { printf("cannot load %s\n", argv[i]); return 1; }
    std::string path(argv[i]); std::string name = path.substr(path.rfind('/') + 1); name = name.substr(0, name.find('.'));
    dom::parser dp; ondemand::parser op;
    if (dp.parse(json).error()) { printf("parse error\n"); return 1; }
    row(name.c_str(), "dom_parse", json.size(), best_ns([&] { dom::element e; sink += dp.parse(json).get(e); }));
    row(name.c_str(), "ondemand_sum", json.size(), best_ns([&] { ondemand::document d; ondemand::value v; sink += op.iterate(json).get(d); sink += d.get_value().get(v); sink += (uint64_t)sum_all(v); }));
    if (name == "twitter") {
      uint64_t tot = 0;
      row("twitter", "partial_tweets", json.size(), best_ns([&] {
        ondemand::document d; sink += op.iterate(json).get(d); tot = 0;
        for (auto t : d["statuses"]) {
          uint64_t id = 0, rt = 0; std::string_view txt, sn;
          sink += t["created_at"].get(txt); sink += t["id"].get(id); sink += t["text"].get(txt); 
          sink += t["user"]["screen_name"].get(sn); sink += t["retweet_count"].get(rt);
          tot += id + rt + txt.size() + sn.size();
        }
      }));
      printf("# twitter checksum %llu\n", (unsigned long long)tot);
    }
    std::string out(json.size() + 64, ' '); size_t ol = 0;
    row(name.c_str(), "minify", json.size(), best_ns([&] { sink += simdjson::minify(json.data(), json.size(), &out[0], ol); }));
    printf("# %s minified %zu\n", name.c_str(), ol);
  }
  printf("# implementation %s\n", std::string(get_active_implementation()->name()).c_str());
  return sink == 42;
}
