# Technical Manual — COP Monitor (`v3.2.0`)

> 🌐 **[Interactive GitHub Pages Portal & Calculator (EN / NL)](https://evertjob.github.io/ha-cop-monitor/)**

## Table of Contents

1. [Introduction & Overview](#1-introduction--overview)
2. [Architecture & File Structure](#2-architecture--file-structure)
3. [Configuration & Auto-Detection (`config_flow.py`)](#3-configuration--auto-detection-config_flowpy)
4. [Entities, Storage (`Store`), WebSocket API & Services](#4-entities-storage-store-websocket-api--services)
5. [The 4 Lovelace Cards (`frontend/`)](#5-the-4-lovelace-cards-frontend)
6. [Official Formulas & Standards](#6-official-formulas--standards)
7. [Factory Reference Database (`specs.py`)](#7-factory-reference-database-specspy)
8. [Notes, Accuracy & Best Practices](#8-notes-accuracy--best-practices)

---

## 1. Introduction & Overview

**COP Monitor** (`domain: cop_monitor`, `iot_class: calculated`, minimum Home Assistant `2024.11.0`) is a fully *event-driven* integration for measuring, analyzing, and visualizing heat pump efficiency in Home Assistant.

![Dashboard Overview](../assets/dashboard-overview.png)

---

## 2. Architecture & File Structure

| File | Purpose |
|---|---|
| `manifest.json` | Domain `cop_monitor`, version `3.2.0`, `after_dependencies: ["frontend", "http", "recorder"]`. |
| `const.py` | Configuration keys, defaults, `CARD_VERSION = "3.2.0"`, and service constants. |
| `specs.py` | EN 14511 / EN 14825 W35 factory reference curves (Daikin Altherma 3 incl. `EHVX08S23EJ6V` & generic). |
| `calculator.py` | Pure calculation engine (`CopCalculator`) for normalization, $\rho(T)\cdot c_p(T)$, trapezoidal integration, Energy Integral, SEPEMO H2/H3/H4, Carnot/exergy, heat loss `W/K`, degree days, defrost loss, DHW share, spec score, regression, and heating season state. |
| `__init__.py` | `CopMonitorCoordinator`, state listeners, midnight timer (`00:00` local), `Store` persistence, WebSocket API (`get_curve_data`, `get_period_stats`), services (`simulate_sample`, `backfill_history`, `export_report`), and JS card registration. |
| `config_flow.py` | Config Flow + Options Flow with automatic sensor detection (`_suggest_entities`). |
| `sensor.py` | 24 sensor entities (22 core + 24 total with price entity) + `RestoreEntity` recovery across restarts. |
| `binary_sensor.py` | 2 diagnostic problem sensors (*Short-cycling detection* & *Frequent defrost*). |
| `button.py` | 2 reset buttons (*Reset daily counters* & *Reset all SCOP counters*). |
| `services.yaml` | UI definitions for `simulate_sample`, `backfill_history`, and `export_report`. |
| `strings.json` & `translations/*.json` | Full translations in `en`, `nl`, `de`, `fr`, `es`, and `pl`. |
| `frontend/cop-monitor-*.js` | 4 standalone Lovelace cards with visual `<ha-form>` editors and 6-language i18n. |

---

## 3. Configuration & Auto-Detection (`config_flow.py`)

Configured via **Settings → Devices & services → Add integration → COP Monitor** (and editable anytime via **Configure**):

| Key | Required | Default | Description |
|---|---|---|---|
| `name` | Yes | `Warmtepomp` | Device name in Home Assistant |
| `power_entity` | Yes | Auto | Compressor / unit electric power (**SEPEMO H2**, `W` or `kW`) |
| `buh_power_entity` | No | Auto | Backup heater / BUH electric power (**SEPEMO H3**) |
| `aux_pump_power_entity` | No | — | External circulation / buffer pump (**SEPEMO H4**) |
| `thermal_power_entity` | No* | Auto | Direct thermal power / heat yield (`W` or `kW`) |
| `flow_entity` | No* | Auto | Water flow rate (`L/min` or `m³/h`) |
| `supply_temp_entity` | No* | Auto | Leaving / supply water temperature (`°C`) |
| `supply_setpoint_entity` | No | Auto | Target supply temperature for Energy Integral (`°C`) |
| `return_temp_entity` | No* | Auto | Inlet / return water temperature (`°C`) |
| `room_temp_entity` | No | Auto | Room temperature (`°C`) |
| `room_setpoint_entity` | No | Auto | Room target temperature (`°C`) |
| `mode_entity` | No | Auto | Operation mode (`Heating`, `DHW`, `Cooling`, `Off`) |
| `defrost_entity` | No | Auto | Defrost indicator (`sensor` or `binary_sensor`) |
| `silent_mode_entity` | No | Auto | Silent / low-noise mode (`sensor` or `binary_sensor`) |
| `outside_temp_entity` | No | Auto | Outside temperature (`°C`) |
| `price_entity` | No | Auto | Electricity price (`€/kWh`) |
| `reference_model` | No | `daikin_altherma_3_8` | Factory reference curve from `specs.py` |
| `min_power_w` | No | `100` W | Minimum power threshold for active COP |
| `max_cop` | No | `10.0` | Upper bound to filter unrealistic COP spikes |
| `water_temp_compensation` | No | `true` | Automatic $\rho(T)\cdot c_p(T)$ correction for pure water |
| `fluid_heat_capacity` | No | `1.163` | Manual factor in `Wh/(L·K)` (e.g. for glycol) |
| `max_dt_seconds` | No | `600` s | Maximum integration interval between updates |
| `gas_price_per_m3` | No | `1.30` €/m³ | Reference natural gas price for savings |

*\*Required: either `thermal_power_entity`, or all three of `flow_entity` + `supply_temp_entity` + `return_temp_entity`.*

---

## 4. Entities, Storage (`Store`), WebSocket API & Services

### 4.1 Sensors (`sensor.py`)
1. `Live COP` (`{entry_id}_live_cop`) — current COP + diagnostic attributes (`thermal_power_w`, `electric_power_w`, `h2_power_w`, `buh_power_w`, `aux_pump_power_w`, `delta_t_c`, `mode`, `mode_class`, `status_since`, `outside_temp_c`, `room_temp_c`, `carnot_cop`, `exergy_efficiency_pct`, `energy_integral_deg_min`, `last_run_simulated`, `entities`).
2. `Daily COP` (`{entry_id}_daily_cop`)
3. `Daily COP H2 (excl. BUH)` (`{entry_id}_daily_cop_h2`)
4. `Daily Heating COP` (`{entry_id}_daily_heating_cop`)
5. `Daily DHW COP` (`{entry_id}_daily_dhw_cop`)
6. `Monthly COP` (`{entry_id}_monthly_cop`)
7. `Total SCOP` (`{entry_id}_total_scop`)
8. `Heating Season SCOP` (`{entry_id}_season_scop`) — Oct 1 – Apr 30 (H2, H3, kWh, active hours)
9. `Daily Electric Consumption` (`{entry_id}_daily_elec_kwh`, `energy`, `total_increasing`, `kWh`)
10. `Daily Thermal Output` (`{entry_id}_daily_thermal_kwh`, `energy`, `total_increasing`, `kWh`)
11. `BUH Consumption Today` (`{entry_id}_daily_buh_elec_kwh`, `kWh`)
12. `Defrost Consumption Today` (`{entry_id}_daily_defrost_elec_kwh`, `kWh`, attr `defrost_cycles`)
13. `Exergy Efficiency` (`{entry_id}_exergy_efficiency`, `%`, attr `carnot_cop`)
14. `Energy Integral` (`{entry_id}_energy_integral`, `°min`)
15. `Compressor Starts Today` (`{entry_id}_daily_compressor_starts`, attr `avg_run_minutes`)
16. `Average Runtime per Start` (`{entry_id}_avg_run_minutes`, `min`)
17. `Building Heat Loss Coefficient` (`{entry_id}_heat_loss_w_per_k`, `W/K`, attr `estimated_loss_at_minus10_kw`)
18. `Heating Degree Days Today` (`{entry_id}_heating_degree_days`, `Kd`)
19. `Consumption per Degree-Day` (`{entry_id}_kwh_per_degree_day`, `kWh/Kd`)
20. `Defrost Loss` (`{entry_id}_defrost_loss_pct`, `%`, attr `defrost_elec_pct`, `defrost_minutes_today`)
21. `DHW Share Today` (`{entry_id}_dhw_share_pct`, `%`, attr `dhw_thermal_share_pct`)
22. `Spec Performance Score` (`{entry_id}_spec_performance_pct`, `%`, attr `reference_cop`)
23. `Cooling SEER` (`{entry_id}_total_seer`)
24. `Cost per kWh Heat` (`{entry_id}_cost_per_kwh_heat`, `€/kWh` — when `price_entity` is set)
25. `Live Cost per kWh Heat` (`{entry_id}_live_cost_per_kwh_heat`, `€/kWh` — when `price_entity` is set)
26. `Gas Savings Today` (`{entry_id}_daily_gas_saving_eur`, `€` — when `price_entity` is set)

### 4.2 Diagnostic Binary Sensors (`binary_sensor.py`)
- **Short-cycling (`{entry_id}_short_cycling`):** `on` when `starts >= 4` and `avg_run_minutes < 18.0`.
- **Frequent Defrost (`{entry_id}_frequent_defrost`):** `on` when `defrost_cycles >= 3` and (`defrost_loss_pct >= 12%` or average interval `< 50 min`).

### 4.3 Buttons (`button.py`)
- **Reset daily counters** — resets all daily totals to `0`.
- **Reset all SCOP counters** — resets daily, monthly, and total SCOP to `0`.

### 4.4 `Store`, WebSocket API & Services
- `Store(hass, 1, f"cop_monitor_{entry.entry_id}")` persists `1 °C` outside-temperature bins, up to 450 recent scatter points, heating season totals, and heat-loss accumulators.
- **`cop_monitor/get_curve_data`**: returns bins, scatter points, linear regression, bivalence point, reference curve, and season summary.
- **`cop_monitor/get_period_stats`**: queries hourly Recorder Long-Term Statistics for `season`, `30d`, `month`, `year`, or `custom` (`start_date`/`end_date`) and compares against the exact same period 1 year earlier.
- **Services:**
  - `cop_monitor.simulate_sample`: dry-run test without touching real heat pump entities.
  - `cop_monitor.backfill_history`: reconstructs up to `3650` days of hourly Recorder statistics (`mean_type`) into LTS and optionally populates curve bins.
  - `cop_monitor.export_report`: exports heating season summary and `1 °C` bins as `markdown` or `csv` (and optionally saves to `/config/www/`).

---

## 5. The 4 Lovelace Cards (`frontend/`)

All 4 cards auto-register via `add_extra_js_url(hass, f"{url}?v=3.2.0")`, include visual `<ha-form>` editors, and automatically switch between **EN, NL, DE, FR, ES, PL** based on `hass.language`.

1. **`custom:cop-monitor-banner-card`** — Wide status banner (mode, duration, Energy Integral, input/output `W` & `kWh`, Live COP, Today COP, SCOP).
2. **`custom:cop-monitor-card`** — Compact KPI card (color-coded Live COP, power bars, ΔT, exergy/Carnot, H2/Heating/DHW COP, savings, starts/defrost).
3. **`custom:cop-monitor-curve-card`** — Interactive scatter & trend chart (clickable legend, dual auto-scaling Y-axes, active-range zoom, crosshair tooltip, silent mode bar, SCOP H2/H3, and period/YoY comparison).
4. **`custom:cop-monitor-flow-card`** — Smoothly animated SVG schematic (outdoor unit, hydrobox, 3-way valve, floor heating, DHW tank, status chips) with universal entity auto-detection via `Live COP` attributes.

---

## 6. Official Formulas & Standards

*(See also the interactive calculator at https://evertjob.github.io/ha-cop-monitor/#calculator and [README.md](../README.md#formulas--calculations).)*

- **Thermal power:** `Q_W = flow_l_min * 60 * C_eff * (T_supply - T_return)` with temperature-compensated $\rho(T)\cdot c_p(T)$ for pure water.
- **Energy integration:** Bounded trapezoidal rule over $0 < \Delta t \le \text{max\_dt\_seconds}$.
- **SCOP / SEER:** Ratio of cumulative thermal energy to cumulative electric energy (never an unweighted average of instantaneous COPs).
- **Carnot & Exergy:** `COP_Carnot = (T_supply + 273.15) / (T_supply - T_outside)`, `Exergy = (Live_COP / COP_Carnot) * 100%`.
- **Building Heat Loss (`W/K`):** Time-weighted ratio during active heating when `T_room - T_outside >= 3.0 K`.
- **Degree Days (`Kd`):** `max(0, 18.0 - avg_outside_temp_today)`.

---

## 7. Factory Reference Database (`specs.py`)

Includes EN 14511/14825 W35 points (`-10, -7, 2, 7, 12, 15 °C`) with nominal COP and max thermal output (`kW`) for:
- `daikin_altherma_3_4` (4 kW · W35)
- `daikin_altherma_3_6` (6 kW · W35)
- `daikin_altherma_3_8` (8 kW · W35)
- `daikin_ehvx08s23ej6v` (Daikin Altherma 3 R F · `EHVX08S23EJ6V` · 8 kW · W35)
- `daikin_altherma_3_11` (11–14 kW HT · W35)
- `daikin_altherma_3_16` (16 kW HT · W35)
- `generic_w35` (Generic Air-to-Water W35)
- `none` (Disabled)

---

## 8. Notes, Accuracy & Best Practices

1. **Measurement Accuracy:** Using external kWh meters for electricity and ESPAltherma or an external MID Class 2 ultrasonic heat meter for thermal output provides the cleanest SCOP tracking.
2. **Energy Dashboard:** Only add `Daily Electric Consumption` (`kWh`) as an individual device if your main heat pump kWh meter is not already added (to avoid double counting).
