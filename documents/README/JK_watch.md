# Watch of the JK-PB: fast current, cut-off countdown and settings

> [!NOTE]
> These functions belong to the [txubelaxu](https://github.com/txubelaxu/esphome-yambms) fork and need its component [esphome-jk-bms](https://github.com/txubelaxu/esphome-jk-bms). They only work with JK-PB over RS485 and the ESP as MASTER (mode 2).

## Short reads

`sniffer_live_interval: '500ms'` in the vars of `bms_combine_JK_RS485_Modbus_sniffer.yaml` reads the current, voltage, SoC and alarms of each BMS between the complete answers. On two JK-PB (HW 14A, SW 14.26) they arrive every 0.4 s instead of 1.1 s. It is disabled by default. Nothing is written to the BMS.

Home Assistant gets more data too: keep an eye on the size of its database.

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
> - Tested in simulation, not yet with a real overcurrent.

## Settings

| Entity | Meaning |
|---|---|
| `settings changed` | `OK`, or the settings changed outside of YamBMS and Home Assistant, such as `max discharging current 75 A (was 90 A)` |
| `settings different` | `OK`, or the settings that are not the same as in the first BMS, except the capacity |
| `accept the settings` | button: the present ones are right |

The settings are saved in the ESP the first time they are read. A value counts once it is read twice in a row. The charge and float times are only read every 5 minutes.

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
      # ... and once, after YamBMS:
      - path: 'packages/yambms/yambms_overcurrent_relief_JK_RS485.yaml'
```
