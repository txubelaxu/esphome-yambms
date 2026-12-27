#!/usr/bin/env python3
"""Host tests of bms_virtual_capacity.yaml: compiles its real C++ text."""
import pathlib, re, subprocess, sys, tempfile, textwrap

src = (pathlib.Path(__file__).resolve().parents[2] / "packages/bms/bms_virtual_capacity.yaml").read_text()


def part(mark):
    text = src[src.index(f"      // {mark}\n"):]
    end = re.search(r"\n(?!      )\S|\n  (?=\S)|\n\n", text)
    text = text[: end.start()] if end else text
    text = text.replace("${bms_id}", "1")
    return re.sub(r"id\(bms1_(\w+)\)", r"Y::\1", text)


code = r'''
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <algorithm>
#define ESP_LOGW(...)
struct S { float state = NAN; void publish_state(float v) { state = v; } };
namespace Y {
S capacity_jk, capacity_remaining_jk, state_of_charge_jk, cycle_capacity_jk, virtual_capacity, battery_capacity, charging_cycles_raw;
double cycle_ah, cycle_count, cycle_ref;
}
uint32_t now_ms; uint32_t millis() { return now_ms; }
float f_capacity() { /*CAPACITY*/ }
float f_remaining() { /*REMAINING*/ }
float f_soc() { /*SOC*/ }
template<int N> float f_cycles() { /*CYCLES*/ }
using namespace Y;
int bad = 0;
void check(const char *n, bool ok) { printf("%s  %s\n", ok ? "PASS" : "FAIL", n); bad += !ok; }
bool near(double a, double b, double e = 0.1) { return std::abs(a - b) < e; }
template<int N> float run(float raw, int s = 3) { float r = 0; for (int i = 0; i < s; i += 3) { now_ms += 3000; cycle_capacity_jk.state = raw; battery_capacity.state = f_capacity(); r = f_cycles<N>(); } return r; }
int main() {
  capacity_jk.state = 283; capacity_remaining_jk.state = 133.7; state_of_charge_jk.state = 47; virtual_capacity.state = 0;
  check("0: everything is the one of the BMS", f_capacity() == 283 && f_soc() == 47 && near(f_remaining(), 133.7));
  virtual_capacity.state = 283;
  check("same capacity: SoC and Ah of the BMS", f_capacity() == 283 && f_soc() == 47 && near(f_remaining(), 133.7));
  virtual_capacity.state = 304;
  check("304 Ah: the same Ah taken out", near(f_remaining(), 154.7) && f_soc() == 51);
  virtual_capacity.state = 150;
  check("150 Ah: 0.7 Ah left, 0%", near(f_remaining(), 0.7) && f_soc() == 0);
  virtual_capacity.state = 100;
  check("never below 0", f_remaining() == 0 && f_soc() == 0);
  virtual_capacity.state = 304; capacity_remaining_jk.state = 282.5; state_of_charge_jk.state = 99;
  check("the BMS is not full: 99% at most", f_soc() == 99);
  state_of_charge_jk.state = 100; capacity_remaining_jk.state = 283;
  check("full: 100% and the whole capacity", f_soc() == 100 && f_remaining() == 304);
  capacity_jk.state = NAN;
  check("no settings of the BMS: no data", std::isnan(f_capacity()) && std::isnan(f_soc()) && std::isnan(f_remaining()));
  capacity_jk.state = 283; capacity_remaining_jk.state = NAN;
  check("no reading: no data", std::isnan(f_soc()) && std::isnan(f_remaining()));
  // Cycles
  virtual_capacity.state = 283; cycle_ah = 68769.5; cycle_count = 226.2; cycle_ref = 0;
  check("the lost cycles are back", near(run<1>(4622.4), 73391.9) && charging_cycles_raw.state == 242);
  check("they go on", near(run<1>(4650), 73419.5) && near(cycle_count, 226.2 + 4650 / 283., 0.01));
  check("no reading: no data", std::isnan(run<1>(NAN)) && std::isnan(charging_cycles_raw.state));
  check("zero for 10 minutes: ignored", near(run<1>(0, 600), 73419.5) && near(run<1>(4650.5), 73420));
  check("low for 1 minute: ignored", near(run<1>(3, 60), 73420) && near(run<1>(4651), 73420.5));
  check("the counter starts again: the total does not go down", near(run<1>(0.2, 299), 73420.5) && near(run<1>(0.4, 30), 73420.9) && near(run<1>(12, 3), 73432.5));
  const double before = cycle_count; virtual_capacity.state = 100; run<1>(12.1);
  check("another capacity: the past cycles stay", near(cycle_count, before, 0.05));
  const double n = cycle_count; run<1>(112.1);
  check("and the new ones use the new capacity", near(cycle_count - n, 1, 0.01));
  run<1>(115); const float last = run<1>(116);  // 3.9 Ah not saved
  check("a restart loses nothing", near(run<2>(116), last, 0.01) && near(run<2>(118), last + 2, 0.01));
  double w = cycle_ref; int saves = 0; for (int i = 0; i < 1000; i++) { run<2>(118 + i * 0.1); if (cycle_ref != w) { saves++; w = cycle_ref; } }
  check("100 Ah: 20 writes at most", saves <= 20 && saves >= 18);
  return bad ? 1 : 0;
}
'''
for mark in ("CAPACITY", "REMAINING", "SOC", "CYCLES"):
    code = code.replace(f"/*{mark}*/", part(mark))
with tempfile.TemporaryDirectory() as tmp:
    out = pathlib.Path(tmp)
    (out / "t.cpp").write_text(code)
    subprocess.run(["g++", "-std=gnu++20", "-O1", "-w", "-fsanitize=address,undefined", str(out / "t.cpp"), "-o", str(out / "t")], check=True)
    sys.exit(subprocess.run([str(out / "t")]).returncode)
