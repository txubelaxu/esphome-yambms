# YamBMS ( Yet another multi-BMS Merging Solution )

[![Badge License: GPLv3](https://img.shields.io/badge/License-GPLv3-brightgreen.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Badge Version](https://img.shields.io/github/v/release/txubelaxu/esphome-yambms?include_prereleases&color=yellow&logo=DocuSign&logoColor=white)](https://github.com/txubelaxu/esphome-yambms/releases/latest)
![GitHub stars](https://img.shields.io/github/stars/Sleeper85/esphome-yambms)
![GitHub forks](https://img.shields.io/github/forks/Sleeper85/esphome-yambms)
![GitHub watchers](https://img.shields.io/github/watchers/Sleeper85/esphome-yambms)
[![Badge Support](https://img.shields.io/badge/Support-YamBMS-FFDD00?logo=buymeacoffee&logoColor=black)](#support)

> [!NOTE]
> This is the fork of [txubelaxu](https://github.com/txubelaxu). The original project is [Sleeper85/esphome-yambms](https://github.com/Sleeper85/esphome-yambms).
> It is YamBMS 1.8.3 with more functions, most of them for **JK-PB** BMSs over RS485. With other BMSs, use the original.
> A problem with a function of this fork? [Open an issue here](https://github.com/txubelaxu/esphome-yambms/issues). With YamBMS itself, in the original.

![Panel of the JK-PB, with simulated data](https://raw.githubusercontent.com/txubelaxu/esphome-jk-bms/v2.6/components/jk_rs485_web/panel.png)

## What this fork adds

### An oscilloscope for your battery, and its internal resistance

<img src="HomeAssistant_Dashboards/Victron_ESS_2xJK_Energy/analytics.png" width="820" alt="Analytics in Home Assistant: oscilloscope, internal resistance, current share and weakest cell, with sample data">

- **[Oscilloscope](HomeAssistant_Dashboards/Victron_ESS_2xJK_Energy/#analytics)** in Home Assistant: current, voltage and cells of the last 2 or 15 minutes, with [fast readings](documents/README/JK_watch.md#short-reads). Every 0.4 s in the ESP32, and up to once per second in Home Assistant. You see what the battery does when the oven or the heat pump starts.
- **[Internal resistance of each bank](documents/README/JK_watch.md#internal-resistance-of-each-bank)**, in mΩ, measured in normal use each time that the current jumps. If it rises over the months at the same temperature, the bank is ageing or a connection is getting loose.
- **[One bank against the others](documents/README/JK_watch.md#a-bank-that-changes-against-the-others)**: a warning when the resistance of one bank moves 15% against the rest. Cold cells do not trigger it.
- **Weakest cell and current share**: which cell is always the first to go down or up, and whether each bank gives its part.

The BMS does not give this resistance. The ESP32 calculates it, and nothing is written to the BMS.

### And also

**Find problems before they stop you**
- [Badly connected cells](packages/bms/bms_connection_check_JK_RS485.yaml): the extra resistance of each connection, measured in normal use.
- [Recorder of incidents](documents/README/JK_watch.md#recorder-of-incidents): the last minute of each BMS, saved in the ESP32 when something happens.
- [Changed settings](documents/README/JK_watch.md#settings): a warning if someone changes a BMS from outside, or if two BMSs are not the same.
- [Countdown](documents/README/JK_watch.md#countdown-to-the-overcurrent-cut-off) to the overcurrent cut-off.

**Charge every battery to the end**
- [Absorption](documents/README/Full_charge_of_every_BMS.md#absorption): the charge waits until every BMS is at 100%, so that their SoC does not drift apart.
- [Top Balance](documents/README/Full_charge_of_every_BMS.md#top-balance): a switch to balance the cells, only when you need it.
- [Cell voltage limits](documents/README/Full_charge_of_every_BMS.md#cell-voltage-limits) in any charge.
- [Charge rotation](documents/README/Charge_rotation.md): 95% in the usual charges, 100% every 10 days and a Top Balance now and then, without doing anything.

**Know what your battery really holds**
- [Real capacity](documents/README/Virtual_capacity.md#real-capacity-measured) of each BMS, measured with a full charge and a deep discharge. Nothing is written to the BMS, so it keeps its cycle counters.

**See it live**
- [Panel in the ESP32](documents/README/JK_watch.md): a page at `http://<address of the ESP32>/jk`, without Home Assistant.
- [Short reads](documents/README/JK_watch.md#short-reads): the current every 0.4 s with two JK-PB, instead of 1.1 s.
- [Dashboards](#dashboards-of-this-fork) for Home Assistant.

### Start

All the examples load the packages of this fork, and the ones for JK over RS485 load its component, [esphome-jk-bms](https://github.com/txubelaxu/esphome-jk-bms). Bluetooth and UART use the one of [syssi](https://github.com/syssi/esphome-jk-bms). They follow `main`. To stay in a version that does not change:

```yaml
packages:
  remote_packages:
    url: https://github.com/txubelaxu/esphome-yambms
    ref: v1.8.3-jk.1
```

What each version brings: [CHANGELOG_fork.md](CHANGELOG_fork.md).

**Two JK-PB and a Victron?** Take [YamBMS_JK-PB_x2_Victron.yaml](YamBMS_JK-PB_x2_Victron.yaml): it is short, has the functions of this fork, and marks with `<--` the lines to look at. For the rest, start from [YamBMS_RP_BMS_JK-PB_RS485_Modbus.yaml](YamBMS_RP_BMS_JK-PB_RS485_Modbus.yaml).

### Optional functions

Each one is a line in `substitutions`, for all the BMSs at once. **Without the line, it is off**: it is not compiled and has no entities. They are for JK-PB over RS485.

```yaml
substitutions:
  function_connections: 'yes'        # internal resistance of each bank, and badly connected cells
  function_watch: 'yes'              # countdown to the overcurrent cut-off, and settings changed elsewhere
  function_incidents: 'yes'          # the last minute, saved when something happens
  function_panel: 'yes'              # page at http://<address of the ESP32>/jk, without password
  function_overcurrent_relief: 'no'  # less discharge before a JK cuts off. The grid has to be able to give the rest
  function_charge_rotation: 'no'     # 95% every day, 100% every 10 days and a Top Balance if the cells need it. See documents/README/Charge_rotation.md
  sniffer_live_interval: '500ms'     # fast readings, for the oscilloscope and the internal resistance. '0s': none
```

They take little: with all of them, two JK-PB and an ESP32-S3, half of the memory is free.

If you already load `bms_watch_JK_RS485.yaml` and the other packages one by one, they go on working. Do not use both ways for the same function.

The real capacity needs `bms_combine_JK_RS485_Modbus_bms_full.yaml`. A complete example, with comments in Spanish: [YamBMS_Etxea_v1.8.2.yaml](YamBMS_Etxea_v1.8.2.yaml). Its values are the ones of one installation, not defaults.

### Tested

| | |
|---|---|
| Every day | two JK-PB2A16S20P (HW 14A, SW 14.26), an ESP32-S3 and Victron MultiPlus-II over CAN |
| New | the internal resistance: tested with 16 hours of real data, and running in one installation since 31 December 2026 |
| Only in simulation | the discharge reduction before an overcurrent cut-off, the [charge rotation](documents/README/Charge_rotation.md) (running in one installation since 31 December 2026, no full cycle yet) and the lower charge voltage when it is too cold or too hot to charge |
| Only tried by hand | the incident recorder: not yet with a real cut-off of the BMS |
| Not tested here | JK-B, other BMSs and other inverters |

> [!WARNING]
> - The panel has no password: whoever is in your network can see it. With `yambms_web_server.yaml` it should use that password, but the two have not been tested together.
> - The password and the setup passcode of the BMS are not sent to Home Assistant. Before `v1.8.2-jk.3` only the `full` package hid them.

### Dashboards of this fork

All the captures have sample data. The files are in [HomeAssistant_Dashboards](HomeAssistant_Dashboards/).

**[The energy of a whole house](HomeAssistant_Dashboards/Victron_ESS_2xJK_Energy/)**: grid, solar, Victron, YamBMS and the two JK, with prices by the hour.

<img src="HomeAssistant_Dashboards/Victron_ESS_2xJK_Energy/live.png" width="620" alt="Energy dashboard, with sample data">

**[Cells, from the worst connection to the best](HomeAssistant_Dashboards/JK_cells_ranking.yaml)**: which nut or busbar to check first.

![Ranking of the cells by extra resistance, with sample data](HomeAssistant_Dashboards/JK_cells_ranking.png)

**[Your JK side by side](HomeAssistant_Dashboards/JK_bms_summary.yaml)**: every cell, with Vmax, Vmin, Rmax and Rmin marked. Rmax and Rmin come from the BMS and belong to the thin balance wires, not to the busbars.

![Summary of two JK-PB, with sample data](HomeAssistant_Dashboards/JK_bms_summary.png)

---

# The original YamBMS

> [!TIP]
> This page contains many links to other README.
> If you don't find answers to your questions, [you'll find all the README in this folder](documents/README).

> [!TIP]
> Not sure which YAML to choose ? ... [YamBMS_Remote_Packages_example.yaml](YamBMS_Remote_Packages_example.yaml)
> is a good basis for creating your custom YAML.
> Examples of `BMS`, `Shunt` and `Balancer` packages can be found in the [examples](examples/single-node/) folder.
> You don't have to import a shunt or balancer but you must import at least `one BMS`.
> You can mix different `BMS` models, the only condition is that the `bms_id` are numbered in order starting from `1` !

> [!IMPORTANT]
> YamBMS only allows data merging from your **parallel-connected BMS units** !
> YamBMS **does not work with serial-connected BMS units** !
> YamBMS is not tied to a particular voltage, you can define the number of cells in series in your battery.

> [!IMPORTANT]  
> The most important thing for proper functioning of YamBMS is that **the voltage of your BMS is well calibrated**.
> YamBMS logic is based on the cell voltages of your `BMS`.

> [!CAUTION]
> **DISCLAIMER:** Working with battery systems involves electrical hazards.
> Please read the [documentation](README.md#contents) and the [setup instructions](documents/README/Hardware_and_schematic_instructions.md)
> before installation and use this project at your own risk.

ESPHome application to `combine` information coming from your `BMS / Balancer / Shunt` and adds a smart layer before transmitting instructions to your inverter on `RS485 or CAN bus` using the protocols `PYLON`, `SMA`, `Victron`, `LuxPower` or `EG4`.

**Note: Pylontech uses 15S/48V and many others uses 16S/51.2V !**

Other battery profiles that utilise the **`PYLON`** protocol with different cell counts may also work, e.g. Alpha Ess Smile, BYD Battery-Box LV Flex Lite.
Select the correct battery profile in the inverter to match your battery pack !

**Sends over CAN / RS485 bus to your inverter :**
  - Battery Voltage
  - Battery Current (+charge, -discharge)
  - [State of Charge (SoC)](documents/README/YamBMS_behavior.md#state-of-charge) **`SoC 100% will be sent to your inverter only when the battery is fully charged`**
  - State of Health (SoH)
  - Requested Charge Voltage
  - Requested Charge Current
  - Requested Discharge Voltage
  - Requested Discharge Current
  - Min Cell V. and Cell ID
  - Max Cell V. and Cell ID
  - Min temperature and sensor ID
  - Max temperature and sensor ID
  - Battery name
  - Alarms & Warnings

Come and discuss it on the [DIY Solar Forum dedicated topic](https://diysolarforum.com/threads/yambms-jk-bms-can-with-new-cut-off-charging-logic-open-source.79325/).

## Contents

1) [Supported devices](documents/README/Supported_devices.md)
2) [Hardware and schematic instructions](documents/README/Hardware_and_schematic_instructions.md)
3) [YamBMS behavior](documents/README/YamBMS_behavior.md)
4) [YamBMS functions](documents/README/YamBMS_functions.md)
5) [YamBMS charging logic](documents/README/Charging_logic.md)
6) [Installation procedure](documents/README/Installation_procedure.md)
7) [Troubleshooting](documents/README/Troubleshooting.md)
8) [Changelog](documents/README/changelog/Changelog.md)
9) [Telemetry](documents/README/Telemetry.md)

## YamBMS ( Yet another multi-BMS Merging Solution )

![Image](images/YamBMS_Overview.png "YamBMS Overview")

## Home Assistant dashboard

Available in the [HomeAssistant_Dashboards](HomeAssistant_Dashboards/) folder.

![Image](images/YamBMS_HA_Dashboard.png "YamBMS HA Dashboard")

## YamBMS Display

> [!TIP]
> Tested with Waveshare ESP32-S3 Touch-LCD 4.3" and 7".

Currently only available for a resolution of **800x480**.

The display can retrieve information in two different ways :

| HA version (recommended) | ESPHome version |
| --- | --- |
| LVGL code executed on a **standalone MCU*** with informations coming from `Home Assistant` (only requires a WiFi connection). This does not overload your **YamBMS MCU***, which already has enough work to do. **Use this YAML =>** [YamBMS_RP_HA_Display.yaml](YamBMS_RP_HA_Display.yaml) | LVGL code executed on the **YamBMS MCU***. In this case, in addition to merging the datas from the `BMS`/`Balancer`/`Shunt` and managing communication with your `inverter`/`charger`, your **YamBMS MCU*** will be overloaded with executing the LVGL display. |

_MCU = an ESP32 / ESP32-S3 / ESP32-P4 / ..._

### YamBMS display

* HA version => [board_options_display_lvgl_package_800x480_blue_navy_ha_yambms.yaml](packages/board/board_options_display_lvgl_package_800x480_blue_navy_ha_yambms.yaml)
* ESPHome version => [board_options_display_lvgl_package_800x480_blue_navy_esphome.yaml](packages/board/board_options_display_lvgl_package_800x480_blue_navy_esphome.yaml)

![Image](images/YamBMS_Display.png "YamBMS Display")

### YamBMS + Overview display

> [!IMPORTANT]
> You will need to provide datas (non-YamBMS sensors) coming from your `inverter` / `charger`.

* HA version => [board_options_display_lvgl_package_800x480_blue_navy_ha_full.yaml](packages/board/board_options_display_lvgl_package_800x480_blue_navy_ha_full.yaml)


![Image](images/YamBMS_Display_Overview.png "YamBMS Display Overview")

## Hardware highlighted

This project works with various `ESP32` variants and also with the `Raspberry Pi Pico (RP2040)`.
Note that merging data from multiple BMS, balancers and shunts is resource-intensive, so I highly recommend a board based on the `ESP32-S3` with `PSRAM`.

| [LilyGo T-Connect](documents/README/Board_LilyGo_T-Connect.md) | [Waveshare RS485-CAN](documents/README/Board_Waveshare_ESP32-S3-RS485-CAN.md) | [M5Stack AtomS3R](documents/README/Board_M5Stack_AtomS3.md) |
| --- | --- | --- |
| - ESP32-S3<br>- 8MB PSRAM<br>- 3x RS485 port<br>- 1x CAN port<br>- 15x GPIOs | - ESP32-S3<br>- 8MB PSRAM<br>- 1x RS485 port<br>- 1x CAN port<br>- 1x SH1.0 connector<br>- 16x GPIOs | - ESP32-S3<br>- 8MB PSRAM<br>- 1x BASE port (**for adding RS485/CAN base**)<br>- 1x UNIT HY2.0 port (**for adding RS485/CAN unit**)<br>- 6x GPIOs |
| <img src="images/MCU_ESP32-S3_LilyGo-T-Connect_1.jpg" width="300"> | <img src="images/MCU_ESP32-S3_WS-RS485-CAN_2.png" width="300"> | <img src="images/MCU_AtomS3R.png" width="300"> |

### Single-node

You install `YamBMS` on a single ESP32 connected to your BMS and your inverter.

* Max 3x BMS BLE
* Max 3x BMS UART
* several RS485 BMS on the same bus

### Multi-node

Each BMS/Shunt/Balancer turns into a `modbus server` with its own address.

> [!IMPORTANT]
> The max number of `UART` BMS/Shunt per ESP32 is `2` (unless you use a UART expander) because you need to keep the last `UART` for the `RS485` network.
> The max number of `BLE` BMS/Shunt/Balancer per ESP32 is `2`, ESP32-S3 / AtomS3 can supervise `3` BLE devices.

YamBMS installs on `node1` as a `modbus client` to collect information from all your BMS.
The `node1` is also connected to your inverter via the `CAN bus`.

The BMS/Shunt are connected to other ESP32 nodes connected on a dedicated RS485 bus for YamBMS. Each BMS/Shunt/Balancer becomes a `modbus server`.

The theoretical limit is `256` modbus server (BMS/Shunt) per `RS485 bus` but in reality this will depend on the capabilities of `node1` (YamBMS) which will have to combine all the BMS/Shunt/Balancer together.

[You can find more information about creating your YAML in this How To.](documents/README/YamBMS_RP_YAML.md)

> [!TIP] 
> If you have a lot of `BMS/Shunt/Balancer` to combine, using an `ESP32-S3` or `AtomS3` for `node1` is recommended.

![Image](images/YamBMS_multi-node_RS485_modbus.png "YamBMS multi-node RS485 modbus")

[@GHswitt](https://github.com/GHswitt) multi-node example :

![Image](images/YamBMS_multi-node_RS485_modbus_example.png "YamBMS multi-node RS485 modbus example")

> [!NOTE]
> Some boards with integrated `RS485 transceiver` have already a 120 Ohm resistor installed, for example the `LilyGo T-CAN485`, `LilyGo T-Connect` and `LilyGo T-Connect Pro`. 
> If these devices are used in the middle, this resistor must be removed!
> Otherwise transmission errors can occur.

## Try YamBMS with the DEMO firmware

You can simply test the application with a `generic ESP32` without compiling and connecting anything on your ESP32.
The DEMO firmware is composed of `3x BMS` and `1x Shunt` (fake) for a `48V LFP` system.

> [!IMPORTANT] 
> `YamBMS_DEMO_ESP32.factory.bin` is intended for a generic ESP32, does not work with ESP32-S3.
> If you want to test `YamBMS DEMO` with another board you need to compile the firmware with the `YamBMS_RP_DEMO.yaml`.

1) Download [YamBMS_DEMO_ESP32.factory.bin](firmware/YamBMS_DEMO_ESP32.factory.bin)
2) Follow the [procedure explained in this document](https://docs.google.com/document/d/12pOpaG4Iyw3DjC_kB1q0jjBeSKJHK2FvXI1swebL2RI/edit?usp=sharing).

If you want to add a `CAN transceiver` on this `DEMO board` here are the GPIOs to connect it to :
```YAML
tx_pin: 23 # to CAN board CTX
rx_pin: 22 # to CAN board CRX (with 4.7K resistor except for SN65HVD230)
```

## Requirements

* [ESPHome 2026.12.0 or higher](https://github.com/esphome/esphome/releases)
* ESP32 MCU (buying a board with ≥8MB flash is advised if you intend to monitor multiple BMS)
* CAN transceiver (only with TJA1050/TJA1051 => 4.7K resistor for 5V to 3V3 level shifing)
* BMS JK, JBD, Seplos (other BMS brands already integrated with ESPhome can be added easily)
* Inverters supporting CAN PYLON/GoodWe/SMA/Victron Low Voltage protocol
* Optional: 48V to 5V DC-DC converter to power the ESP32 from the JK-BMS VBAT pin (URB4805YMD-10WR3 or VRB4805S-6WR3)
* Optional: JK RS485 adaptor and RS485 to TTL 3V3 adaptor (see schematic section)

## References

* Thanks to [@syssi](https://github.com/syssi/) for help and developing many BMS components (JK, JBD, Seplos, Pace, etc.).
* Thanks to [@txubelaxu](https://github.com/txubelaxu/) for help and developing the `JK_RS485` component.
* Thanks to [@shvm](https://github.com/shvmm), [@MrPabloUK](https://github.com/MrPabloUK) and [@GHswitt](https://github.com/GHswitt) for their multiple contributions.
* Thanks to [@Fahmula](https://github.com/Fahmula) for developing the `PYLON RS485` component.
* Thanks to [@uksa007](https://www.patreon.com/Uksa007Codedevelopment) for the development of the first CANBUS code.
* Thanks to all the [contributors](https://github.com/Sleeper85/esphome-yambms/graphs/contributors).

## Support

YamBMS is free and open source, and will stay that way — no paid features,
no supporter-only functions, no locked code.

Hosting, the domain and the tools I use to develop it come to about $300 a year,
out of my own pocket. If YamBMS saved you time or money, a coffee helps cover
the bill. It doesn't buy anything — the project stays exactly the same either way.

[!["Buy Me A Coffee"](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/sleeper85)
[!["PayPal"](https://img.shields.io/badge/PayPal-003087?logo=paypal&logoColor=white)](https://paypal.me/Sleeper85)
