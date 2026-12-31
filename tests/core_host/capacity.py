#!/usr/bin/env python3
"""Host tests of bms_virtual_capacity.yaml: compiles its real C++ text."""
import pathlib, re, subprocess, sys, tempfile, textwrap

bms = pathlib.Path(__file__).resolve().parents[2] / "packages/bms"
src = (bms / "bms_connection_check_JK_RS485.yaml").read_text() + "\n" + (bms / "bms_virtual_capacity.yaml").read_text() + "\n" + (bms / "bms_base_battery_soc.yaml").read_text() + "\n"


def part(mark):
    text = src[src.index(f"      // {mark}\n"):]
    end = re.search(r"\n {0,5}(?=\S)", text)
    text = text[: end.start()] if end else text
    text = re.sub(r"\$\{\w+ \| default\('([\d.]+)'\)\}", r"\1", text.replace("${bms_id}", "1"))
    text = text.replace("sensor::Sensor", "S")
    text = text.replace("id(yambms${yambms_id}_var_cell_empty_v)", "Y::cell_empty_v")
    return re.sub(r"id\(bms1_(\w+)\)", r"Y::\1", text)


def between(path, start, end):
    """Real lines of a package, from the one with `start` to the one before `end`"""
    text = (bms.parent / path).read_text()
    text = text[text.index(start):]
    return re.sub(r"id\((?:yambms|bms)\$\{\w+\}_(\w+)\)", r"C::\1", text[: text.index(end)])


code = r'''
#include <array>
#include <initializer_list>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <algorithm>
#include <map>
#include <optional>
#include <string>
#define ESP_LOGW(...)
struct S { float state = NAN; void publish_state(float v) { state = v; } S &make_call() { return *this; } S &set_value(float v) { state = v; return *this; } void perform() {} };
struct T { std::string state; void publish_state(const char *v) { state = v; } };
struct B { bool state = true; };
namespace Y {
S capacity_jk, capacity_remaining_jk, state_of_charge_jk, cycle_capacity_jk, virtual_capacity, battery_capacity, charging_cycles_raw;
double cycle_ah, cycle_count, cycle_ref;
std::map<int, float> cell_empty_v; bool var_has_empty_v = false; S cell_soc0; S cell_uvp, state_of_charge, capacity_remaining_ah; S current, min_cell_voltage, max_cell_voltage, min_temperature, capacity_measured, discharged_bms, discharged_yambms, discharged_gross; T capacity_status; B capacity_learning;
float capacity_offset = 0, capacity_result = 0, hours_since_full = -1, since_full_out = -1, since_full_net = 0, since_full_gross = 0; bool at_empty = false;
S x01; S *cell_extra_01 = &x01; S x02; S *cell_extra_02 = &x02; S x03; S *cell_extra_03 = &x03; S x04; S *cell_extra_04 = &x04; S x05; S *cell_extra_05 = &x05; S x06; S *cell_extra_06 = &x06; S x07; S *cell_extra_07 = &x07; S x08; S *cell_extra_08 = &x08; S x09; S *cell_extra_09 = &x09; S x10; S *cell_extra_10 = &x10; S x11; S *cell_extra_11 = &x11; S x12; S *cell_extra_12 = &x12; S x13; S *cell_extra_13 = &x13; S x14; S *cell_extra_14 = &x14; S x15; S *cell_extra_15 = &x15; S x16; S *cell_extra_16 = &x16; T cell_connections;
}
uint32_t now_ms; uint32_t millis() { return now_ms; }
float f_capacity() { /*CAPACITY*/ }
float f_remaining() { /*REMAINING*/ }
float f_soc() { /*SOC*/ }
float f_shown_soc() { /*SHOWN SOC*/ }
float f_shown_ah() { /*SHOWN AH*/ }
template<int N> std::optional<float> f_learn() { /*LEARN*/ }
template<int N> float f_cycles() { /*CYCLES*/ }
float f_age() { /*AGE*/ }
float f_uncertainty() { /*UNCERTAINTY*/ }
std::optional<std::string> f_connections() { /*CONNECTIONS*/ }
namespace C { S battery_soc; bool var_bms_empty, var_shunt_use, var_eoc; float var_total_battery_capacity, var_total_battery_capacity_remaining, var_shunt_total_soc, var_to_combine_shunt_counter = 1; }
float f_combined(float soc1, float ah1, float soc2, float ah2) {
  C::var_bms_empty = false; C::var_total_battery_capacity = 560; C::var_total_battery_capacity_remaining = ah1 + ah2; float soc = NAN;
  for (float s : {soc1, soc2}) { C::battery_soc.state = s; /*COMBINE*/ }
  /*COMBINED*/ return soc;
}
namespace C { S balance_trigger_voltage, max_cell_voltage, min_cell_voltage, equalizing; float var_tb_round_unbalance; }
float f_unbalance(std::initializer_list<std::array<float, 4>> all) {  // {max cell, min cell, trigger, balancing}
  C::var_tb_round_unbalance = -1;
  for (auto &b : all) { C::max_cell_voltage.state = b[0]; C::min_cell_voltage.state = b[1]; C::balance_trigger_voltage.state = b[2]; C::equalizing.state = b[3]; /*UNBALANCE*/ }
  return C::var_tb_round_unbalance;
}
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
  check("150 Ah: 0.7 Ah left, 1% as no cell is empty", near(f_remaining(), 0.7) && f_soc() == 1);
  virtual_capacity.state = 100;
  check("never below 0", f_remaining() == 0 && f_soc() == 1);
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
  check("the lost cycles are back", near(run<1>(4622.4, 9), 73391.9) && charging_cycles_raw.state == 242);
  check("they go on", near(run<1>(4650, 9), 73419.5) && near(cycle_count, 226.2 + 4650 / 283., 0.01));
  check("no reading: no data", std::isnan(run<1>(NAN)) && std::isnan(charging_cycles_raw.state));
  check("zero for 10 minutes: ignored", near(run<1>(0, 600), 73419.5) && near(run<1>(4650.5), 73420));
  check("low for 1 minute: ignored", near(run<1>(3, 60), 73420) && near(run<1>(4651), 73420.5));
  check("the counter starts again: the total does not go down", near(run<1>(0.2, 299), 73420.5) && near(run<1>(0.4, 30), 73420.9) && near(run<1>(12, 9), 73432.5));
  const double before = cycle_count; virtual_capacity.state = 100; run<1>(12.1);
  check("another capacity: the past cycles stay", near(cycle_count, before, 0.05));
  const double n = cycle_count; run<1>(112.1, 9);
  check("and the new ones use the new capacity", near(cycle_count - n, 1, 0.01));
  run<1>(115); const float last = run<1>(116);  // 3.9 Ah not saved
  check("a restart loses nothing", near(run<2>(116), last, 0.01) && near(run<2>(118), last + 2, 0.01));
  double w = cycle_ref; int saves = 0; for (int i = 0; i < 1000; i++) { run<2>(118 + i * 0.1); if (cycle_ref != w) { saves++; w = cycle_ref; } }
  check("100 Ah: 20 writes at most", saves <= 20 && saves >= 18);
  // What YamBMS shows and sends (the usual rule is 0% at UVP + 0.2 V)
  cell_uvp.state = 2.6f; min_cell_voltage.state = 2.79f; state_of_charge.state = 7; capacity_remaining_ah.state = 19;
  check("a BMS without the voltage of an empty cell: 0% at UVP + 0.2 V", f_shown_soc() == 0 && f_shown_ah() == 0);
  var_has_empty_v = true;
  check("JK: at 2.79 V and at 2.65 V its SoC, no jump to 0%", f_shown_soc() == 7 && f_shown_ah() == 19 && (min_cell_voltage.state = 2.65f, f_shown_soc() == 7));
  // Real capacity. A bank of `real` Ah, a BMS set to 304 Ah
  capacity_jk.state = 304; virtual_capacity.state = 283; min_temperature.state = 20;
  cell_soc0.state = 2.64f;
  float real = 265, left = 265, error = 0;
  auto go = [&](auto learn, float amps, float hours) {
    for (int i = 0; i < hours * 3600; i++) {
      now_ms += 1000; current.state = amps; left = std::min(left + amps / 3600, real);
      capacity_remaining_jk.state = std::min(std::max(capacity_remaining_jk.state + amps * (1 + error) / 3600, 0.f), 304.f);
      const float p = left / real;
      min_cell_voltage.state = p > 0.1f ? 3.25f : 2.60f + p * 6; max_cell_voltage.state = min_cell_voltage.state + 0.01f;
      state_of_charge_jk.state = floorf(capacity_remaining_jk.state / 3.04f);
      learn();
    } };
  auto fill = [&](auto learn) { left = real; for (int i = 0; i < 90; i++) { now_ms += 1000; capacity_remaining_jk.state = 304; state_of_charge_jk.state = 100; current.state = 0; min_cell_voltage.state = 3.45f; max_cell_voltage.state = 3.46f; learn(); } };
  auto L = [] { f_learn<1>(); };
  capacity_remaining_jk.state = 200; left = 100; go(L, -30, 1);
  check("before a full charge: nothing is measured", capacity_status.state == "Waiting: full charge" && std::isnan(discharged_bms.state) && std::isnan(capacity_measured.state));
  go(L, -30, 2.4);
  check("empty without a full charge before: SoC 0%, the capacity is not changed", at_empty && f_soc() == 0 && near(f_remaining(), 0, 1) && virtual_capacity.state == 283);
  go(L, 30, 2);
  check("and it goes up from there", near(f_remaining(), 60, 2.5) && f_soc() == roundf(f_remaining() / 283 * 100));
  fill(L);
  check("full: 100%, the correction is over and the measurement starts", f_soc() == 100 && capacity_offset == 0 && capacity_status.state == "Measuring");
  for (int i = 0; i < 80; i++) { now_ms += 1000; capacity_remaining_jk.state -= 0.01f; current.state = -36; L(); }
  check("still 100% while the first 0.8 Ah go out: the gross count has them too", near(discharged_gross.state, discharged_bms.state, 0.1) && discharged_gross.state >= 0.5f); fill(L);
  go(L, -40, 3); go(L, 25, 1); check("Ah taken out since full, by both counts: 120 out, 25 in", near(discharged_gross.state, 120, 0.6) && near(discharged_bms.state, 95, 0.6) && near(discharged_yambms.state, 95, 0.6)); check("a partial charge in between does not matter", capacity_status.state == "Measuring");
  go(L, -40, 4.0);
  check("283 Ah was wrong, the bank gives 262: at the end the SoC is 1% or more until a cell is empty", f_soc() >= 1);
  go(L, -40, 0.0); for (int i = 0; i < 3600 && !at_empty; i++) go(L, -40, 1.1f / 3600);
  check("empty: capacity measured and adapted, SoC 0%", near(virtual_capacity.state, 262, 2) && capacity_measured.state == virtual_capacity.state && capacity_result == virtual_capacity.state && f_soc() == 0 && near(f_remaining(), 0, 0.6) && capacity_status.state == "Done: capacity adapted");
  fill(L); go(L, -131, 1);
  check("the next time the SoC is the real one", near(f_soc(), 50, 1));
  capacity_learning.state = false; real = 240; fill(L); go(L, -40, 5.99);
  check("learning off: measured, not changed", near(capacity_measured.state, 238, 2) && near(virtual_capacity.state, 262, 2) && f_soc() == 0);
  capacity_learning.state = true; error = 0.1f; const float v = virtual_capacity.state; fill(L); go(L, -40, 5.99);
  check("the BMS counts 10% more than YamBMS: discarded, but 0%, both counts shown", virtual_capacity.state == v && discharged_bms.state > discharged_yambms.state * 1.08f && capacity_status.state.find("do not count the same") != std::string::npos && f_soc() == 0);
  error = 0; min_temperature.state = 5; fill(L); go(L, -40, 5.99);
  check("at 5 C: discarded", virtual_capacity.state == v && capacity_status.state == "Discarded: too cold");
  min_temperature.state = 20; fill(L); go(L, -40, 1); now_ms += 120000; go(L, -40, 0.01);
  check("2 minutes without data: discarded", capacity_status.state == "Discarded: no data for a minute");
  fill(L); go(L, -1, 24 * 5.1f);
  check("5 days since the full charge: discarded", capacity_status.state.find("too old") != std::string::npos);
  fill(L); go(L, -40, 1); min_cell_voltage.state = 2.62f; current.state = -120; for (int i = 0; i < 90; i++) { now_ms += 1000; f_learn<1>(); }
  const bool sag = at_empty; current.state = -30; for (int i = 0; i < 8; i++) { now_ms += 1000; f_learn<1>(); }
  check("a cell pulled down by a big load, or for 8 s: not empty", !sag && !at_empty);
  real = 265; fill(L); go(L, -40, 6.4); capacity_remaining_jk.state = 0; state_of_charge_jk.state = 0; min_cell_voltage.state = 2.64f;
  for (int i = 0; i < 15; i++) { now_ms += 1000; f_learn<1>(); }
  check("the BMS goes to 0% by itself: measured with the Ah before that", near(virtual_capacity.state, 256, 1.1) && f_soc() == 0 && near(f_remaining(), 0) && cell_empty_v[1] == 2.64f);
  var_has_empty_v = false; cell_empty_v.clear(); now_ms += 1000; f_learn<1>();
  check("the voltage of an empty cell reaches the BMS and YamBMS", var_has_empty_v && cell_empty_v[1] == 2.64f);
  virtual_capacity.state = v;
  auto L2 = [] { f_learn<2>(); }; real = 265; fill(L); go(L, -40, 3); go(L2, -40, 3.6);
  check("a restart in the middle: measured all the same, and 0% at the end", near(capacity_measured.state, 262, 1.1) && f_soc() == 0);
  // A restart does not lose the count since the last full charge
  error = 0; min_temperature.state = 20; real = 265; capacity_jk.state = 304; hours_since_full = 0;
  auto L3 = [] { f_learn<3>(); }; auto L4 = [] { f_learn<4>(); }; auto L5 = [] { f_learn<5>(); }; auto L6 = [] { f_learn<6>(); };
  auto blank = [] { discharged_bms.state = discharged_yambms.state = discharged_gross.state = NAN; };
  fill(L3); go(L3, -40, 2); go(L3, 20, 0.5); go(L3, -40, 0.03);
  blank(); now_ms = 5000; go(L4, -40, 0.001);
  check("restart: the counts go on where they were", capacity_status.state == "Measuring" && near(discharged_gross.state, 81.2, 1.1) && near(discharged_yambms.state, 71.2, 0.6) && near(discharged_bms.state, 71.2, 0.6));
  capacity_remaining_jk.state -= 5; left -= 5; blank(); go(L5, -40, 0.001);
  check("5 Ah out while it was off: counted", near(discharged_yambms.state, 76.3, 0.8) && near(discharged_gross.state, 86.3, 1.3));
  for (int i = 0; i < 6 * 3600 && !at_empty; i++) go(L5, -40, 1 / 3600.0f);
  check("and the capacity is measured with two restarts in between", near(capacity_measured.state, 262, 1.1) && capacity_status.state == "Done: capacity adapted"); go(L5, 0, 0.001);
  check("once measured, a restart does not measure it again", since_full_out == -1);
  fill(L5); go(L5, -40, 1); capacity_remaining_jk.state -= 30; blank(); go(L6, -40, 0.01);
  check("30 Ah without data: not measured, it waits for a full charge", capacity_status.state == "Waiting: full charge" && std::isnan(discharged_gross.state) && since_full_out == -1);
  fill(L6); int writes = 0; float seen = since_full_gross;
  for (int i = 0; i < 3600; i++) { go(L6, -40, 1 / 3600.0f); if (since_full_gross != seen) { writes++; seen = since_full_gross; } }
  check("40 Ah: 20 writes at most", writes >= 18 && writes <= 21);
  // SoC of the whole battery
  check("combined: 2 Ah left in 560, no BMS empty: 1%, not 0%", f_combined(1, 1, 1, 1) == 1 && f_combined(1, 0, 1, 0) == 1);
  check("combined: 0% when a BMS is empty", f_combined(1, 2, 0, 0) == 0);
  check("combined: the rest does not change", f_combined(50, 140, 50, 140) == 50 && f_combined(2, 5.6f, 2, 5.6f) == 2 && f_combined(0, 0, 10, 28) == 5);
  C::var_eoc = false; const float almost = f_combined(100, 280, 100, 280); C::var_eoc = true;
  check("combined: 98% until the end of charge, then 100%", almost == 98 && f_combined(100, 280, 100, 280) == 100);
  C::var_shunt_use = true; C::var_shunt_total_soc = 0; check("combined: with a shunt, its own SoC", f_combined(1, 1, 1, 1) == 0); C::var_shunt_use = false;
  // Cell spread and balancer trigger of each BMS
  check("unbalance: 9 mV in both banks, with triggers of 4 and 5 mV", f_unbalance({{3.509f, 3.500f, .004f, 1}, {3.509f, 3.500f, .005f, 1}}) < 0);
  check("unbalance: 11 mV in one of them is too much", f_unbalance({{3.511f, 3.500f, .004f, 0}, {3.501f, 3.500f, .005f, 0}}) > 0 && f_unbalance({{3.501f, 3.500f, .004f, 0}, {3.511f, 3.500f, .005f, 0}}) > 0);
  check("unbalance: banks at different voltages do not matter", f_unbalance({{3.480f, 3.478f, .005f, 0}, {3.502f, 3.500f, .005f, 0}}) < 0);
  check("unbalance: a balancer that starts at 30 mV can not get closer", f_unbalance({{3.525f, 3.50f, .030f, 0}}) < 0 && f_unbalance({{3.535f, 3.50f, .030f, 0}}) > 0);
  check("unbalance: a BMS without that setting", f_unbalance({{3.505f, 3.50f, NAN, 1}}) < 0 && f_unbalance({{3.52f, 3.50f, 0, 0}}) > 0);
  // How old the SoC is
  auto wait = [&](float hours) { for (int i = 0; i < hours * 60; i++) { now_ms += 60000; f_age(); } };
  hours_since_full = -1; wait(5);
  check("no full charge seen: age and uncertainty unknown", std::isnan(f_age()) && std::isnan(f_uncertainty()));
  fill(L); f_age();
  check("just full: 0 days, 1%", f_age() == 0 && f_uncertainty() == 1);
  wait(72); check("3 days later: 4%", near(f_age(), 3, 0.05) && near(f_uncertainty(), 4, 0.05));
  wait(24 * 80); check("50% at most", f_uncertainty() == 50);
  fill(L); f_age(); wait(0.9f); check("another full charge: from zero", f_age() == 0);
  // Connections
  S *x[] = {cell_extra_01, cell_extra_02, cell_extra_03, cell_extra_04, cell_extra_05, cell_extra_06, cell_extra_07, cell_extra_08, cell_extra_09, cell_extra_10, cell_extra_11, cell_extra_12, cell_extra_13, cell_extra_14, cell_extra_15, cell_extra_16};
  auto conn = [&] { if (auto t = f_connections()) cell_connections.state = *t; return cell_connections.state; };
  check("connections: no data yet", conn() == "Measuring");
  for (auto *s : x) s->state = 0.02f;
  check("connections: all alike", conn() == "OK" && !f_connections());
  x[11]->state = 0.27f; x[14]->state = 0.21f; check("connections: two cells", conn() == "Check cell 12, 15");
  x[14]->state = 0.17f; check("connections: a bit less, it stays", conn() == "Check cell 12, 15");
  x[11]->state = x[14]->state = 0.05f; check("connections: repaired", conn() == "OK");
  for (auto *s : x) s->state = NAN; check("connections: BMS offline", conn() == "Measuring");
  // Review of 31 December 2026
  // Cycles: one wrong reading, and a counter that is a little lower afterwards
  virtual_capacity.state = 283; cycle_ah = 1000; cycle_count = 3; cycle_ref = 0;
  check("cycles: start", near(run<3>(100, 9), 1100));
  check("cycles: one wrong reading of 700 Ah is not counted", near(run<3>(700), 1100) && near(run<3>(100.3), 1100.3) && near(run<3>(900), 1100.3) && near(run<3>(100.4), 1100.4));
  check("cycles: 30 Ah counted while the ESP32 was off, after three readings", near(run<3>(130.4), 1100.4) && near(run<3>(130.4, 6), 1130.4));
  check("cycles: a little lower for 5 minutes: taken back, not added again", near(run<3>(100.6, 330), 1100.6) && near(run<3>(101.6), 1101.6) && near(cycle_count, 3 + 101.6 / 283, 0.01));
  // The voltage of an empty cell
  auto L7 = [] { f_learn<7>(); }; cell_soc0.state = 2.64f; cell_empty_v.clear(); min_temperature.state = 20; capacity_jk.state = 304; real = 265; error = 0; virtual_capacity.state = 283;
  fill(L7);
  check("empty cell voltage: taken at once the first time", cell_empty_v[1] == 2.64f);
  cell_soc0.state = 2.20f; now_ms += 1000; L7(); cell_soc0.state = 2.64f; now_ms += 1000; L7();
  cell_soc0.state = 3.30f; for (int i = 0; i < 120; i++) { now_ms += 1000; L7(); }
  check("empty cell voltage: one wrong reading, or 3.3 V, change nothing", cell_empty_v[1] == 2.64f);
  cell_soc0.state = 2.70f; for (int i = 0; i < 50; i++) { now_ms += 1000; L7(); } const bool soon = cell_empty_v[1] == 2.64f;
  for (int i = 0; i < 15; i++) { now_ms += 1000; L7(); }
  check("empty cell voltage: a new setting after a minute", soon && cell_empty_v[1] == 2.70f); cell_soc0.state = 2.64f; for (int i = 0; i < 65; i++) { now_ms += 1000; L7(); }
  // The BMS goes to 0% and the cell is higher again when it is seen
  at_empty = false; capacity_measured.state = NAN; fill(L7); go(L7, -40, 6.4); capacity_remaining_jk.state = 0; state_of_charge_jk.state = 0; current.state = 0; min_cell_voltage.state = 2.90f; max_cell_voltage.state = 2.95f;
  for (int i = 0; i < 15; i++) { now_ms += 1000; L7(); }
  check("the BMS goes to 0% and the cell is back at 2.90 V: measured with the Ah before that", near(capacity_measured.state, 256, 1.1) && at_empty && capacity_status.state.find("Done") == 0);
  // A bank with more than the capacity set in the BMS: its counter gets to the end
  real = 320; at_empty = false; capacity_measured.state = NAN; fill(L7); go(L7, -40, 7.65); min_cell_voltage.state = 3.15f; for (int i = 0; i < 5; i++) { now_ms += 1000; L7(); }
  for (int i = 0; i < 3600 && !at_empty; i++) go(L7, -40, 1 / 3600.0f);
  check("a bank bigger than the setting of the BMS: not measured, and said so", at_empty && std::isnan(capacity_measured.state) && capacity_status.state == "Discarded: the BMS counter reached its end");
  // The correction of an empty battery ends when the BMS says 100%, also below the voltage of a full charge
  real = 265; capacity_offset = 20; capacity_remaining_jk.state = 304; state_of_charge_jk.state = 100; current.state = 0; min_cell_voltage.state = 3.38f; max_cell_voltage.state = 3.40f; now_ms += 1000; L7();
  check("100% in the BMS at 3.40 V: the correction is over, no measurement starts", capacity_offset == 0 && capacity_status.state != "Measuring");
  // Never the values of an old measurement
  fill(L7); go(L7, -40, 1); const bool shown = near(discharged_yambms.state, 40, 0.6); now_ms += 120000; go(L7, -40, 0.01);
  check("discarded: the Ah since full are unknown, not the old ones", shown && std::isnan(discharged_bms.state) && std::isnan(discharged_yambms.state) && std::isnan(discharged_gross.state));
  fill(L7); go(L7, -40, 1); current.state = NAN; now_ms += 3000; L7();
  check("no data of the BMS: unknown too", std::isnan(discharged_bms.state) && std::isnan(discharged_gross.state));
  // Temperature not known
  min_temperature.state = NAN; at_empty = false; fill(L7); go(L7, -40, 6.7);
  check("temperature not known: discarded as too cold", at_empty && capacity_status.state == "Discarded: too cold"); min_temperature.state = 20;
  // A restart with the data of the BMS coming 5 minutes later: nothing counted twice
  auto L8 = [] { f_learn<8>(); }; auto L9 = [] { f_learn<9>(); };
  at_empty = false; since_full_out = -1; fill(L8); go(L8, -40, 1);
  current.state = NAN; L9(); now_ms += 300000; go(L9, -40, 0.005f);
  check("restart and 5 minutes without data: the Ah are not counted twice", capacity_status.state == "Measuring" && near(discharged_yambms.state, discharged_bms.state, 0.6) && near(discharged_gross.state, discharged_bms.state, 0.6));
  return bad ? 1 : 0;
}
'''
for mark in ("AGE", "UNCERTAINTY", "CONNECTIONS", "SHOWN SOC", "SHOWN AH", "LEARN", "CAPACITY", "REMAINING", "SOC", "CYCLES"):
    code = code.replace(f"/*{mark}*/", part(mark))
code = code.replace("/*COMBINE*/", between("bms/bms_combine.yaml", "if (id(bms${bms_id}_battery_soc).state <= 0)", "// TOTAL SoC"))
limit = re.search(r"yambms_top_balance_spread_v: '([\d.]+)'", (bms.parent / "yambms/yambms_core.yaml").read_text())[1]
code = code.replace("/*UNBALANCE*/", between("bms/bms_combine.yaml", "// How far its cell spread", "if (id(bms${bms_id}_battery_soc).state >= 100)").replace("${yambms_top_balance_spread_v}", limit + "f"))
code = code.replace("/*COMBINED*/", between("yambms/yambms_core.yaml", "// MEAN Battery SOC (Shunt/BMS)", "// MEAN Battery SOH"))
with tempfile.TemporaryDirectory() as tmp:
    out = pathlib.Path(tmp)
    (out / "t.cpp").write_text(code)
    subprocess.run(["g++", "-std=gnu++20", "-O1", "-w", "-fsanitize=address,undefined", str(out / "t.cpp"), "-o", str(out / "t")], check=True)
    sys.exit(subprocess.run([str(out / "t")]).returncode)
