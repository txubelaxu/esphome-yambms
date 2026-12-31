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
| **Settings** | Optimizer settings (cheap/expensive price ratio, reserve, SOC targets, battery round-trip efficiency, export, resilience mode) with − / + controls |
| **Devices** | MultiPlus cluster, MPPT, YamBMS, Lynx Shunt, alerts |
| **MultiPlus 0 / 3, JK-BMS 1 / 2** | Per-device sub-views |

## Requirements

Custom cards (HACS):

- [button-card](https://github.com/custom-cards/button-card)
- [apexcharts-card](https://github.com/RomRider/apexcharts-card)
- [Mushroom](https://github.com/piitaya/lovelace-mushroom) (`mushroom-number-card`)
- [vertical-stack-in-card](https://github.com/ofekashery/vertical-stack-in-card)
- [mini-graph-card](https://github.com/kalkih/mini-graph-card)
- `horizontal-bidirectional-gauge` — used once in *Devices*; remove that card if you do not have it

Integrations used by the entities (entity IDs are generic English names; rename them to match yours):

- **YamBMS** (this repository) with 2× JK-BMS — `sensor.yambms_1_*`, `sensor.jk_bms_1_*`, `sensor.jk_bms_2_*`
  (capacity-measurement and *discharged since full* sensors need YamBMS 1.8.2+)
- **Victron GX Modbus** — `sensor.gx_*`, `sensor.multiplus_cluster_*`, `number.multiplus_ii_cluster_input_current_limit`, `sensor.lynx_shunt_*`, `sensor.mppt_*`
- **Victron MQTT** — `sensor.victron_*`, `number.victron_settings_ess_*`, `select.victron_settings_ess_*`, plus a few MQTT sensors read from the Cerbo (`sensor.cerbo_gx_mqtt_*`)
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

Entities that do not exist simply show *N/A* or "entity not found"; the cards keep working.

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
- Numbers are formatted with a decimal comma; change `.replace('.', ',')` in the templates if you prefer a dot.
