#include <map>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <string>
#define ESP_LOGD(...)
#define ESP_LOGW(...)
#define ESP_LOGI(...)
static uint32_t g_ms = 1000;
static uint32_t millis() { return g_ms; }
struct Num {
  float state{NAN};
  bool has_state() { return !std::isnan(state); }
  void publish_state(float v) { state = v; }
  Num &make_call() { return *this; }
  Num &set_value(float v) { state = v; return *this; }
  void perform() {}
};
struct Text { std::string state; void publish_state(const std::string &v) { state = v; } };
struct Mode { int index{0}; int active_index() { return index; } };
struct Bin { bool state{false}; bool has_state() { return true; } void turn_off() { state = false; } void turn_on() { state = true; } };
struct Script { bool running{false}; uint32_t since{0}; void execute() { running = true; since = g_ms; } void stop() { running = false; } bool is_running() { return running; } };
namespace Y {  // the entities and globals of YamBMS
static Script script_eoc_timer, script_cutoff_timer;
struct Stop { void execute() { script_eoc_timer.stop(); script_cutoff_timer.stop(); } } script_stop_timers;
struct Sel { std::string current_option() { return "Max Cell Voltage"; } } select_cutoff_cell_voltage;
struct Eoc { void execute(); } script_eoc;
struct TopBalance { bool state{false}; void turn_off(); void turn_on(); } switch_top_balance;
static Num top_balance_time{60}, top_balance_residual_current{2}, top_balance_stable_time{10}, top_balance_cell_v{3.48f}, float_voltage{53.6f}, charger_offset_v{0.3f};
static float var_tb_unbalance = 1, var_tb_lowest_max_cell = 0, var_tb_highest_current = 1000, var_auto_float = 0, var_auto_cvl = 0, var_auto_custom_cvl = 0, var_cell_nominal_v = 3.2f;
static std::map<int, float> var_cell_empty_v;
static uint32_t var_tb_full_bitmask = 0, var_tb_ms_last = 0, var_tb_ms_held = 0, var_tb_ms_unstable = 0, var_tb_ms_low_current = 0;
static bool var_tb_start = false;
static Num absorption_time{0};
static time_t var_all_full_timestamp = 0;
static uint32_t var_abs_full_bitmask = 0, var_abs_ms_last = 0, var_abs_ms_held = 0, var_abs_ms_wait = 0;
static int var_bms_counter = 2, var_to_combine_bms_counter = 2;
static std::string var_tb_status = "Off";
struct Clock { bool valid{true}; bool is_valid() const { return valid; } time_t timestamp; Clock utcnow() { return *this; } } my_time{true, 1766570000};
static Bin switch_float, switch_force_bulk, switch_eoc_timer, switch_charging, charging_allowed, discharging_allowed, equalizing, requested_force_charge;
static Num max_charge_current{160};
static float var_auto_temperature_ccl = 0;
static Num bulk_voltage, rebulk_voltage, cell_count, max_cell_voltage, min_cell_voltage, total_voltage, current, battery_capacity, battery_soc, rebulk_soc, rebulk_days, requested_discharge_voltage, requested_charge_voltage, requested_charge_current, requested_discharge_current;
static float var_cell_min_charge_v = 3.37f, var_cell_max_charge_v = 3.65f;
static bool var_eoc = false, var_force_float = false, var_rebulk_days_active = false, var_bms_charging_logic = false, var_rebulk_days_tried = false;
static uint32_t var_rebulk_days_try_ms = 0;
static time_t var_eoc_timestamp = 0;
static std::string var_charge_status = "Init", var_charge_status_before_wait = "Init";
static Bin switch_rotation, switch_auto_soc_limit;
static bool var_rotation_ready = false, var_auto_soc_target_reached = false;
static time_t var_rotation_first = 0, var_rotation_tb_last = 0;
static Num rotation_top_balance_days{90}, charge_target_soc, days_to_top_balance, auto_soc_limit{80}, auto_soc_hysteresis{5}, auto_soc_ccl{1};
static bool var_rotation_asked = false, var_rotation_balancing = false, var_rotation_forced = false;
static Num days_to_full_charge;
static Text charge_mode, rotation_status, auto_soc_limit_status;
static Mode auto_soc_limit_mode;
static int var_charge_current_step = 1, var_auto_ccl_functions_count = 9;
static float var_auto_soc_limit = 0;
}  // namespace Y
using namespace Y;
static std::string instruction;
static float cvl = 0;
static int tb_starts = 0;
void TopBalance::turn_off() { state = false; }
void TopBalance::turn_on() { state = var_tb_start = true; var_tb_ms_held = 0; var_tb_status = "Starting"; tb_starts++; }
static void soc_limit() {
/*SOC LIMIT*/
}
static void rotation() {
/*ROTATION*/
}
void Eoc::execute() {
  var_abs_ms_held = var_abs_ms_wait = var_abs_full_bitmask = 0;
  var_rebulk_days_active = false;
  script_stop_timers.execute();
  var_charge_status = switch_float.state ? "Float" : "EOC";
  var_eoc = true;
  var_eoc_timestamp = my_time.timestamp;
}

static void step() {
  /*LOGIC*/
  /*INSTRUCTION*/
  instruction = charging_instruction;
  {
    float requested_charge_voltage;
    const int comm_interfaces_count = 1;
    /*CVL*/
    cvl = requested_charge_voltage;
  }
  if (script_cutoff_timer.running && g_ms - script_cutoff_timer.since >= 60000) script_eoc.execute();
  g_ms += 1000;
}
static bool discharge() {
  /*DISCHARGE*/
  return discharging_instruction;
}
static int sent[4];  // CVL, CCL, DCL, DVL of the CAN frame 0x351
static void limits(float cvl, float ccl, float dcl, float dvl) {
  Y::requested_charge_voltage.state = cvl; Y::requested_charge_current.state = ccl;
  Y::requested_discharge_current.state = dcl; Y::requested_discharge_voltage.state = dvl;
  /*LIMITS*/
  for (int i = 0; i < 4; i++) sent[i] = can_mesg[2 * i] | can_mesg[2 * i + 1] << 8;
}
static void run(int s) { while (s--) step(); }
static void restart() {
  var_charge_status = var_charge_status_before_wait = "Init";
  if (!RESTORED) var_eoc = false;
  var_rebulk_days_active = false;
  script_stop_timers.execute();
}
static void battery(float cell, float amps, float soc) { max_cell_voltage.state = cell; total_voltage.state = cell * 16; current.state = amps; battery_soc.state = soc; }
static float day_soc = 0, day_cvl = 0;
static bool day_balance = false;
// A day with the rotation: the charge follows the voltage requested by YamBMS, as a charger does
static void day(float soc_top, float spread_v, bool charger = true) {
  static float soc = 60;
  soc = 60;
  for (int s = 0; s < 39600; s++) {   // 9 h to charge and 2 h of discharge. The rest of the day is skipped
    const bool charging = charger && s < 32400;
    float cell, amps;
    if (!charging) { amps = -40; soc = std::max(50.0f, soc - 0.0025f); cell = soc > 90 ? 3.34f : 3.30f; }
    else if (soc < 99) { cell = soc >= 97 ? 3.43f : soc >= 65 ? 3.40f : 3.35f; amps = cvl >= 54.5f ? 70 : 0; if (!amps) cell = 3.35f; }
    else { cell = std::min(cvl / 16, 3.55f); amps = cvl >= 54.5f ? 4 : 0; if (!amps) cell = 3.35f; }
    if (charging) soc = std::min(soc_top, soc + amps / 554 / 36);
    static int up = 0;   // A JK goes to 100% after its RCV time (0.2 h) at 3.445 V per cell
    up = cell >= 3.445f ? up + 1 : 0;
    if (up >= 720) soc = soc_top;
    battery(cell, amps, floorf(soc));
    var_tb_lowest_max_cell = cell; var_tb_highest_current = fabsf(amps) / 2; var_tb_unbalance = cell > 3.48f ? spread_v / 4 - 0.01f : spread_v - 0.01f;
    if (soc >= 99.9f) { var_tb_full_bitmask |= 3; var_abs_full_bitmask |= 3; }
    step();
    soc_limit(); var_charge_current_step = 1;
    if (s % 10 == 0) rotation();
    my_time.timestamp++;
    day_soc = std::max(day_soc, soc); day_cvl = std::max(day_cvl, cvl); day_balance |= switch_top_balance.state;
  }
  my_time.timestamp += 86400 - 39600;
}
static void one_day(float spread_v, bool charger = true) { day_soc = day_cvl = 0; day_balance = false; day(100, spread_v, charger); }
static int failures = 0;
static void check(const char *what, bool ok) { printf("%s  %s\n", ok ? "PASS" : "FAIL", what); failures += !ok; }

float jk_alarms(float jk_errors, uint32_t jk_bits) {
/*ALARMS*/
}
float jk_alarms(float jk_errors) { return jk_alarms(jk_errors, std::isnan(jk_errors) ? 0 : jk_errors); }
float jk_bits(uint32_t bits) { return jk_alarms((float) bits, bits); }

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
  battery(3.29f, -3, 97); restart(); run(REST ? 310 : 1);
  check("restart with a low cell voltage: Bulk", var_charge_status == "Bulk");
  battery(3.47f, 5, 98); run(120);
  battery(3.36f, -3, 97); var_eoc_timestamp -= 15 * 86400; restart(); run(1);
  check("restart 15 days after the last full charge: Bulk", var_charge_status == "Bulk");
  battery(3.47f, 5, 98); run(120);
  battery(3.36f, -3, 97); switch_force_bulk.state = true; restart(); run(1);
  check("restart with Force Bulk: Bulk", var_charge_status == "Bulk");
  switch_force_bulk.state = false;

  // Top Balance, with two banks: highest cell and current of each one
  auto banks = [](float c1, float a1, float c2, float a2) {
    battery(std::max(c1, c2), a1 + a2, 98);
    var_tb_lowest_max_cell = std::min(c1, c2);
    var_tb_highest_current = std::max(std::fabs(a1), std::fabs(a2));
  };
  auto start = [] { switch_top_balance.state = true; var_tb_start = true; var_eoc = false; var_charge_status = "Float"; equalizing.state = false; };
  const auto on = [] { return switch_top_balance.state; };
  auto near = [](float a, float b) { return std::fabs(a - b) < .01f; };
  start(); banks(3.40f, 20, 3.40f, 20); run(5);
  check("top balance: starts from Float and asks for 16 x 3.48 + 0.3 V", on() && instruction == "Bulk" && near(cvl, 55.98f));
  banks(3.452f, 1.1f, 3.43f, 5.1f); run(3600);
  check("only one bank is up: the hour does not run and the charge does not end", on() && var_tb_ms_held == 0 && instruction == "Bulk");
  banks(3.452f, 1, 3.45f, 5); run(3700);
  check("both up, but 5 A still go into one bank: the hour does not run yet", on() && var_tb_ms_held == 0 && var_tb_status == "Waiting: residual current");
  var_tb_full_bitmask = 1; banks(3.455f, .5f, 3.455f, 1); run(60);
  check("the hour starts when the last bank is below the residual current", var_tb_ms_held > 55000 && var_tb_ms_held < 65000 && var_tb_status == "Balancing time running");
  run(4000);
  check("one bank has not reached 100%: it goes on", on() && var_tb_status == "Waiting: 100% SoC of every BMS");
  var_tb_full_bitmask = 3; run(1);
  check("the last bank reaches 100%: completed, Float at 53.9 V, full charge recorded", !on() && var_tb_status == "Completed" && instruction == "Float" && near(cvl, 53.9f) && var_eoc);

  start(); run(1); var_tb_full_bitmask = 3; var_tb_unbalance = .003f; equalizing.state = false; run(1500);
  const bool spread = on() && var_charge_status == "Bulk";
  var_tb_unbalance = -.002f; equalizing.state = true; run(600);
  const bool waits = on() && var_charge_status == "Bulk" && instruction == "Bulk";
  run(180);
  check("the cells get closer than the balancer trigger: completed 10 minutes later, balancing or not", spread && waits && !on() && var_tb_status == "Completed");
  start(); run(1); var_tb_full_bitmask = 3; equalizing.state = false;
  for (int i = 0; i < 70; i++) { var_tb_unbalance = .002f; run(2); var_tb_unbalance = -.002f; run(8); }
  check("the readings jump 2 mV above it now and then: completed too", !on() && var_tb_status == "Completed");
  start(); run(1); var_tb_full_bitmask = 3; var_tb_unbalance = -.002f; run(500); var_tb_unbalance = .02f; run(60); var_tb_unbalance = -.002f; run(400);
  check("a minute with a real spread starts the 10 minutes again", on()); run(500);
  check("and it ends after them", !on());
  start(); run(1); var_tb_full_bitmask = 3; var_tb_unbalance = .003f; run(3500); const bool goes_on = on(); run(150);
  check("the cells never get that close: it ends at the hour", goes_on && !on() && var_tb_status == "Completed");
  start(); run(1); var_tb_full_bitmask = 3; var_tb_unbalance = -.002f; banks(3.455f, 5, 3.455f, 1); run(3000);
  check("cells together, but a bank still takes 5 A: it goes on", on() && var_tb_ms_held < 15000); banks(3.455f, 1, 3.455f, 1);
  start(); run(1); var_tb_full_bitmask = 3; run(400);
  banks(3.455f, 6, 3.455f, 6); run(5); banks(3.455f, 1, 3.455f, 1); run(210);
  check("a current peak of 5 s does not restart the 10 minutes", !on() && var_tb_status == "Completed");
  start(); run(1); var_tb_full_bitmask = 3; run(400);
  banks(3.455f, 6, 3.455f, 6); run(30); banks(3.455f, 1, 3.455f, 1); run(400);
  check("30 s above the residual current do", on() && var_tb_ms_held < 830000);
  run(220);
  check("and it ends 10 minutes later", !on());

  start(); equalizing.state = true; run(1800); var_to_combine_bms_counter = 1; run(1800);
  const uint32_t held = var_tb_ms_held;
  check("a missing BMS stops the hour", on() && held < 1810000 && held > 1790000 && var_tb_status == "Paused: BMS missing");
  var_to_combine_bms_counter = 2; g_ms += 600000; run(5);
  check("time without data is not counted", var_tb_ms_held < held + 6000);
  charging_allowed.state = false; run(5);
  const bool paused = instruction == "Stop" && on();
  charging_allowed.state = true; run(2);
  check("charging not allowed: nothing is asked for, then it goes on", paused && instruction == "Bulk" && on());
  banks(3.56f, 1, 3.46f, 1); run(3); banks(3.50f, 1, 3.46f, 1); run(1); banks(3.55f, 1, 3.46f, 1); run(9);
  check("a cell above 3.55 V for less than 10 s: it goes on", on() && instruction == "Bulk");
  run(2);
  check("10 s in a row: Float, not a full charge", !on() && instruction == "Float" && near(cvl, 53.9f) && !var_eoc);
  banks(3.455f, 1, 3.455f, 1); start(); run(5); banks(3.58f, 1, 3.46f, 1); run(1);
  check("a cell at 3.58 V: Float at once", !on() && instruction == "Float" && var_tb_status == "Stopped: cell voltage too high");
  start(); banks(3.36f, 30, 3.36f, 30); run(7 * 3600); const bool empty = on();
  banks(3.455f, 1, 3.43f, 9); run(2 * 3600); const bool slow = on() && var_tb_ms_held == 0;
  banks(3.455f, 1, 3.455f, 1); run(1); var_tb_full_bitmask = 3; run(615);
  check("7 hours to fill and 2 more for the slowest bank: not stopped by the limit", empty && slow && !on() && var_tb_status == "Completed");
  start(); banks(3.455f, 1, 3.43f, 9); run(10 * 3600); const bool never = on(); run(2 * 3600);
  check("one bank never stops absorbing: until 20% of the capacity more", never && !on() && var_tb_status == "Stopped: more charge than expected");
  start(); for (int h = 0; h < 48; h++) { banks(3.455f, 1, 3.43f, 9); run(3000); banks(3.40f, -30, 3.40f, -30); run(600); }
  check("a load pulls the voltage down every hour: it ends anyway", !on());
  start(); banks(3.36f, 4, 3.36f, 3); run(40 * 3600);
  check("40 hours of a very slow charge: it goes on", on());
  start(); banks(3.42f, 1, 3.42f, 1); run(48 * 3600);
  check("the charger never reaches the voltage: it ends anyway", !on());
  // Is energy going into the battery?
  auto charging = [&] { start(); var_tb_full_bitmask = 0; banks(3.35f, 32, 3.35f, 28); run(3600); };
  auto minutes = [&] { int m = 0; while (on() && m < 600) { run(60); m++; } return m; };
  charging(); banks(3.28f, -32, 3.28f, -28); const int spent = minutes();
  check("60 A of steady discharge: it ends in 10 to 25 minutes", spent >= 10 && spent <= 25 && var_tb_status == "Stopped: battery discharging" && near(cvl, 55.5f) && instruction == "Bulk");
  charging(); banks(3.27f, -45, 3.27f, -45); run(8 * 60); banks(3.35f, 32, 3.35f, 28); run(3600);
  check("a load of 90 A for 8 minutes: it goes on", on());
  charging(); banks(3.33f, 0, 3.33f, 0); const int idle = minutes();
  check("no charge at all: it ends in 1 to 2 hours", idle >= 60 && idle <= 120 && var_tb_status == "Stopped: battery not charging");
  start(); banks(3.33f, 0, 3.33f, 0); const int never_started = minutes();
  check("the charge never starts: the same", never_started >= 60 && never_started <= 120 && var_tb_status == "Stopped: battery not charging");
  charging(); banks(3.34f, 6, 3.34f, 5); run(10 * 3600);
  check("11 A left by the heat pump, for 10 hours: it goes on", on());
  charging(); banks(3.455f, 1, 3.455f, 1); const int not_full = minutes();
  check("a BMS does not reach 100%: an hour after the balancing time", not_full >= 119 && not_full <= 122 && var_tb_status == "Stopped: a BMS does not reach 100%");
  g_ms = 0xFFFFFFFFu - 1000000; start(); banks(3.455f, 1, 3.455f, 1); run(1); var_tb_full_bitmask = 3; run(590);
  const bool wrap = on();
  run(15);
  check("the 49-day clock overflow does not matter", wrap && !on() && var_tb_status == "Completed");
  start(); run(1); switch_force_bulk.state = true; var_tb_full_bitmask = 3; run(3610);
  check("with Force Bulk on, it also ends in Float", !on() && instruction == "Float" && !switch_force_bulk.state);

  // Absorption of every bank in a usual charge
  switch_force_bulk.state = false; absorption_time.state = 15; switch_top_balance.state = false;
  auto fresh = [&] { banks(3.33f, 20, 3.33f, 20); battery_soc.state = 90; var_eoc = false; var_charge_status = "Bulk"; run(20); };
  fresh(); equalizing.state = true; run(30);
  check("usual charge while the cells are balanced: still Bulk", var_charge_status == "Bulk" && instruction == "Bulk"); equalizing.state = false;
  fresh(); banks(3.452f, 1.1f, 3.45f, 5.1f); run(1800);
  check("usual charge, 5 A still go into the second bank: it is not ended", var_charge_status == "Cut-Off" && !var_eoc && near(cvl, 55.5f));
  var_abs_full_bitmask = 3; banks(3.452f, .5f, 3.451f, 1.5f); run(800);
  const bool absorbs = !var_eoc;
  run(200);
  check("both banks absorbed for 15 minutes: full charge", absorbs && var_eoc && var_charge_status == "Float");
  fresh(); banks(3.452f, 1.1f, 3.45f, 5.1f); run(3500);
  const bool patient = !var_eoc;
  run(200);
  check("a bank that never drops below the residual current: an hour at most", patient && var_eoc);
  fresh(); banks(3.452f, 1, 3.451f, 1); run(20); var_abs_full_bitmask = 1; run(1800);
  const bool one = !var_eoc && var_charge_status == "Cut-Off";
  var_abs_full_bitmask = 3; run(70);
  check("one bank is not at 100% after the 15 minutes: it waits, and ends when it gets there", one && var_eoc);
  fresh(); banks(3.452f, 1, 3.451f, 1); run(20); var_abs_full_bitmask = 1; run(3500);
  const bool still = !var_eoc;
  run(200);
  check("a bank that never reaches 100%: an hour at most", still && var_eoc && var_charge_status == "Float");
  check("and the next charge does not remember who was full", var_abs_full_bitmask == 0);
  // The banks reach 100% one after the other, and the first one is at 99% again by then
  var_all_full_timestamp = my_time.timestamp - 20 * 86400;
  fresh(); banks(3.452f, 1, 3.451f, 1); run(20); var_abs_full_bitmask = 1; run(300);
  const bool notyet = my_time.timestamp - var_all_full_timestamp > 86400;
  var_abs_full_bitmask = 3; run(900);
  check("banks at 100% at different moments of the charge: it is a full charge of all", notyet && var_eoc && my_time.timestamp - var_all_full_timestamp < 3600);
  // A cell stop leaves nothing behind for the next charge
  if (LIMITS) {
    fresh(); banks(3.452f, 1, 3.451f, 1); run(600); banks(3.56f, 1, 3.451f, 1); run(15);
    check("a cell stop during the absorption: its minutes are forgotten", var_charge_status == "Float" && var_abs_ms_held == 0 && var_abs_ms_wait == 0);
  }
  // Rebulk voltage under load
  auto fl = [&](float v, float a) { banks(v, a / 2, v, a / 2); battery_soc.state = 95; var_eoc = true; var_charge_status = "Float"; var_rebulk_days_active = false; };
  var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp;
  fl(3.35f, -5); run(20); fl(3.29f, -90); run(1800);
  check(REST ? "95%, half an hour with 90 A and 3.29 V: still Float" : "without the option: Bulk at once", var_charge_status == (REST ? "Float" : "Bulk"));
  if (REST) {
    banks(3.298f, -5, 3.298f, -5); run(120); const bool relaxing = var_charge_status == "Float"; banks(3.32f, -5, 3.32f, -5); run(600);
    check("the load stops and the cells recover: still Float", relaxing && var_charge_status == "Float");
    banks(3.29f, -5, 3.29f, -5); run(290); const bool before5 = var_charge_status == "Float"; run(20);
    check("3.29 V at rest for 5 minutes: Bulk", before5 && var_charge_status == "Bulk");
    fl(3.24f, -90); run(1);
    check("3.24 V: Bulk at once, with any current", var_charge_status == "Bulk");
    fl(3.29f, -90); battery_soc.state = 85; run(1);
    check("85% SoC: Bulk, with any current", var_charge_status == "Bulk");
  }
  // Days since the last full charge
  auto days = [&](int full, int eoc) { banks(3.36f, -3, 3.36f, -3); battery_soc.state = 97; var_eoc = true; var_charge_status = "Float"; var_rebulk_days_active = false;
    var_all_full_timestamp = full < 0 ? 0 : my_time.timestamp - full * 86400; var_eoc_timestamp = my_time.timestamp - eoc * 86400; run(3); return var_charge_status == "Bulk"; };
  check("15 days without every bank at 100%, last charge 3 days ago: Bulk", days(15, 3));
  check("the same with a charge today: not again until tomorrow", !days(15, 0));
  check("every bank at 100% 3 days ago: no Bulk", !days(3, 3));
  check("never at 100%: the days count from the last charge", days(-1, 15) && !days(-1, 3));
  absorption_time.state = 0;
  check("absorption disabled: the days count from the last charge", !days(15, 3));
  absorption_time.state = 15; var_all_full_timestamp = 0; var_eoc_timestamp = my_time.timestamp; var_rebulk_days_active = false;
  fresh(); banks(3.452f, 1, 3.451f, 1); run(600); var_abs_full_bitmask = 3; banks(3.36f, -20, 3.36f, -20); run(60);
  const bool forgot = var_abs_full_bitmask == 0;
  banks(3.452f, 1, 3.451f, 1); run(20); var_abs_full_bitmask = 3; run(580);
  check("a deep pause starts the 15 minutes again", forgot && !var_eoc);
  run(400);
  check("and then it ends", var_eoc);
  absorption_time.state = 0; fresh(); banks(3.452f, 1.1f, 3.45f, 5.1f); run(100);
  check("absorption disabled: it ends as always", var_eoc && var_charge_status == "Float");

  // Cell voltage limits of any charge
  switch_float.state = true;
  auto bulk = [&](float volts) { banks(3.40f, 20, 3.40f, 20); battery_soc.state = 90; bulk_voltage.state = volts; var_eoc = false; var_charge_status = "Bulk"; run(5); };
  bulk(55.2f);
  check("usual Bulk of 55.2 V: 55.5 V are requested", near(cvl, 55.5f) && instruction == "Bulk");
  bulk(57.6f);
  check(LIMITS ? "Bulk of 57.6 V: no more than 56.0 + 0.3 V are requested" : "no limit set: 57.6 + 0.3 V are requested", near(cvl, LIMITS ? 56.3f : 57.9f));
  bool same = true;
  for (float volts : {54.4f, 55.2f, 55.6f, 56.0f}) { bulk(volts); start(); top_balance_cell_v.state = 3.50f; run(5); same &= near(cvl, 56.3f); switch_top_balance.state = false; }
  check("top balance at 3.50 V per cell: 56.0 + 0.3 V with any Bulk V.", same);
  bulk(55.2f);
  check("and the usual 55.5 V when it is off", near(cvl, 55.5f));
  bulk(55.2f); switch_force_bulk.state = true; max_cell_voltage.state = 3.549f; run(3);
  check("a cell at 3.549 V: it goes on", instruction == "Bulk");
  max_cell_voltage.state = 3.55f; run(9);
  check("a cell at 3.55 V for 9 s: it goes on", instruction == "Bulk");
  run(2);
#if LIMITS
  check("10 s in a usual charge: Float, not a full charge", instruction == "Float" && near(cvl, 53.9f) && !var_eoc && !switch_force_bulk.state);
  int starts = 0; battery_soc.state = 80;
  for (int i = 0; i < 100; i++) { max_cell_voltage.state = i % 2 ? 3.47f : 3.54f; run(1); starts += instruction == "Bulk"; }
  check("low SOC and a runner cell: it does not switch on and off", starts == 0);
  max_cell_voltage.state = 3.44f; run(2);
  check("below 3.45 V it charges again", instruction == "Bulk");
  max_cell_voltage.state = 3.58f; run(1);
  check("a cell at 3.58 V in a usual charge: Float at once", instruction == "Float");
#else
  check("no stop set: it goes on as always", instruction == "Bulk");
#endif
  switch_force_bulk.state = false; bulk_voltage.state = 55.2f;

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
  // JK : the voltage of an empty cell set in each BMS, here 2.64 V
  var_cell_empty_v[1] = 2.60f; var_cell_empty_v[2] = 2.64f; requested_discharge_voltage.state = 42.24f;
  auto cell = [&](float v, float lowest) { min_cell_voltage.state = lowest; return at(v); };
  check("cut-off of the JK: allowed at 43 V with its lowest cell at 2.65 V", cell(53, 3.3f) && cell(43, 2.65f));
  check("stopped by the lowest cell, before the average", !cell(43, 2.64f));
  check("and by the average", cell(53, 3.3f) && !cell(42.2f, 2.65f));
  check("not allowed again until the lowest cell is above it too", !cell(49, 2.80f) && cell(49, 3.05f));
  var_cell_empty_v.clear(); min_cell_voltage.state = NAN;
  discharging_allowed.state = false;
  check("never allowed if the BMS does not allow it", !at(53));

  bool exact = true, prudent = true;
  for (int v = 400; v <= 600; v++) {  // as the core adds them: voltage + charger offset
    limits((v - 3) / 10.0f + 0.3f, v / 2, v / 2, v / 10.0f);
    exact &= sent[0] == v && sent[1] == v / 2 * 10 && sent[2] == v / 2 * 10 && sent[3] == v;
  }
  check("limits of 40.0 to 60.0 V are sent exactly", exact);
  for (int v = 40000; v <= 60000; v += 7) {
    limits(v / 1000.0f, v / 400.0f, v / 400.0f, v / 1000.0f);
    prudent &= sent[0] <= v / 100.0 + .02 && sent[1] <= v / 40.0 + .02 && sent[2] <= v / 40.0 + .02 && sent[3] >= v / 100.0 - .02;
  }
  limits(53.96f, 127.96f, 151.96f, 44.84f);
  check("never beyond the limit: 53.96 V is sent as 53.9, DVL 44.84 V as 44.9", prudent && sent[0] == 539 && sent[1] == 1279 && sent[2] == 1519 && sent[3] == 449);

  check("BMS without data: alarms unknown, not all of them", std::isnan(jk_alarms(NAN)));
  check("no alarm is 0", jk_alarms(0) == 0);
  check("cell OVP and UVP", jk_alarms(0x10) == 0x02 && jk_alarms(0x800) == 0x04);
  check("charging too cold: low temperature charge alarm", jk_alarms(0x200) == 0x40);
  check("discharge that does not turn on, faults of the switches: contactor alarm", jk_alarms(0x100000) == 0x200 && jk_alarms(0x10000) == 0x200 && jk_alarms(0x20000) == 0x200);
  check("PLC module: internal alarm", jk_alarms(0x800000) == 0x800);
  check("second level alarms: SCP release, OCP II and III, discharge too cold", jk_bits(1u << 24) == 0x400 &&
        jk_bits(1u << 25) == 0x80 && jk_bits(1u << 26) == 0x80 && jk_bits(1u << 27) == 0x10 && jk_bits(1u << 28) == 0);
  check("cell OVP is kept together with OCP III", jk_bits(1u << 26 | 0x11) == 0x882);
  // Too cold or too hot to charge: the voltage of Stop, for the inverters that do not follow a CCL of 0 A
  {
    const auto near = [](float a, float b) { return std::fabs(a - b) < 0.01f; };
    const auto volts = [&](const char *status, float derating) { var_charge_status = status; var_auto_temperature_ccl = derating; run(1); return cvl; };
    switch_top_balance.state = false; charging_allowed.state = switch_charging.state = switch_float.state = true;
    max_charge_current.state = 160; battery(3.30f, 0, 50);
    const float bulk = volts("Bulk", 0);
    check("cold: normal voltage while some current is allowed", bulk > 55 && near(volts("Bulk", -100), bulk) && near(volts("Bulk", -159), bulk));
    check("cold: 51.5 V in Bulk when no current is allowed", near(volts("Bulk", -160), 51.5f) && instruction == "Bulk");
    check("cold: the same if it is rounded to 0 A", near(volts("Bulk", -159.6f), 51.5f));
    check("cold: the voltage comes back with the temperature", near(volts("Bulk", -150), bulk));
    var_auto_custom_cvl = -5; check("cold: a lower voltage is kept", near(volts("Bulk", -160), bulk - 5)); var_auto_custom_cvl = 0;
    max_charge_current.state = 0;
    check("a full BMS with a limit of 0 A keeps its voltage", near(volts("Bulk", 0), bulk));
    max_charge_current.state = NAN; check("nothing changes without data", near(volts("Bulk", 0), bulk));
    max_charge_current.state = 160; var_auto_temperature_ccl = 0;
  }
  // Charge rotation: 95% every day, 100% every 10 days, Top Balance after 90
  absorption_time.state = 30; top_balance_cell_v.state = 3.5f; top_balance_stable_time.state = 5; top_balance_residual_current.state = 5;
  bulk_voltage.state = 55.2f; rebulk_voltage.state = 52.8f; rebulk_soc.state = 85; rebulk_days.state = 14; battery_capacity.state = 554;
  switch_float.state = switch_charging.state = charging_allowed.state = discharging_allowed.state = true;
  switch_force_bulk.state = switch_top_balance.state = switch_eoc_timer.state = requested_force_charge.state = false;
  var_bms_counter = var_to_combine_bms_counter = 2; var_tb_status = "Off"; var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp; restart();
  switch_rotation.state = true; tb_starts = 0;
  bool manual_seen = false;
  int partial = 0, full_days = 0, balances = 0, first_balance = 0, gap = 0, worst_gap = 0; float top_partial = 0, top_v = 0;
  for (int d = 1; d <= 110; d++) {
    one_day(0.012f); gap++;
    if (day_soc >= 99.9f) { full_days++; worst_gap = std::max(worst_gap, gap); gap = 0; } else { partial++; top_partial = std::max(top_partial, day_soc); }
    manual_seen |= charge_mode.state != "AUTO"; if (day_balance) { balances++; if (!first_balance) first_balance = d; } else top_v = std::max(top_v, day_cvl);
  }
  printf("      110 days: %d partial (up to %.1f%%), %d full (every %d days), %d Top Balance (the first on day %d)\n", partial, top_partial, full_days, worst_gap, balances, first_balance);
  check("rotation: the numbers are set the first time", auto_soc_limit.state == 95 && rebulk_days.state == 10 && switch_auto_soc_limit.state);
  check("rotation: a usual charge ends a little after 95%", top_partial >= 95 && top_partial < 98);
  check("rotation: a full charge every 10 days", worst_gap <= 11 && full_days >= 9 && full_days <= 11);
  check("rotation: a Top Balance every 90 days, with even cells", balances == 1 && first_balance >= 90 && first_balance <= 101 && var_tb_status == "Completed");
  check("rotation: the higher voltage only in the Top Balance", top_v < 55.6f);
  check("rotation: always AUTO without anything asked for by hand", !manual_seen);
  check("rotation: status and target", rotation_status.state == "Normal: up to 95%" && charge_target_soc.state == 95);

  tb_starts = 0; var_rotation_tb_last = my_time.timestamp - 20 * 86400; for (int d = 0; d < 9; d++) one_day(0.03f); 
  check("rotation: uneven cells, but too soon for another Top Balance", tb_starts == 0);
  var_rotation_tb_last = my_time.timestamp - 31 * 86400; var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp - 11 * 86400; one_day(0.03f);
  check("rotation: uneven cells bring the Top Balance forward", tb_starts == 1 && day_balance);
  tb_starts = 0; var_rotation_tb_last = 0; rotation_top_balance_days.state = 0; var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp - 11 * 86400; one_day(0.03f);
  check("rotation: 0 days, no automatic Top Balance", tb_starts == 0 && day_soc >= 99.9f);
  rotation_top_balance_days.state = 90;

  var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp - 11 * 86400; tb_starts = 0; one_day(0.012f, false); one_day(0.012f, false);
  check("rotation: without a charger the full charge stays pending", var_rebulk_days_active && charge_target_soc.state == 100 && rotation_status.state == "Full charge" && tb_starts == 0);
  one_day(0.012f);
  check("rotation: and it is done when there is one", day_soc >= 99.9f && !var_rebulk_days_active && charge_target_soc.state == 95);

  one_day(0.012f); const float usual = day_soc;
  { /*FULL NOW*/ }
  rotation(); const bool asked = charge_target_soc.state == 100 && rotation_status.state == "Full charge" && charge_mode.state == "MAN"; one_day(0.012f);
  check("rotation: the button asks for a full charge, only one", usual < 98 && asked && day_soc >= 99.9f && charge_target_soc.state == 95 && charge_mode.state == "AUTO");
  switch_top_balance.turn_on(); rotation();
  check("rotation: MAN with a Top Balance started by hand", charge_mode.state == "MAN" && rotation_status.state == "Top Balance");
  switch_top_balance.turn_off(); rotation();
  check("rotation: and AUTO after it", charge_mode.state == "AUTO");

  // Little current at 95%: the Cut-Off must not turn a usual charge into a full one
  var_charge_status = "Cut-Off"; rotation();
  check("rotation: no Cut-Off in a usual charge", var_charge_status == "Float");
  switch_force_bulk.state = true; var_charge_status = "Cut-Off"; rotation();
  check("rotation: Force Bulk is respected", var_charge_status == "Cut-Off" && charge_target_soc.state == 100);
  switch_force_bulk.state = false; var_charge_status = "Float"; rotation();
  my_time.valid = false; rotation();
  check("rotation: without a clock the days to the Top Balance are unknown", std::isnan(days_to_top_balance.state));
  my_time.valid = true; rotation();
  check("rotation: and known again with it", days_to_top_balance.state > 0);
  { const float before = auto_soc_limit.state; auto_soc_limit.state = NAN; rotation();
    check("rotation: no target while the limit has no value", charge_target_soc.state == 95 && rotation_status.state == "Normal: up to 95%");
    auto_soc_limit.state = before; }
  switch_rotation.state = false; rotation();
  check("rotation: turning it off takes the limit away", !switch_auto_soc_limit.state);
  one_day(0.012f);
  check("rotation: off, the usual full charge", day_soc >= 99.9f && rotation_status.state == "Full charge" && charge_mode.state == "MAN" && charge_target_soc.state == 100);
  switch_auto_soc_limit.state = true; auto_soc_limit.state = 80; rotation();
  check("rotation: off, with a limit set by hand", charge_mode.state == "MAN" && charge_target_soc.state == 80 && rotation_status.state == "Normal: up to 80%");

  // What the reviews of 31 December 2026 found, each one with the real code
  auto setup = [] {
    absorption_time.state = 30; top_balance_cell_v.state = 3.5f; top_balance_stable_time.state = 5; top_balance_residual_current.state = 2;
    bulk_voltage.state = 55.2f; rebulk_voltage.state = 52.8f; rebulk_soc.state = 85; rebulk_days.state = 10; battery_capacity.state = 554;
    switch_float.state = switch_charging.state = charging_allowed.state = discharging_allowed.state = true;
    switch_force_bulk.state = switch_top_balance.state = switch_eoc_timer.state = requested_force_charge.state = equalizing.state = false;
    var_bms_counter = var_to_combine_bms_counter = 2; var_tb_status = "Off"; var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp; restart();
    var_eoc = false; switch_rotation.state = switch_auto_soc_limit.state = true; auto_soc_limit.state = 95; rotation_top_balance_days.state = 0;
    var_rotation_forced = var_rotation_asked = var_rebulk_days_tried = var_auto_soc_target_reached = false; var_tb_unbalance = -0.005f; tb_starts = 0;
    var_abs_ms_held = var_abs_ms_wait = var_abs_full_bitmask = 0; battery(3.30f, -20, 60); run(3); rotation(); };
  auto tick = [](int s) { step(); soc_limit(); var_charge_current_step = 1; if (s % 10 == 0) rotation(); my_time.timestamp++; };
  // Minutes at the top until the end of the charge, with these BMS full (bits) and the balancer of a BMS on or off
  auto top_minutes = [&](int full_bits, bool balancer) {
    battery(3.35f, 70, 90); var_tb_lowest_max_cell = 3.35f; var_tb_highest_current = 35; for (int s = 0; s < 30; s++) tick(s);
    battery(3.452f, 2, 99); var_tb_lowest_max_cell = 3.451f; var_tb_highest_current = 1; equalizing.state = balancer;
    for (int s = 0; s < 4 * 3600; s++) { var_abs_full_bitmask = full_bits; tick(s); if (var_eoc) return s / 60; }
    return -1; };

  setup(); var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp - 11 * 86400; rotation(); run(2);
  { const bool due = var_rebulk_days_active; const int m = top_minutes(1, false);
    printf("      full charge by days with a BMS that does not reach 100%%: over after %d min\n", m);
    check("by days: a BMS that does not reach 100% ends the charge after 60 minutes", due && m >= 60 && m <= 63 && !var_rebulk_days_active);
    for (int s = 0; s < 600; s++) tick(s);
    check("by days: and no other try that day", !var_rebulk_days_active && var_charge_status == "Float" && charge_target_soc.state == 95); }
  setup(); var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp - 11 * 86400; rotation(); run(2);
  { const int m = top_minutes(3, true);
    check("by days: the balancer of a BMS does not hold the end of the charge, the absorption does", m >= 30 && m <= 33); }
  setup(); absorption_time.state = 0;
  check("without the absorption the balancer holds it, as before", top_minutes(3, true) == -1);

  setup(); var_all_full_timestamp = var_eoc_timestamp = 0; var_rotation_first = 0; one_day(0.012f);
  { const float first_day = day_soc; const bool recorded = var_eoc_timestamp > 0; one_day(0.012f);
    check("new installation: the first charge is a full one, the next ones are not", first_day >= 99.9f && recorded && day_soc < 98 && !var_rebulk_days_active); }

  setup(); one_day(0.012f);
  { const float usual = day_soc; const time_t before = var_eoc_timestamp; switch_force_bulk.state = true; one_day(0.012f);
    check("Force Bulk: a full charge with its absorption, recorded", usual < 98 && day_soc >= 99.9f && var_eoc_timestamp != before && !switch_force_bulk.state && !var_rotation_forced && charge_mode.state == "AUTO"); }

  setup(); var_eoc_timestamp = var_all_full_timestamp = my_time.timestamp + 5 * 86400; rotation();
  check("a date in the future is brought back to now", var_eoc_timestamp <= my_time.timestamp && var_all_full_timestamp <= my_time.timestamp);

  // Days to the next full charge
  setup(); rotation();
  check("days to the full charge: 10 after one today", days_to_full_charge.state == 10);
  var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp - 4 * 86400; rotation();
  check("days to the full charge: 6 four days later", days_to_full_charge.state == 6);
  var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp - 11 * 86400; rotation(); run(2); rotation();
  check("days to the full charge: 0 when it is due", days_to_full_charge.state == 0 && var_rebulk_days_active);
  my_time.valid = false; rotation(); check("days to the full charge: unknown without a clock", std::isnan(days_to_full_charge.state)); my_time.valid = true;
  rebulk_days.state = 0; rotation(); check("days to the full charge: unknown with Rebulk Days at 0", std::isnan(days_to_full_charge.state));

  // First start with the absorption disabled
  setup(); var_rotation_ready = false; absorption_time.state = 0; rotation();
  check("first start: the absorption is enabled if it was not", absorption_time.state == 30);
  var_rotation_ready = false; absorption_time.state = 45; rotation();
  check("first start: an absorption already set is kept", absorption_time.state == 45);

  // The Top Balance of the rotation: only at the end of a full charge that is done, and with every BMS
  auto top = [&](float held_min, int full_bits, int combined) {
    setup(); rotation_top_balance_days.state = 90; var_rotation_first = my_time.timestamp - 100 * 86400; var_rotation_tb_last = 0;
    var_rebulk_days_active = true; var_charge_status = "Cut-Off"; var_tb_lowest_max_cell = 3.451f; var_tb_highest_current = 1;
    var_eoc_timestamp = my_time.timestamp - 11 * 86400; var_abs_ms_held = held_min * 60000; var_abs_full_bitmask = full_bits; var_to_combine_bms_counter = combined; rotation(); return tb_starts; };
  check("Top Balance due: not after 5 minutes of a 30 minute absorption", top(6, 3, 2) == 0);
  check("Top Balance due: not while a BMS has not reached 100%", top(31, 1, 2) == 0);
  check("Top Balance due: not with a BMS missing", top(31, 3, 1) == 0);
  { const int started = top(31, 3, 2);
    check("Top Balance due: started when the absorption is done", started == 1);
    check("Top Balance due: and the full charge is recorded then, whatever happens to it", !var_rebulk_days_active && var_eoc_timestamp == my_time.timestamp); }
  switch_top_balance.state = false; var_tb_status = "Stopped: battery discharging"; var_charge_status = "Float"; rotation(); rotation();
  check("Top Balance stopped: a usual charge the next day, not another full one", !var_rebulk_days_active && charge_target_soc.state == 95 && rotation_status.state == "Normal: up to 95%");
  // Uneven cells: 30 days at least, also from the first start
  setup(); rotation_top_balance_days.state = 365; var_rotation_tb_last = 0; var_rotation_first = my_time.timestamp - 5 * 86400;
  var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp - 11 * 86400; one_day(0.03f);
  check("uneven cells 5 days after the first start: no Top Balance yet", tb_starts == 0 && day_soc >= 99.9f);

  // Top Balance with a BMS missing: the voltage of Bulk, not its own
  setup(); switch_top_balance.turn_on(); battery(3.40f, 30, 97); run(3); const float tb_v = cvl;
  var_to_combine_bms_counter = 1; run(3);
  check("Top Balance with a BMS missing: the usual voltage", tb_v > 56 && cvl < 55.6f && cvl > 55);
  switch_top_balance.turn_off(); var_to_combine_bms_counter = 2;

  // SoC limit reached before, and a rebulk above "limit - hysteresis"
  setup(); var_charge_status = "Bulk"; var_auto_soc_target_reached = true; battery(3.40f, 40, 96); rotation();
  check("limit reached before: a charge started above it does not go on", var_charge_status == "Float");
  var_charge_status = "Bulk"; battery(3.29f, 40, 96); rotation();
  check("but with a low voltage the SoC is wrong, and it charges", var_charge_status == "Bulk");
  battery(3.40f, 40, 96); auto_soc_limit_mode.index = 1; rotation();
  check("and in the CCL mode of the limit it stays in Bulk", var_charge_status == "Bulk"); auto_soc_limit_mode.index = 0;
#if LIMITS
  // A cell at the stop voltage in a full charge by days: the try of the day, not a loop
  setup(); var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp - 11 * 86400; rotation(); run(2);
  { int stops = 0, up = 0; float soc = 96; std::string last = "";
    for (int s = 0; s < 3 * 3600; s++) {
      const bool bulk = cvl >= 54.5f; const float amps = bulk ? 6 : 0;
      up = bulk ? up + 1 : 0; const float cell = bulk ? std::min(3.44f + up * 0.001f, 3.57f) : 3.38f;
      battery(cell, amps, floorf(soc)); var_tb_lowest_max_cell = 3.445f; var_tb_highest_current = amps / 2;
      tick(s);
      if (instruction != last) { if (instruction == "Float" && last == "Bulk") stops++; last = instruction; } }
    printf("      runner cell in a full charge by days: %d stop(s) in 3 hours\n", stops);
    check("by days: a cell at the stop voltage ends the try of the day", stops == 1 && !var_rebulk_days_active && var_rebulk_days_tried);
    var_eoc_timestamp = var_all_full_timestamp = 0; rotation(); run(2); rotation();
    check("by days: the same in a new installation, where no full charge is known", !var_rebulk_days_active);
    var_all_full_timestamp = var_eoc_timestamp = my_time.timestamp - 11 * 86400;
    g_ms += 21 * 3600 * 1000u; my_time.timestamp += 21 * 3600; battery(3.30f, -20, 80); run(2);
    check("by days: and it is tried again the next day", var_rebulk_days_active); }
#endif

  return failures;
}
