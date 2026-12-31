# Virtual capacity and continuous cycles

> [!NOTE]
> This function belongs to the [txubelaxu](https://github.com/txubelaxu/esphome-yambms) fork, and only to the package `bms_combine_JK_RS485_Modbus_bms_full.yaml`.

On two JK-PB (HW 14A, SW 14.26), a change of the battery capacity set the cycle counters of the BMS to zero.
Its SoC also jumped, from 49% to 71% in one pack and from 51% to 73% in the other, and it is only right again after a full charge.
No other setting changed.
So the capacity of the BMS is no longer an entity that can be changed from Home Assistant. YamBMS has its own one for each BMS:

| Entity | Meaning |
|---|---|
| `battery capacity total setting` | virtual capacity, used by YamBMS. `0`: the one of the BMS. **Nothing is written to the BMS** |
| `capacity set in the BMS` | only to look at it. To change it, use the JK app |

**SoC.** The Ah taken out since the last full charge are the ones counted by the BMS, and they are subtracted from the
virtual capacity. Only the BMS decides that it is at 100%. If both capacities are the same, the SoC is the one of the BMS.

**Cycles.** YamBMS adds up the Ah of the BMS counter. If that counter starts again from zero, the total goes on after 5 minutes.
A change of the virtual capacity does not change the past cycles.

A jump of more than 5 Ah in the counter of the BMS is only counted after three readings in a row that say the same, so one wrong reading adds nothing.

## Real capacity, measured

YamBMS measures the capacity of each BMS and uses it, with no more than a full charge and a deep discharge:

1. **Full:** the BMS says 100% with its highest cell at 3.42 V or more, for 1 minute. The count starts.
2. **Empty:** its lowest cell is down to the `cell soc0 voltage` set in the BMS (plus 0.02 V) for 10 s, without charge and with less than 0.25C, or the BMS itself goes to 0%.
3. The Ah taken out between both are the real capacity. The virtual capacity takes that value and the SoC is 0%.

Charging a bit in between does not matter. The measurement is discarded, and the capacity stays, if:

- YamBMS and the BMS do not count the same Ah (more than 5% of difference),
- there is no data for a minute,
- more than 5 days go by since the full charge,
- the BMS is below 10 °C, or the result is below 60% of the capacity set in the BMS,
- the BMS counter reaches its end: the capacity set in the BMS has to be above the real one,
- the temperature is not known.

The `cell soc0 voltage` is read from the BMS. A single wrong reading is not used: a new value has to stay for a minute, and be below 3.0 V.

**A restart does not stop the measurement.** The count is saved in the ESP32 every 2 Ah, to spare the flash, and the counter
of the BMS gives what went out since then. It is discarded only if both differ by 10 Ah or more.
Tested on 2026-12-30 with a 14 s restart: 60.30 → 60.36 Ah and 49.10 → 49.26 Ah.

Even then the SoC goes to 0% when the battery is empty, and to 100% when the BMS is full. It does not go below 1% until a cell is really empty.

| Entity | Meaning |
|---|---|
| `capacity learning` | on by default: after a measurement YamBMS changes its own capacity, and with it its SoC. Off: the capacity is measured, but the virtual one is not changed |
| `capacity measured` | the last one |
| `discharged since full` | Ah taken out since the last full charge less the Ah charged, counted by the BMS. Unknown, like the next two, when no measurement is going on. After one that got to the end, its values stay until the next full charge |
| `discharged since full YamBMS` | the same, counted by YamBMS. They have to be almost equal |
| `discharged since full gross` | Ah taken out, without subtracting the Ah charged in between |
| `capacity measurement` | what it is doing, or why it was discarded |

YamBMS stops the discharge at that same `cell soc0 voltage`: when the lowest cell gets there, or the average of the pack.
It has to be above the `cell undervoltage protection`, so that the BMS does not have to cut off.

YamBMS never starts a deep discharge by itself. The minimum SoC of the inverter has to allow it.
Tested with a real deep discharge of two JK-PB with 304 Ah cells: 285 and 277 Ah, counted by each BMS.

| Variable of the BMS package | Default | Meaning |
|---|---|---|
| `bms_virtual_capacity` | `0` | initial virtual capacity (Ah) |
| `bms_previous_cycle_ah` | `0` | Ah of the counter before a past reset |
| `bms_previous_cycles` | `0` | cycles before a past reset |
| `bms_capacity_max_days` | `5` | days from the full charge to the empty battery |
| `bms_full_cell_v` | `3.42` | (V) highest cell of a full BMS. For LFP |
| `bms_not_empty_cell_v` | `3.1` | (V) above this a cell is not empty any more. For LFP |

The first three are only used the first time. After that, the ones saved in the ESP32 are used. If its flash is erased, it starts again from them.
