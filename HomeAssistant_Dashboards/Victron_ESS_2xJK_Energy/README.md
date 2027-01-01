# YamBMS + Victron ESS energy dashboard (2× JK-BMS)

A Home Assistant dashboard for a home battery built with **YamBMS** (2× JK-BMS merged) feeding a
**Victron ESS** (MultiPlus-II cluster, Cerbo GX, Lynx Shunt, MPPT), with Spanish **PVPC** hourly prices
and a price-driven charge optimizer.

![Live view, with sample data](live.png)

It is shared as an example: it was built for one specific system, so you will need to adapt entity IDs.

## Views

| View | What it shows |
|---|---|
| **Live** | Battery ring (colour follows the battery: blue = charging from grid, orange = charging from solar, green = discharging), current operating mode headline, KPIs, an animated **power-flow diagram** (grid → MultiPlus units → DC bus ← solar, Lynx, YamBMS, both JK packs; solar share is mixed into the DC-bus dots), AC/DC load-sharing bars, animated JK pack cards with the current of the last 2 minutes, PVPC price chart with plan bands and icons |
| **History** | Power, SOC and price charts, daily/monthly energy, solar and consumption forecasts |
| **Analytics** | Oscilloscope of the last 2 or 15 minutes (current, voltage, cell min/max, cell delta), internal resistance of each pack and whether one of them has changed against the other, how the current is shared between the packs, hourly peaks of the last 7 days, and which cell is the weakest |
| **Savings** | What the battery saves, by energy and in money: now, today, 24 hours, 30 days, per month and in total |
| **Settings** | [Charge rotation](../../documents/README/Charge_rotation.md) of YamBMS (its mode is also in the power flow; both need `function_charge_rotation: 'yes'` in the YamBMS YAML), and optimizer settings (cheap/expensive price ratio, reserve, SOC targets, battery round-trip efficiency, export, resilience mode, taxes) with − / + controls |
| **Devices** | MultiPlus cluster, MPPT, YamBMS, Lynx Shunt, alerts |
| **MultiPlus 0 / 3, JK-BMS 1 / 2** | Per-device sub-views |

### Analytics

![Analytics view, with sample data](analytics.png)

When the resistance of one pack moves against the other, [YamBMS says which](../../documents/README/JK_watch.md#a-bank-that-changes-against-the-others):

<img src="bank_warning.png" width="420" alt="Health, with the warning Check BMS 2: +18% against the other, with sample data">

### Savings

![Savings view, with sample data](savings.png)

## Requirements

Custom cards (HACS):

- [button-card](https://github.com/custom-cards/button-card)
- [apexcharts-card](https://github.com/RomRider/apexcharts-card)
- [Mushroom](https://github.com/piitaya/lovelace-mushroom) (`mushroom-number-card`)
- [vertical-stack-in-card](https://github.com/ofekashery/vertical-stack-in-card)
- [card-mod](https://github.com/thomasloven/lovelace-card-mod) — only for rounded corners
- [mini-graph-card](https://github.com/kalkih/mini-graph-card)
- `horizontal-bidirectional-gauge` — used once in *History*; remove that card if you do not have it

Integrations used by the entities (entity IDs are generic English names; rename them to match yours):

- **YamBMS** (this repository) with 2× JK-BMS — `sensor.yambms_1_*`, `sensor.jk_bms_1_*`, `sensor.jk_bms_2_*`
  (capacity-measurement and *discharged since full* sensors need the `full` JK-PB package of this fork)
- **Victron GX Modbus** — `sensor.gx_*`, `sensor.multiplus_cluster_*`, `number.multiplus_ii_cluster_input_current_limit`, `sensor.lynx_shunt_*`, `sensor.mppt_*`
- **Victron MQTT** — `sensor.victron_*`, `binary_sensor.victron_*`, `number.victron_settings_ess_*`, `select.victron_settings_ess_*`, plus a few MQTT sensors read from the Cerbo (`sensor.cerbo_gx_mqtt_*`)
- **Carlo Gavazzi ET112** grid meter — `sensor.et112_*`
- **PVPC / ESIOS** prices — `sensor.esios_updated_pvpc`
- **Forecast.Solar** (`sensor.energy_production_*_4`) and **Open-Meteo Solar Forecast** (`sensor.open_meteo_*`)

Your own helpers and template sensors (create them, or point the dashboard to yours):

| Entity | Meaning |
|---|---|
| `automation.battery_cost_optimizer` | price-driven charge/discharge optimizer |
| `sensor.optimizer_charge_hours` | planned grid-charge hours, e.g. `3,4,5` |
| `sensor.optimizer_dynamic_soc_target` | dynamic SOC target |
| `binary_sensor.optimizer_charge_active` / `_charge_hour_now` / `_safety_charge` / `_export_allowed` | optimizer state |
| `binary_sensor.pvpc_tomorrow_prices` | tomorrow's prices available |
| `binary_sensor.victron_link_alive` | Victron data link alive |
| `input_number.price_ratio_cheap` / `price_ratio_expensive` | price-ratio thresholds (0 = cheapest hour of the day, 1 = most expensive) |
| `input_number.soc_min_reserve`, `soc_target_cheap`, `export_soc_min_normal` | normal-mode SOC settings |
| `input_number.battery_round_trip_efficiency` | battery round-trip efficiency |
| `input_number.grid_charge_power_peak` / `_valley` | grid charge power per tariff period |
| `input_number.full_charge_interval_days` | days between full charges |
| `input_boolean.resilience_mode`, `input_number.soc_min_resilience`, `soc_max_resilience`, `soc_target_resilience` | resilience (outage-ready) mode |
| `input_boolean.export_allowed` | allow grid export |
| `sensor.house_consumption_*` | house consumption: daily, yesterday, 7-day average, rest of today, worst case |
| `sensor.contracted_power_current_period` | contracted power for the current tariff period |
| `sensor.solar_forecast_deviation_today` | solar forecast deviation today |

The *Analytics* view uses the `battery resistance` of each JK and the `Bank Resistances` of YamBMS, which need `function_connections: 'yes'` and
`sniffer_live_interval: '500ms'` ([optional functions](../../README.md#optional-functions)), and these.
[`yambms_analytics.yaml`](yambms_analytics.yaml) creates them: copy it to the `packages` folder of Home Assistant.

| Entity | Meaning |
|---|---|
| `input_select.scope_span` | span of the oscilloscope, with the options `2 min` and `15 min` |
| `sensor.jk_1_current_share` | % of the total current that goes through JK 1. Attribute `expected`: what it should be given the resistance of each bank, or their capacity (the measured one, or else the one set in the BMS) while that is unknown |
| `sensor.jk_current_share_deviation` | share of JK 1 minus the expected one, in percentage points |
| `sensor.jk_1_weakest_cell`, `sensor.jk_2_weakest_cell` | attributes `min_today`, `max_today`, `min_yesterday`, `max_yesterday`: lists of 16 counters, one per cell, of how often it was the lowest while discharging or the highest while charging |

For the *Savings* view. No package creates them here: they come from the automations of one installation, and without them the view shows *N/A*. The amounts are **without taxes** and the cards multiply them by the tax factor,
except `sensor.savings_today_energy`, which already includes taxes:

| Entity | Meaning |
|---|---|
| `input_number.vat_percent`, `input_number.electricity_tax_percent` | taxes, in % |
| `sensor.tax_factor` | (1 + VAT) × (1 + electricity tax) |
| `input_number.battery_energy_cost` | average cost of the energy stored in the battery, €/kWh |
| `sensor.grid_cost_now`, `sensor.savings_now` | €/h |
| `sensor.savings_today_energy` | saved today, by energy, € |
| `sensor.cost_without_battery_24h`, `sensor.cost_paid_24h`, `sensor.savings_money_24h`, `sensor.savings_money_30d` | € |
| `sensor.savings_money_total`, `sensor.savings_energy_total` | running totals in € (`state_class: total`, so that they have long-term statistics) |

Entities that do not exist simply show *N/A* or "entity not found"; the cards keep working. The numbers at the end of some Victron names (`_227`, `_226`, `_30`, `_2`, `_4`) are the device instances of one installation: yours will differ.

## Installation

1. Install the custom cards above.
2. Create a new dashboard, open **⋮ → Edit dashboard → ⋮ → Raw configuration editor**.
3. Paste the content of `YamBMS_HA_Dashboard_Victron_ESS_2xJK.yaml` and save.
4. The diagram and chips navigate to `/yambms-energy/...`: if your dashboard URL is different,
   search and replace `yambms-energy` with your dashboard's URL path.
5. Search and replace the entity IDs that differ in your installation.

## Notes

- Colours: grid `#4f8fd6`, solar `#f5a623`, battery `#2bb3a3`, discharging `#3fb950`, grid charging `#3b8eea`, critical loads `#7e57c2`.
- The power-flow diagram and pack cards are plain SVG/HTML inside `button-card` custom fields, so they need no extra card.
- Numbers use a decimal point.
