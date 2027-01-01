# What has changed in this fork

Newest first. The changes of YamBMS itself are in [its changelog](documents/README/changelog/Changelog.md).

## Not released yet

- [Energy dashboard](HomeAssistant_Dashboards/Victron_ESS_2xJK_Energy/#analytics): the *Analytics* view says whether one bank has changed against the other, under the resistance of each one. With a [picture of the warning](documents/README/JK_watch.md#a-bank-that-changes-against-the-others), made with sample data.

## v1.8.3-jk.1

With the components of [esphome-jk-bms v2.7](https://github.com/txubelaxu/esphome-jk-bms/releases/tag/v2.7), the same as before.

**New**
- **[A bank that changes against the others](documents/README/JK_watch.md#a-bank-that-changes-against-the-others)**: with the internal resistance of two banks or more (`function_connections`), YamBMS says when one of them moves 15% against the rest since the reference. Cold cells do not trigger it. Only tested in simulation.
- **[The simulator, without the wait](tests/simulator/README.md)**: the simulator of YamBMS takes two hours because it runs in real time. With a clock that does not wait, the same two hours take two seconds, and the charge rotation is now tested through 14 days of 24 hours in two minutes. A run can be repeated exactly, or repeated with another seed. It runs in the tests of GitHub on every change. Only Linux.

**From YamBMS**
- Up to date with [YamBMS 1.8.3](documents/README/changelog/Changelog.md), as it is in its `main` branch since 31 December 2026 (it has no release there yet): the EG4 protocol on CAN, Pylontech over RS232, the LilyGo T-2CAN board and Ethernet with a W5500, a JK-PB read with `modbus_controller`, and a [simulator](documents/README/dev/Simulator.md) that runs YamBMS on a computer.
- A JK-B is now the same package as a JK-PB with `bms_jk_model: 'B'`, in the `minimal` and `standard` levels. **If you have a JK-B:** `bms_combine_JK_RS485_Modbus_JK-B_standard.yaml` no longer exists; use `bms_combine_JK_RS485_Modbus_bms_standard.yaml` with that line. The entities keep their names.
- Different from YamBMS: the `full` level is for JK-PB only here, as it has the functions of this fork. And the error bits of a JK over RS485 are still read from the component, with its 32 bits, not from a text.

**Repository**
- Issues are open, with a form. `ETXEA_UPGRADE_1.8.2.md` and `YamBMS_Etxea_CANDIDATE_v1.7.1.yaml`, of an installation with YamBMS 1.7, are no longer here: they loaded a branch of August 2026.

**Tested or not**
- In one installation since 1 January 2027: two JK-PB2A16S20P (HW 14A, SW 14.26), an ESP32-S3 and a Victron over CAN. It started as it was before, with the same entities and the internal resistances kept. It had been running for less than an hour when this was published.
- Nothing else of what comes from YamBMS 1.8.3 has been tested here on hardware: EG4, Pylontech over RS232, the new board, Ethernet with a W5500, a JK-B, or a JK-PB with `modbus_controller`.
- A bank that changes against the others: in that installation it says `Learning`, as each bank needs 40 jumps. Its warning is only tested in simulation.
- The simulator tests run on Linux and in the tests of GitHub. The same program in real time and with the fast clock gives the same result in every check of the simulator.
- Charge rotation: on 1 January 2027, after this was published, a charge from the grid reached 95% in that installation. YamBMS went to Float, lowered the charge voltage to the Float one in 16 minutes, and the SoC stayed at 95% for the hour and a half that it was followed. There was little sun (under 350 W): a stop with the solar chargers pushing has not been seen there. In the simulator it is, through 14 days.
- Every board, example and server node is validated with ESPHome 2026.12. Not valid: the CrowPanel P4 board, which was not before either.

## v1.8.2-jk.3

With the components of [esphome-jk-bms v2.7](https://github.com/txubelaxu/esphome-jk-bms/releases/tag/v2.7).

**New**
- **[Internal resistance of each bank](documents/README/JK_watch.md#internal-resistance-of-each-bank)**, in mΩ, measured by the ESP32 in normal use.
- **[Optional functions](README.md#optional-functions)** with one line each in `substitutions`, for all the BMSs at once. Without the line, they are off. The packages that did it one by one still work.
- **[Charge rotation](documents/README/Charge_rotation.md)**, optional: 95% in the usual charges, 100% every 10 days and a Top Balance when the cells are uneven, or once a year.
- **[YamBMS_JK-PB_x2_Victron.yaml](YamBMS_JK-PB_x2_Victron.yaml)**: a short configuration for two JK-PB and a Victron, with `<--` in the lines to look at.
- **[Energy dashboard](HomeAssistant_Dashboards/Victron_ESS_2xJK_Energy/)** for Home Assistant, with new views: *Analytics* (oscilloscope, internal resistance, current share and weakest cell) and *Savings*. It also has the taxes of the electricity bill.
- Two more dashboards: the [cells from the worst connection to the best](HomeAssistant_Dashboards/JK_cells_ranking.yaml), and [the BMSs side by side](HomeAssistant_Dashboards/JK_bms_summary.yaml).

**Fixed**
- **Modbus server nodes did not compile in `v1.8.2-jk.1` and `v1.8.2-jk.2`.** If you use one, update.
- **[Absorption](documents/README/Full_charge_of_every_BMS.md#absorption): its limit of 60 minutes did not count in a charge started by `Rebulk Days`.** With a BMS that did not reach 100%, that charge did not end. And if a cell reached the stop voltage in such a charge, it started again and again. Now it is one try per day.
- With the absorption, the balancer of a BMS does not hold the end of the charge. A JK that balances for hours kept the battery at the Bulk voltage.
- The Top Balance voltage is only used while every BMS is seen.
- [Virtual capacity](documents/README/Virtual_capacity.md): one wrong reading of the BMS cannot empty the battery for YamBMS, add cycles or end a measurement. A BMS that goes to 0% by itself is measured also when its cell is higher again. The Ah since full are not shown when they are not known.
- When it is too cold or too hot to charge, the charge voltage goes down too. Venus OS does not always obey a charge limit of 0 A alone.
- The contactor and short circuit alarms reach the inverters that only read `0x359` or PYLON RS485, and there are no false alarms from a BMS without data. Both come from YamBMS.
- No package for JK over RS485 sends the password or the setup passcode of the BMS to Home Assistant. If you had those two sensors, they stay as unavailable: delete them.

**From YamBMS**
- Up to date with [YamBMS 1.8.2](documents/README/changelog/Changelog.md) as released on 31 December 2026. Its last two changes: [Fake Equalizing](documents/README/changelog/Changelog_Fake_Equalizing.md) follows the balancing rule of the BMS (it could hold the end of the charge), and the Auto CCL has an optional limit on how fast it rises after a cut (`auto_ccl_max_increase_rate`, off by default). A JK over RS485 gives its real balancing state, so the first one does not change it.

**Different from before, without changing your configuration**
- With the `full` package, Home Assistant gets fewer values from each JK-PB: current, voltage and power once per second at most, except big jumps, and the numbers of the cells every 5 s. YamBMS and the inverter still use every reading. [How to change it](documents/README/JK_watch.md#short-reads).
- A BMS that is on the bus but not in the YAML is asked every 30 s, not all the time.
- All the examples load the packages of this fork.

**Tested or not**
- In one installation: two JK-PB2A16S20P (HW 14A, SW 14.26), an ESP32-S3 and a Victron over CAN.
- Every board, example and server node is validated with ESPHome 2026.12. Not valid: the CrowPanel P4 board, which was not before either.
- Internal resistance: one bank gave its first value, 10.0 mΩ, after some hours, and kept it over a restart. The other one had 4 of the 5 jumps it needs when this was published.
- Charge rotation: running in that installation since 31 December 2026, in its normal mode. A charge stopped by it at 95% has not been seen there yet: its stops, the charge to 100% and the Top Balance are only tested in simulation.
- Only in simulation too: the lower voltage when it is too cold or too hot, and the discharge reduction before a cut-off.

## v1.8.2-jk.2

- A live [panel](documents/README/JK_watch.md#panel-in-the-esp32) in the ESP32, and a [recorder of incidents](documents/README/JK_watch.md#recorder-of-incidents). [Release](https://github.com/txubelaxu/esphome-yambms/releases/tag/v1.8.2-jk.2)

## v1.8.2-jk.1

- The first version of this fork. [Release](https://github.com/txubelaxu/esphome-yambms/releases/tag/v1.8.2-jk.1)
