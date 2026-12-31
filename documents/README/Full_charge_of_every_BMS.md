# Full charge of every BMS

> [!NOTE]
> These functions belong to the [txubelaxu](https://github.com/txubelaxu/esphome-yambms) fork. They are not part of the original YamBMS.

Packs in parallel do not finish the charge together. The usual logic looks at the highest cell and at the total
current, so the charge can end while one pack is still charging. That pack does not reset its SoC to 100%, and
the SoC of the packs drifts apart.

There are three functions. All of them can be used on their own.

| Function | When it works | Default in the package |
|---|---|---|
| [Absorption](#absorption) | every usual charge | off (`0` min) |
| [Top Balance](#top-balance) | only when you turn on its switch | off |
| [Cell voltage limits](#cell-voltage-limits) | any charge | off (`0`) |

## Absorption

During the `Cut-Off` phase, the charge does not end until:

1. every BMS has spent the `Absorption Time` with its highest cell at 3.44 V or more and its current at or below `Top Balance Residual Current`, **and**
2. every BMS has reached 100% SoC in this charge.

It waits 60 minutes in the `Cut-Off` phase at most. After that the charge ends as usual, even if a BMS is not at 100%.
With an `Absorption Time` of `0` the function is disabled. If the `EOC timer` is enabled, it can end the charge before.

With the absorption enabled, the balancer of a BMS does not hold the end of the charge any more: the absorption does, with its 60 minutes. Without it, the charge waits for the balancers as before. A long balance is the job of the [Top Balance](#top-balance).

**Rebulk after N days.** With the absorption enabled, the days count from the last charge in which every BMS
reached 100% SoC, and not from the last end of charge. There is one try per day at most, so a BMS that never reaches
100% does not cause an endless charge. A try that is stopped because a cell goes too high is over too: the next one is 20 hours later.

| Entity | Meaning |
|---|---|
| `Absorption Time` | minutes, `0` to `60` |
| `Days Since All BMS Full` | unknown until the first charge in which every BMS reaches 100% |

## Top Balance

A full charge at a higher voltage, to balance the cells or to recover a pack with a large drift. It is not needed in every charge.

Turn on the `Top Balance` switch and allow the charge in your inverter. YamBMS requests `Top Balance Cell Voltage` × number of cells + `Charger Offset V.`, whatever the Bulk voltage is.

The time counts only while every BMS has its highest cell at 3.44 V or more and its current at or below the residual current (peaks shorter than 10 s are accepted).
It is completed when every BMS has reached 100% SoC and one of these comes first:

- `Top Balance Stable Time` with the cell spread of every BMS below 10 mV (`yambms_top_balance_spread_v`, 1 minute average), or below the voltage that starts its balancer if it is higher
- `Top Balance Time` in total

There is no time limit: it goes on while energy goes into the battery, however slowly. It ends without being completed if:

- **the battery is not being charged.** YamBMS looks at the average current of the last half hour or so. Without charge it ends in 1 to 2 hours. With a steady discharge, much sooner. A short load does not matter.
- **it takes more than it can hold:** 1.2 times its capacity, 20% of it after the first BMS is up, or 10% when all of them are.
- **a BMS does not reach 100% SoC** one hour after the `Top Balance Time`.
- a cell reaches `yambms_top_balance_max_cell_v` (3.55 V, always active; it is not the optional `yambms_stop_charge_cell_v` of the table below).

The switch is always off after a restart.

| Entity | Default |
|---|---|
| `Top Balance Cell Voltage` | 3.50 V |
| `Top Balance Time` | 60 min |
| `Top Balance Stable Time` | 5 min |
| `Top Balance Residual Current` | 2 A per BMS (also used by the absorption). Up to 2% of the capacity of a BMS is reasonable |
| `Top Balance Status` | what it is waiting for, or why it ended |

## Cell voltage limits

| Substitution | Meaning |
|---|---|
| `yambms_max_charge_cell_v` | highest voltage per cell that can be set or requested, before `Charger Offset V.` |
| `yambms_stop_charge_cell_v` | a cell at this voltage for 10 s ends the charge (`Float`) |
| `yambms_stop_now_cell_v` | with the stop active, a single reading at this voltage is enough (3.58 V) |

After a stop, YamBMS stays in `Float` and a new Bulk needs one of the usual rebulk rules (voltage, SoC or days). It cannot
start while the highest cell is less than 0.1 V below the stop voltage. A stop is not recorded as a full charge. Keep these values below the OVP of the BMS: they do not replace its protections.

## Settings of the JK-PB

A JK-PB does not reset its SoC to 100% as soon as it reaches a voltage. On two JK-PB (HW 14A, SW 14.26) it needs all of this:

1. The pack reaches `cell request charge voltage` (RCV) × number of cells.
2. `cell request charge voltage time` passes. With 0.1 h, both packs did the reset after 6.0 minutes.
3. At the end, the pack is still above `cell soc100 voltage` × number of cells.

| JK setting | Value | Why |
|---|---|---|
| `cell request charge voltage` | 3.45 V | 55.2 V with 16 cells |
| `cell soc100 voltage` | 3.445 V | some margin below the RCV |
| `cell overvoltage protection recovery` | 3.444 V | it has to be below `cell soc100 voltage` |
| `cell request charge voltage time` | 0.2 h | well below the `Absorption Time` |
| `cell balancing starting voltage` | 3.45 V | target voltage / number of cells |
| Charging: low temperature / recovery | 2 / 5 °C | LFP cells must not be charged below 0 °C |
| Over temperature / recovery | 50 / 45 °C | check the limits of your cells |

The voltages, the timer rule and the temperatures come from [Off-Grid Garage](https://www.youtube.com/@OffGridGarageAustralia):
[reset to 100%](https://www.youtube.com/watch?v=zQwSJL1WDhI), [JK inverter BMS settings](https://www.youtube.com/watch?v=eZX7CkEEq_8),
[balancing start voltage](https://www.youtube.com/watch?v=Exg6nqsRvlw).

> [!WARNING]
> With `Broadcasting BMS settings to all BMS` on, a change in one BMS is written to all of them. Turn it off before you
> change a setting that is different in each pack, such as the OVP. Older versions of the JK component also copy the battery capacity.

`Charger Offset V.` compensates the difference between the voltage that the charger measures and the one that the BMS measures.
If a pack stays a few hundredths of a volt below the RCV, its timer does not start.

## Tested

The logic has host tests (`python3 tests/core_host/run.py`). On real packs:

- **Top Balance:** one run on 2026-12-26 at 56.0 V, with an earlier version. Both packs reached 100% and ended with 1 to 4 mV between cells.
- **Absorption**, and the present rules to end the Top Balance: installed, but without a real full charge yet.

## Low voltage under a large load

A large load pulls the voltage of the cells down, also with a full battery. By default YamBMS asks for a new charge as soon as the highest cell is at the rebulk voltage. With `yambms_rebulk_v_max_crate` (for example `'0.05'`, 5 A for every 100 Ah) that voltage only counts:

- after `yambms_rebulk_v_minutes` (5) in a row with a discharge current below that limit, or
- at once, with any current, when the highest cell is 50 mV lower still.

The rebulk SoC and the rebulk days do not change.

## Temperature limits

Set `yambms_charging_rate_table` and `yambms_discharging_rate_table` so that the current is 0 before the BMS reaches its own temperature limits: the BMS should only be the last protection.

On some JK-PB the temperature sensor 3 repeats the value of the MOSFETs. If yours does, set `bms_temperature_sensor_3_is_mos: 'true'`, and it will not count as a battery temperature. Compare both sensors for a day before you do it.
