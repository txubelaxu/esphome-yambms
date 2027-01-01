# Watch of the JK-PB: fast current, cut-off countdown, settings, incidents and panel

> [!NOTE]
> **All of them are optional and off by default.** Turn them on with a line each in `substitutions`: see [Optional functions](../../README.md#optional-functions).
>
> These functions belong to the [txubelaxu](https://github.com/txubelaxu/esphome-yambms) fork and need its component [esphome-jk-bms](https://github.com/txubelaxu/esphome-jk-bms). They only work with JK-PB over RS485 and the ESP as MASTER (mode 2).

## Short reads

`sniffer_live_interval: '500ms'` in `substitutions` reads the current, voltage, SoC and alarms of each BMS between the complete answers. On two JK-PB (HW 14A, SW 14.26) they arrive every 0.4 s instead of 1.1 s. It is disabled by default. Nothing is written to the BMS.

YamBMS uses every reading for its calculations. Home Assistant gets fewer, so that its server and its database do not suffer. With `bms_combine_JK_RS485_Modbus_bms_full.yaml`:

| Values of each BMS | Sent to Home Assistant |
|---|---|
| `battery current`, `battery voltage`, `battery power` | once per second at most, or at once after a jump of 5 A, 0.2 V or 250 W |
| `cell voltage min cell number`, `cell voltage max cell number` | every 5 s at most |

To change it, add these vars to that package, in ms. With `'0'` every new value is sent:

```yaml
          bms_ha_interval: '0'               # current, voltage and power, 1000 by default
          bms_ha_cell_number_interval: '0'   # numbers of the cells, 5000 by default
```

`packages/yambms/yambms_ha_limit.yaml` is optional and does the same with `Min Voltage Cell` and `Max Voltage Cell` of YamBMS. Load it once, after `yambms.yaml`. The inverter still gets every value.

> [!TIP]
> Avoid a `history_stats` sensor per cell on the numbers of the cells: each one searches the history again every time that the number changes. 64 of them were enough to saturate a Home Assistant server.

## Internal resistance of each bank

`function_connections: 'yes'` and `sniffer_live_interval: '500ms'` in `substitutions` give a `battery resistance` sensor for each BMS, in mΩ: how much the voltage of the bank changes per ampere when its current jumps by 8 A or more. It is the median of the last 40 jumps, it needs 5 to give the first value, and until then it is unknown: that takes some hours of normal use, and the [panel of the ESP32](#panel-in-the-esp32) shows how many there are (`R 3/5`). It is saved in the ESP32.

- One number says little: it includes cells, busbars and nuts, and changes with the temperature. Compare it with itself over the months, and one bank with the other.
- With parallel banks, the one with less resistance gives more current.
- Without the fast readings it stays unknown: with one reading every few seconds, the jump and the slower change of the voltage cannot be told apart.

### A bank that changes against the others

With two banks or more, the same line also gives `Bank Resistances` and `Bank Resistance Change`, in the YamBMS device. The banks of a battery are at the same temperature and SoC, so what one has against the others stays the same through the year. When it moves, a connection or a cell of one of them has changed.

- `Bank Resistances` says `Measuring` until every bank has a value, and `Learning` until every bank has its 40 jumps, about a day. Then the reference is taken once, and saved.
- From then on it says `OK`, or `Check BMS 2: +18% against the others` when a bank has moved 15% or more (`yambms_bank_resistance_change`). `Bank Resistance Change` has that number, to follow it in Home Assistant. The number after `BMS` is its RS485 address.
- With two banks it cannot be known which of them has changed: the one named is the one that is now higher. With three or more, the one that changed stands out.
- After repairing a connection or changing a cell, press `Bank Resistances: New Reference`.
- Running in one installation since 1 January 2027, where it is still learning. The warning itself is only tested in simulation.

The [Analytics view](../../HomeAssistant_Dashboards/Victron_ESS_2xJK_Energy/#analytics) of the Energy dashboard shows it under the resistance of each bank. This is how a warning looks, with sample data:

<img src="../../HomeAssistant_Dashboards/Victron_ESS_2xJK_Energy/bank_warning.png" width="420" alt="Health in Home Assistant: the resistance of two banks, the warning Check BMS 2: +18% against the other, and 90 days of both resistances, with sample data">

## Countdown to the overcurrent cut-off

A JK cuts off when its current stays over the limit for a time, for example 90 A for 30 s. With `function_watch: 'yes'` each BMS has:

| Entity | Meaning |
|---|---|
| `overcurrent time left` | seconds left until it cuts off, or the whole delay when the current is right |
| `overcurrent warning` | on once a third of the delay has passed |

The limit and the delay are the ones set in the BMS. It is an estimate on the safe side, because JK does not document how it counts.

With `function_overcurrent_relief: 'yes'`, YamBMS also asks the inverter for less discharge when a BMS has been over its limit for 5 s: enough to bring it to 85 % of the limit. A minute after the last time, the discharge is given back at 1 A per second.

> [!WARNING]
> - It only helps if something else can supply the rest, such as the grid. In a power cut only the warning is left.
> - The grid then supplies more power: check the input current limit of the inverter.
> - Tested in simulation, not yet with a real overcurrent. What it relies on has been seen in a real peak: the inverter went down to the discharge limit in about 7 s and the grid supplied the rest.

## Settings

| Entity | Meaning |
|---|---|
| `settings changed` | `OK`, or the settings changed outside of YamBMS and Home Assistant, such as `max discharging current 75 A (was 90 A)` |
| `settings different` | `OK`, or the settings that are not the same as in the first BMS, except the capacity |
| `accept the settings` | button: the present ones are right |

The settings are saved in the ESP the first time they are read. A value counts once it is read twice in a row. The charge and float times are only read every 5 minutes.

## Recorder of incidents

Like the black box of a plane. With `function_incidents: 'yes'` the ESP32 keeps the last minute of each BMS, and saves it when there is a new alarm, charge or discharge goes off, a BMS stops answering or an overcurrent lasts too long. The last 3 of each BMS survive a restart. `last incident` says what happened, and a button writes every reading in the log. [Details](https://github.com/txubelaxu/esphome-jk-bms/blob/main/components/jk_rs485_bms/README.md#recorder-of-incidents)

Tried with incidents asked for by hand, not yet with a real cut-off.

## Panel in the ESP32

With `function_panel: 'yes'`, `http://<address of the ESP32>/jk` shows all the JK-PB live: every cell with its extra resistance, charts, the countdown and the recorded incidents. It is read only and needs neither Home Assistant nor Internet. [Details](https://github.com/txubelaxu/esphome-jk-bms/blob/main/components/jk_rs485_web/README.md)

> [!WARNING]
> It has no password of its own: whoever is in your network can see it. With `yambms_web_server.yaml` it should use its password: not tested together yet.

## How to load it

In `substitutions` of your configuration, one line for each function that you want. Without the line, it is off:

```yaml
substitutions:
  function_connections: 'yes'
  function_watch: 'yes'
  function_incidents: 'yes'
  function_panel: 'yes'
  function_overcurrent_relief: 'yes'
  sniffer_live_interval: '500ms'
```

The packages of the BMSs, the bus and YamBMS read them, nothing else has to be added. To change the name of an entity, add its var (they are in `bms_watch_JK_RS485.yaml` and the others) to the package of each BMS, `bms_combine_JK_RS485_Modbus_bms_*.yaml`.
