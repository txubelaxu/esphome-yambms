# Watch of the JK-PB: fast current, cut-off countdown, settings, incidents and panel

> [!NOTE]
> These functions belong to the [txubelaxu](https://github.com/txubelaxu/esphome-yambms) fork and need its component [esphome-jk-bms](https://github.com/txubelaxu/esphome-jk-bms). They only work with JK-PB over RS485 and the ESP as MASTER (mode 2).

## Short reads

`sniffer_live_interval: '500ms'` in the vars of `bms_combine_JK_RS485_Modbus_sniffer.yaml` reads the current, voltage, SoC and alarms of each BMS between the complete answers. On two JK-PB (HW 14A, SW 14.26) they arrive every 0.4 s instead of 1.1 s. It is disabled by default. Nothing is written to the BMS.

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

## Countdown to the overcurrent cut-off

A JK cuts off when its current stays over the limit for a time, for example 90 A for 30 s. With `bms_watch_JK_RS485.yaml` each BMS has:

| Entity | Meaning |
|---|---|
| `overcurrent time left` | seconds left until it cuts off, or the whole delay when the current is right |
| `overcurrent warning` | on once a third of the delay has passed |

The limit and the delay are the ones set in the BMS. It is an estimate on the safe side, because JK does not document how it counts.

With `yambms_overcurrent_relief_JK_RS485.yaml`, YamBMS also asks the inverter for less discharge when a BMS has been over its limit for 5 s: enough to bring it to 85 % of the limit. A minute after the last time, the discharge is given back at 1 A per second.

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

Like the black box of a plane. With `bms_incidents_JK_RS485.yaml` the ESP32 keeps the last minute of each BMS, and saves it when there is a new alarm, charge or discharge goes off, a BMS stops answering or an overcurrent lasts too long. The last 3 of each BMS survive a restart. `last incident` says what happened, and a button writes every reading in the log. [Details](https://github.com/txubelaxu/esphome-jk-bms/blob/main/components/jk_rs485_bms/README.md#recorder-of-incidents)

Tried with incidents asked for by hand, not yet with a real cut-off.

## Panel in the ESP32

With `yambms_panel_JK_RS485.yaml`, `http://<address of the ESP32>/jk` shows all the JK-PB live: every cell with its extra resistance, charts, the countdown and the recorded incidents. It is read only and needs neither Home Assistant nor Internet. [Details](https://github.com/txubelaxu/esphome-jk-bms/blob/main/components/jk_rs485_web/README.md)

> [!WARNING]
> It has no password of its own: whoever is in your network can see it. With `yambms_web_server.yaml` it uses its password.

## How to load it

```yaml
      - path: 'packages/bms/bms_combine_JK_RS485_Modbus_sniffer.yaml'
        vars:
          sniffer_uart_id: 'uart_esp_1'
          sniffer_live_interval: '500ms'
      # ... the BMSs, and for each one:
      - path: 'packages/bms/bms_watch_JK_RS485.yaml'
        vars:
          bms_id: '1'
      - path: 'packages/bms/bms_incidents_JK_RS485.yaml'
        vars:
          bms_id: '1'
      # ... and once, after YamBMS:
      - path: 'packages/yambms/yambms_panel_JK_RS485.yaml'
      - path: 'packages/yambms/yambms_overcurrent_relief_JK_RS485.yaml'
```
