#include <cmath>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <string>
#define ESP_LOGD(...)
static uint32_t g_ms = 1000;
static uint32_t millis() { return g_ms; }
struct Num { float state{NAN}; };
struct Bin { bool state{false}; bool has_state() { return true; } void turn_off() { state = false; } };
struct Script { bool running{false}; uint32_t since{0}; void execute() { running = true; since = g_ms; } void stop() { running = false; } bool is_running() { return running; } };
namespace Y {  // the entities and globals of YamBMS
static Script script_eoc_timer, script_cutoff_timer;
struct Stop { void execute() { script_eoc_timer.stop(); script_cutoff_timer.stop(); } } script_stop_timers;
struct Sel { std::string current_option() { return "Max Cell Voltage"; } } select_cutoff_cell_voltage;
struct Clock { time_t timestamp; Clock utcnow() { return *this; } } my_time{1766570000};
static Bin switch_float, switch_force_bulk, switch_eoc_timer, switch_charging, charging_allowed, discharging_allowed, equalizing, requested_force_charge;
static Num bulk_voltage, rebulk_voltage, cell_count, max_cell_voltage, total_voltage, current, battery_capacity, battery_soc, rebulk_soc, rebulk_days, requested_discharge_voltage;
static float var_cell_min_charge_v = 3.37f, var_cell_max_charge_v = 3.65f;
static bool var_eoc = false, var_force_float = false, var_rebulk_days_active = false, var_bms_charging_logic = false;
static time_t var_eoc_timestamp = 0;
static std::string var_charge_status = "Init", var_charge_status_before_wait = "Init";
}  // namespace Y
using namespace Y;
static std::string instruction;

static void step() {
  /*LOGIC*/
  /*INSTRUCTION*/
  instruction = charging_instruction;
  if (script_cutoff_timer.running && g_ms - script_cutoff_timer.since >= 60000) {  // script_eoc
    script_stop_timers.execute();
    var_charge_status = switch_float.state ? "Float" : "EOC";
    var_eoc = true;
    var_eoc_timestamp = my_time.timestamp;
  }
  g_ms += 1000;
}
static bool discharge() {
  /*DISCHARGE*/
  return discharging_instruction;
}
static void run(int s) { while (s--) step(); }
static void restart() {
  var_charge_status = var_charge_status_before_wait = "Init";
  if (!RESTORED) var_eoc = false;
  var_rebulk_days_active = false;
  script_stop_timers.execute();
}
static void battery(float cell, float amps, float soc) { max_cell_voltage.state = cell; total_voltage.state = cell * 16; current.state = amps; battery_soc.state = soc; }
static int failures = 0;
static void check(const char *what, bool ok) { printf("%s  %s\n", ok ? "PASS" : "FAIL", what); failures += !ok; }

int main() {
  switch_float.state = switch_charging.state = charging_allowed.state = discharging_allowed.state = true;
  bulk_voltage.state = 55.2f; rebulk_voltage.state = 52.8f; cell_count.state = 16; battery_capacity.state = 554;
  rebulk_soc.state = 85; rebulk_days.state = 14; requested_discharge_voltage.state = 44.8f;

  battery(3.33f, 50, 80); run(20);
  check("first start: Bulk", var_charge_status == "Bulk" && !var_eoc);
  battery(3.47f, 5, 98); run(120);
  check("full charge ends in Float", var_charge_status == "Float" && var_eoc && instruction == "Float");
  battery(3.36f, -3, 97); restart(); run(1);
  check("restart in Float: Float again from the first pass", var_charge_status == "Float" && instruction == "Float" && var_eoc);
  run(300);
  check("and it stays there", var_charge_status == "Float" && var_eoc);

  switch_float.state = false; restart(); run(2);
  check("restart with Float disabled: EOC", var_charge_status == "EOC" && instruction == "Stop");
  switch_float.state = true; run(2);

  battery(3.36f, -3, 97); charging_allowed.state = false; restart(); run(5);
  const bool wait = var_charge_status == "Wait" && instruction == "Stop";
  charging_allowed.state = true; run(1);
  check("restart while charging is not allowed: Wait, then Float", wait && var_charge_status == "Float");

  battery(3.31f, -3, 84); restart(); run(1);
  check("restart with SOC below the rebulk SOC: Bulk", var_charge_status == "Bulk" && instruction == "Bulk" && !var_eoc);
  battery(3.33f, 5, 92); restart(); run(1);
  check("restart during Bulk: Bulk", var_charge_status == "Bulk");

  battery(3.47f, 5, 98); run(120);
  battery(3.29f, -3, 97); restart(); run(1);
  check("restart with a low cell voltage: Bulk", var_charge_status == "Bulk");
  battery(3.47f, 5, 98); run(120);
  battery(3.36f, -3, 97); var_eoc_timestamp -= 15 * 86400; restart(); run(1);
  check("restart 15 days after the last full charge: Bulk", var_charge_status == "Bulk");
  battery(3.47f, 5, 98); run(120);
  battery(3.36f, -3, 97); switch_force_bulk.state = true; restart(); run(1);
  check("restart with Force Bulk: Bulk", var_charge_status == "Bulk");
  switch_force_bulk.state = false;

  auto at = [](float v) { total_voltage.state = v; return discharge(); };
  requested_discharge_voltage.state = NAN;
  check("discharge allowed while the DVL is not known", at(53));
  requested_discharge_voltage.state = 44.8f;
  check("discharge allowed at 53 V and at 44.9 V", at(53) && at(44.9f));
  check("stopped at 44.8 V", !at(44.8f));
  int changes = 0; bool last = false;
  for (int i = 0; i < 100; i++) { const bool on = at(last ? 44.5f : 46.5f); changes += on != last; last = on; }
  check("empty battery that recovers to 46.5 V: no on and off", changes == 0);
  check("allowed again above 48 V", !at(47.9f) && at(48.1f));
  discharging_allowed.state = false;
  check("never allowed if the BMS does not allow it", !at(53));
  return failures;
}
