#!/usr/bin/env python3
"""Host tests of yambms_bank_resistance_JK_RS485.yaml: compiles its real C++ text."""
import pathlib, re, subprocess, sys, tempfile

src = (pathlib.Path(__file__).resolve().parents[2] / "packages/yambms/yambms_bank_resistance_JK_RS485.yaml").read_text()
subst = dict(re.findall(r"^  (yambms_bank_resistance_\w+): '([\d.]+)'", src, re.M))
logic = src[src.index("      // BANK RESISTANCE LOGIC\n"):]
logic = logic[: re.search(r"\n {0,5}(?=\S)", logic).start()] if re.search(r"\n {0,5}(?=\S)", logic) else logic
for name, value in subst.items():
    logic = logic.replace("${" + name + "}", value)
logic = re.sub(r"id\(yambms\$\{yambms_id\}_(\w+)\)", r"Y::\1", logic)
assert "${" not in logic, logic

code = r'''
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <optional>
#include <string>
#define ESP_LOGI(...)
struct S { float state = NAN; bool set = false; bool has_state() { return set; } void publish_state(float v) { state = v; set = true; } };
struct T { std::string state; };
namespace Y { std::array<float, 16> var_bank_resistance_ref{}; S bank_resistance_change; T bank_resistances; }
int address[16], jumps[16], banks; float resistance[16];
std::optional<std::string> f() { /*LOGIC*/ }
std::string run(std::initializer_list<std::array<float, 3>> list) {   // {address, mOhm, jumps}
  banks = 0;
  for (auto &b : list) { address[banks] = (int) b[0]; resistance[banks] = b[1]; jumps[banks++] = (int) b[2]; }
  auto text = f(); if (text) Y::bank_resistances.state = *text;
  return Y::bank_resistances.state;
}
int fails = 0;
void check(const char *name, bool ok) { printf("%s  %s\n", ok ? "PASS" : "FAIL", name); fails += !ok; }
int main() {
  auto &change = Y::bank_resistance_change;
  check("no bank measured: one bank is not enough", run({}) == "Only one bank" && std::isnan(change.state));
  check("one bank only", run({{{1, 6.6f, 40}}}) == "Only one bank");
  check("a bank without value yet: measuring, and no number", run({{{1, 6.6f, 9}}, {{2, NAN, 3}}}) == "Measuring" && std::isnan(change.state) && change.set);
  check("values but not all the jumps: learning, no reference yet", run({{{1, 6.6f, 9}}, {{2, 10.0f, 11}}}) == "Learning" && Y::var_bank_resistance_ref[1] == 0 && std::isnan(change.state));
  check("all the jumps: the reference is taken, 0 %", run({{{1, 7.5f, 40}}, {{2, 10.0f, 40}}}) == "OK" && change.state == 0 && fabsf(Y::var_bank_resistance_ref[1] - 0.75f) < 1e-4f && fabsf(Y::var_bank_resistance_ref[2] - 1.3333f) < 1e-3f);
  check("both go up 30 % with the cold: nothing", run({{{1, 9.75f, 40}}, {{2, 13.0f, 40}}}) == "OK" && change.state == 0);
  check("one goes up 10 %: shown, not reported", run({{{1, 8.25f, 40}}, {{2, 10.0f, 40}}}) == "OK" && change.state == 10);
  check("one goes up 20 %: reported", run({{{1, 9.0f, 40}}, {{2, 10.0f, 40}}}) == "Check BMS 1: +20% against the other" && change.state == 20);
  check("back to 13 %: still reported, it has to go down by a quarter", run({{{1, 8.475f, 40}}, {{2, 10.0f, 40}}}).rfind("Check BMS 1: +13%", 0) == 0);
  check("back to 10 %: no longer", run({{{1, 8.25f, 40}}, {{2, 10.0f, 40}}}) == "OK");
  check("the other bank goes up 25 %: it is the one named", run({{{1, 7.5f, 40}}, {{2, 12.5f, 40}}}) == "Check BMS 2: +25% against the other" && change.state == 25);
  check("a bank is measured again: measuring, the warning is not kept", run({{{1, 7.5f, 40}}, {{2, NAN, 0}}}) == "Measuring" && std::isnan(change.state));
  check("and when it comes back as before: OK, with the same reference", run({{{1, 7.5f, 40}}, {{2, 10.0f, 5}}}) == "OK" && change.state == 0);
  // The button: what there is now is the new normal
  run({{{1, 7.5f, 40}}, {{2, 12.5f, 40}}}); Y::var_bank_resistance_ref.fill(0.0f);
  check("new reference asked: taken at once with all the jumps", run({{{1, 7.5f, 40}}, {{2, 12.5f, 40}}}) == "OK" && change.state == 0);
  Y::var_bank_resistance_ref.fill(0.0f);
  check("new reference asked without all the jumps: learning", run({{{1, 7.5f, 40}}, {{2, 12.5f, 12}}}) == "Learning" && std::isnan(change.state));
  // Three banks: the one that changes stands out, the others stay near 0
  Y::var_bank_resistance_ref.fill(0.0f);
  check("three banks: reference", run({{{1, 7.0f, 40}}, {{2, 9.0f, 40}}, {{3, 8.0f, 40}}}) == "OK");
  check("three banks: only the one that changed is named", run({{{1, 7.0f, 40}}, {{2, 9.0f, 40}}, {{3, 10.0f, 40}}}) == "Check BMS 3: +25% against the others" && change.state == 25);
  check("a bank more: learning again until it has its jumps", run({{{1, 7.0f, 40}}, {{2, 9.0f, 40}}, {{3, 8.0f, 40}}, {{4, 8.0f, 6}}}) == "Learning" && std::isnan(change.state));
  check("and then a new reference for all", run({{{1, 7.0f, 40}}, {{2, 9.0f, 40}}, {{3, 8.0f, 40}}, {{4, 8.0f, 40}}}) == "OK" && change.state == 0 && Y::var_bank_resistance_ref[4] > 0);
  check("a resistance of 0 is not a value", run({{{1, 0.0f, 40}}, {{2, 9.0f, 40}}}) == "Measuring");
  return fails != 0;
}
'''.replace("/*LOGIC*/", logic)
with tempfile.TemporaryDirectory() as tmp:
    out = pathlib.Path(tmp)
    (out / "t.cpp").write_text(code)
    subprocess.run(["g++", "-std=gnu++20", "-O1", "-Wall", "-Wno-unused-variable", "-fsanitize=address,undefined", str(out / "t.cpp"), "-o", str(out / "t")], check=True)
    sys.exit(subprocess.run([str(out / "t")]).returncode)
