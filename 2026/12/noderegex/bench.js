// Time /^(a+)+$/.test("a".repeat(k) + "b")
// Apple M4 Max, Node.js 25.9.0 (V8 14.1).
// One warmup per length, then a median. The long cases get fewer runs.

const { performance } = require("perf_hooks");

function median(xs) {
  const s = [...xs].sort((a, b) => a - b);
  const m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

function timeOnce(re, s) {
  const t0 = performance.now();
  const ok = re.test(s);
  const t1 = performance.now();
  return { ok, ms: t1 - t0 };
}

function runsFor(k) {
  if (k <= 24) return 7;
  if (k <= 27) return 5;
  return 3;
}

const nested = /^(a+)+$/;
const flat = /^a+$/;

console.log(`# node ${process.version}  v8 ${process.versions.v8}`);
console.log("# k  n  median_ms  min_ms  max_ms  ok");

for (let k = 16; k <= 30; k++) {
  const s = "a".repeat(k) + "b";
  const n = runsFor(k);
  timeOnce(nested, s);
  const samples = [];
  for (let i = 0; i < n; i++) samples.push(timeOnce(nested, s));
  const ms = samples.map((x) => x.ms);
  const med = median(ms);
  console.log(
    [
      String(k).padStart(2),
      String(n).padStart(2),
      med.toFixed(3).padStart(10),
      Math.min(...ms).toFixed(3).padStart(8),
      Math.max(...ms).toFixed(3).padStart(8),
      String(samples[0].ok).padStart(6),
    ].join(" ")
  );
}

function report(label, re, s) {
  timeOnce(re, s);
  const samples = [];
  for (let i = 0; i < 7; i++) samples.push(timeOnce(re, s));
  const ms = samples.map((x) => x.ms);
  console.log(
    `# ${label}  len ${s.length}  ok ${samples[0].ok}  median_ms ${median(ms).toFixed(4)}`
  );
}

report("nested success", nested, "a".repeat(100000));
report("flat reject", flat, "a".repeat(100000) + "b");
