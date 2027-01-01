# Charge rotation

> [!NOTE]
> This function belongs to the [txubelaxu](https://github.com/txubelaxu/esphome-yambms) fork. It is optional and off by default: `function_charge_rotation: 'yes'` in `substitutions`.

An LFP battery does not need to be full every day, and the hours at the top age it a little more. But without a full charge from time to time the BMSs lose the count of the SoC. YamBMS can take turns by itself, also without Home Assistant:

| Charge | Up to | When |
|---|---|---|
| Normal | 95% (`Auto SoC Limit`), then Float | always |
| Full | 100%, the usual Bulk voltage | `Rebulk Days` (10) after the last time that every BMS was full. If there is no charger that day, it stays pending |
| Top Balance | 100%, `Top Balance Cell Voltage` | when a full charge is done, if the cells are uneven or `Top Balance Days` (365) after the last one |

Uneven means that the cells end a full charge 10 mV above the spread that the [Top Balance](Full_charge_of_every_BMS.md#top-balance) accepts: 20 mV or more with its default. There are at least 30 days from one to the next (`yambms_rotation_uneven_v`, `yambms_rotation_top_balance_min_days`). If it cannot be completed, it is tried again in the next full charge: the full charge itself is done and counted before it starts. One started by hand counts too. With a BMS missing, no Top Balance starts.

A full charge needs the [absorption](Full_charge_of_every_BMS.md#absorption), so that it is not over until every BMS is full: 5 minutes or more. The first time, the rotation sets `Absorption Time` to 30 minutes if it was `0`.

**The first charge of a new installation is a full one**, as no full charge is known yet. The same after erasing the flash of the ESP32.

## Entities

| Entity | Meaning |
|---|---|
| `Charge Rotation` | turn it off and every charge is a full one, as usual. It also turns off `Automatic SoC Limit`, but you can turn that one on again by hand |
| `Charge Mode` | `AUTO`: the rotation decides. `MAN`: it is off, or something asked for by hand is going on (`Full Charge Now`, `Top Balance` or `Force Bulk`). After that it goes back to `AUTO` alone |
| `Charge Rotation Status` | always one of these three: `Normal: up to N%` (N is `Auto SoC Limit`), `Full charge` or `Top Balance` |
| `Full Charge Now` | the next charge is a full one, without waiting for the days. It needs `Rebulk Days` above 0. A change of `Rebulk Days` cancels it |
| `Days To Full Charge` | `0`: the next charge is a full one. Unknown without a clock, or with `Rebulk Days` at 0 |
| `Charge Target SoC` | how far this charge goes |
| `Top Balance Days` | `0`: no automatic Top Balance |
| `Days To Top Balance` | the Top Balance waits for the next full charge after this |

The first time, `Auto SoC Limit` is set to 95% and `Rebulk Days` to 10. After that your changes stay. For another start: `yambms_rotation_soc`, `yambms_rotation_full_days` and `yambms_rotation_top_balance_days`.

The [energy dashboard](../../HomeAssistant_Dashboards/Victron_ESS_2xJK_Energy/) shows the mode in its power flow, and has all these settings in its *Settings* view.

## Good to know

- **YamBMS does not buy energy**, it only tells the inverter how far to charge. If you have an energy manager that buys at cheap hours, make it stop at `Charge Target SoC`. If not, it will go on trying to charge a battery that no longer accepts it.
- Solar energy also stops at the limit: with a battery at 95% it feeds the loads, and the rest is lost if you do not export. Turn off `Charge Rotation` in summer if you would rather store it.
- After the limit, the voltage goes down to Float. With `Automatic Float Voltage` that takes some minutes and the SoC can go a few points higher.
- Between `Rebulk SoC` (85%) and the limit the battery is in Float and takes no charge: it charges again below `Rebulk SoC`.
- `Force Bulk` and a Top Balance started by hand ignore the limit. A charge with `Force Bulk` is a full one, with its absorption.
- `Rebulk SoC` has to be below the limit less its hysteresis (90% with the defaults). If it is not, YamBMS lowers it.
- A full charge that is stopped because a cell goes too high is not tried again until the next day.

## Tested

In simulation only:
- 110 days with the real code, `python3 tests/core_host/run.py`.
- 14 days of 24 hours in the simulator of YamBMS, with simulated batteries and every timer at its real length: `sh tests/simulator/run.sh`. See [tests/simulator](../../tests/simulator/README.md).
