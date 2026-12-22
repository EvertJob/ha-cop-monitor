---
title: "[IDEA] Thermal Battery & COP-Weighted Dynamic Price Optimizer (EPEX + PV + Easee)"
labels: ["idea", "home-assistant", "heatpump", "energy", "architecture"]
status: "Concept / Backlog"
complexity: "High"
priority: "High"
---

# 💡 [IDEA] Thermal Battery & COP-Weighted Dynamic Price Optimizer (EPEX + PV + Easee)

## 1. Summary & Objective
A heat pump with underfloor heating and a domestic hot water (DHW) tank acts as a natural **thermal battery**. Naive dynamic-tariff automations schedule solely on the lowest **electricity price (€/kWh)**, causing the heat pump to run at night when outside temperatures and COP are lowest — often resulting in a higher cost per delivered kWh of heat.

**Objective:** Optimize both **space heating** (via a gentle `±1.5 to 2.0 °C` heating-curve offset) and **DHW heating** based on the **lowest expected heat price**:

```math
\text{HeatPrice}(t) = \frac{\text{ElectricityPrice}(t)}{\widehat{\text{COP}}(T_{\text{outside}}(t), T_{\text{supply}})}
```

This bridges expensive peak hours (17:00–21:00), utilizes PV surplus without causing the **3-phase Easee EV charger (with Equalizer)** and the heat pump to "hunt" against each other, and protects compressor longevity. All actuation goes through the **single central write layer**:

```text
effective_offset = clamp(base_autotuner_offset + price_optimizer_offset, min=-3.5, max=+3.5)
```

---

## 2. Architecture & Workflow

```mermaid
flowchart TD
    A["EPEX Day-Ahead Prices<br/>(Nordpool / ENTSO-E / Tibber)"] --> D["Price Optimizer Engine<br/>(Shadow / Active)"]
    B["Weather Forecast T_outside(t)<br/>+ Solar Irradiance + Wind"] --> D
    C["COP Monitor v3.2.0<br/>(1°C COP bins, W/K, kWh/Kd, EI)"] --> D
    E["Easee + Equalizer (3-phase)<br/>& PV Surplus / P1 Headroom"] --> D

    D -->|"HeatPrice(t) = Price(t) / COP_hat(t)"| F{"Priority & State Machine"}
    F -->|"Cheap / PV >= 1.8 kW"| G["BOOST: price_optimizer_offset = +1.5..+2.0 °C<br/>(or DHW if EV margin OK)"]
    F -->|"Normal"| H["NOMINAL: price_optimizer_offset = 0.0 °C"]
    F -->|"Expensive Peak & T_room > T_min"| I["COAST: price_optimizer_offset = -1.5..-2.0 °C<br/>/ Defer DHW"]

    G --> J["Central Write Layer & Guards<br/>clamp(base + price, -3.5, +3.5)<br/>Min 30m hold · 20m lockout · T_room guard"]
    H --> J
    I --> J
    J --> K["Daikin Altherma 3 R F<br/>(EHVX08S23EJ6V)"]
```

---

## 3. Technical & Functional Design (The 10 Facets)

### 3.1 Thermodynamics & Hardware Safety
- **Hardware safety always beats price:** Defrost (`sensor.defrost_operation`), legionella run, freeze protection (`sensor.vries_beveiliging`), and `T_room < T_min` immediately override or pause any `COAST` or deferral action.
- **Compressor longevity (anti-short-cycling):** Every mode transition (`BOOST` ↔ `NOMINAL` ↔ `COAST`) enforces a minimum hold time of **30 minutes** and a minimum compressor runtime of **20 minutes** (monitored alongside `binary_sensor.warmtepomp_pendel_detectie`).
- **Heating-curve offset instead of room setpoint:** Due to the high thermal inertia of underfloor heating (3–6 hours), the optimizer actuates primarily via a gentle **heating-curve offset (`±1.5 to 2.0 °C`)**, resulting in smooth modulation without floor overshoot.
- **COP penalty awareness:** A `+2.0 °C` boost slightly reduces COP (~4–5%). Because $\widehat{\text{COP}}(T_{\text{outside}}(t), T_{\text{supply}})$ is in the denominator, boosting only triggers when the price spread exceeds the efficiency loss.

### 3.2 Energy & Financial Management
- **3-Phase Load Balancing (Easee + Equalizer):** The Easee Equalizer enforces main-breaker protection per phase in hardware via P1/HAN. To prevent HA and the Equalizer from fighting ("hunting"), a strict power hierarchy applies:
  1. **Comfort & freeze protection** (`T_room < T_min`)
  2. **Urgent DHW** (`T_tank < T_dhw_min`, e.g. `< 36 °C`)
  3. **PV surplus arbitration (`< 4.1 kW` vs. `≥ 4.1 kW`):** A 3-phase Easee charger requires at least `6 A` per phase (`~4.1 kW`, configurable via `input_number` for 1/3-phase switching). Below `4.1 kW`, surplus PV (from `1.8 kW` 5-min avg export) flows **without contention** to DHW or a heating boost. Above `4.1 kW`, the EV takes priority (unless `DHW priority` is enabled).
- **Expected gain:** 10–20% lower electricity cost for heating & DHW by avoiding peak hours (`17:00–21:00`) and minimizing feed-in penalties.

### 3.3 Data, Sensors & Integrations (Required Entities)
- **COP Monitor (`v3.2.0`):** `live_cop`, `kwh_per_degree_day`, `heat_loss_w_per_k`, `live_cost_per_kwh_heat`, `short_cycling`, WebSocket `cop_monitor/get_curve_data` (`1 °C` bins).
- **Daikin & Climate:** `climate.altherma_climatecontrol`, room temperature, DHW tank temperature, defrost, and freeze protection sensors.
- **Easee & Grid:** `sensor.*_easee_power`, `sensor.*_easee_status`, Equalizer phase currents (`L1/L2/L3`), P1 net import/export (`W`).
- **Tariffs & Weather:** EPEX day-ahead price sensor (`Nordpool` / `ENTSO-E` / `Tibber`), `weather.*` hourly forecast (`T_outside`, solar irradiance `W/m²`, wind speed `m/s`).
- **Data quality:** Power triggers use a **3–5 min moving average** (ignoring cloud dips); `unknown`/`unavailable` states fall back immediately to `0.0 °C` offset.

### 3.4 Logic, Algorithm & Control (Pseudocode / State Machine)
```python
# 1. Heat price per upcoming hour t:
#    cop_hat = lookup_bin_cop(T_outside(t)) or interpolate_spec("daikin_ehvx08s23ej6v", T_outside(t))
#    heat_price(t) = elec_price(t) / max(1.5, cop_hat)

# 2. Anti-Hunting Hysteresis (Easee + Equalizer vs. DHW):
#    - DHW PV boost starts ONLY if:
#        avg_net_export_5min >= 1800 W
#        AND avg_net_export_5min < input_number.ev_min_power_w (default 4100 W, or ev_status != 'charging')
#        AND time_since_last_ev_or_dhw_switch >= 20 min  # Lockout timer
#    - DHW PV boost stops ONLY if:
#        avg_net_import_3min > 500 W AND current_dhw_runtime >= 20 min
#    - An active DHW run is NEVER aborted when the EV plugs in;
#      the Easee Equalizer throttles EV current temporarily.

# 3. Space Heating (State Machine with Central Write Layer):
#    if defrost or legionella or freeze_prot or T_room < T_min:
#        price_optimizer_offset = 0.0
#    elif T_room >= T_max:
#        price_optimizer_offset = -2.0
#    elif state_hold_minutes < 30:
#        keep current price_optimizer_offset
#    elif heat_price_now <= p25(next_12h) and max(next_6h) > 1.35 * heat_price_now:
#        price_optimizer_offset = +1.5  # (max +2.0 °C)
#    elif heat_price_now >= p80(next_12h) and T_room > (T_target - 0.3):
#        price_optimizer_offset = -1.5  # (min -2.0 °C)
#    else:
#        price_optimizer_offset = 0.0
#
#    effective_offset = clamp(base_autotuner_offset + price_optimizer_offset, -3.5, +3.5)
```

### 3.5 Fail-Safes & Fallbacks
- **Price API or internet outage:** `price_optimizer_offset` immediately resets to `0.0 °C`.
- **Home Assistant crash:** The Daikin Altherma continues running locally on its internal weather-compensated curve; because only a mild offset (`±1.5 to 2.0 °C`, hard-clamped at `±3.5 °C`) is written, there is zero risk of freezing or overheating.
- **Manual override:** Any manual user adjustment on the thermostat/DHW triggers a 2-hour `MANUAL_OVERRIDE`.
- **Hardware layer:** Easee Equalizer protects the main fuse independently of HA.

### 3.6 Visualization & UX (Dashboard Concept)
- **Daily user:** Compact status chip (`Boost +1.5 °C`, `Nominal`, `Coast -1.5 °C`, `DHW-PV`, `Override`), PV priority toggle (`EV first` / `DHW first`), and comfort band sliders (`T_min` / `T_max`).
- **Admin telemetry (ApexCharts / Plotly):** 24h chart showing Electricity Price vs. **Heat Price (`€/kWh heat`)**, `price_optimizer_offset`, `effective_offset`, Easee power, and DHW runs.

### 3.7 Data Retention & Success Metrics (Normalized A/B Evaluation)
- **LTS storage:** `live_heat_price`, `price_optimizer_offset`, `effective_offset`, `optimizer_state`, and `cop_monitor` metrics (`kWh/Kd`, `cost_per_kwh_heat`).
- **Normalized A/B evaluation (2×14 days):** Compare 14 days of **Shadow Mode** vs. 14 days of active control normalized on:
  1. **Heating degree days (`kWh/Kd` and `€/Kd`)** from `cop_monitor`
  2. **Solar irradiance (`W/m²`)** (passive solar gain through windows)
  3. **Wind speed (`m/s`)** (infiltration/ventilation heat loss)

### 3.8 Scalability & Maintenance
- Follows the **Shadow Mode first** rule (at least 14 days of logging before active actuation).
- Clean separation between fast `Price Optimizer` (RFC-001), slow `Curve Autotuner` (RFC-002), and the single central write layer.

### 3.9 Dependencies & Prerequisites
- `cop_monitor` (`v3.2.0+`) with populated `1 °C` bins.
- Working `Easee` + `Equalizer` integration, P1 meter, dynamic price integration (`Nordpool` / `ENTSO-E` / `Tibber`), and hourly weather forecast incl. solar irradiance and wind.
- Writable heating-curve / leaving-water offset on the Daikin Altherma.

### 3.10 Existing Solutions & Reuse (Adopt / Extend / Build)
- **Adopt:** `Nordpool`/`ENTSO-E`/`Tibber`, `Easee Equalizer`, optionally `EMHASS` for LP optimization.
- **Extend:** **`cop_monitor` (`v3.2.0`)** already provides `1 °C` COP bins, `Live Cost per kWh Heat`, `kWh/Kd`, and `Short-Cycling Detection`.
- **Build:** The central write layer (`clamp(base + price, -3.5, +3.5)`), the 20-min anti-hunting lockout between Easee and DHW, and the 14-day Shadow Mode advisor sensor.

---

## 4. Edge Cases & Risks
- **DST transitions (23h / 25h days):** Always use timezone-aware `datetime` objects when indexing EPEX prices.
- **1-phase vs. 3-phase Easee switching:** Make the `4.1 kW` EV minimum threshold configurable via `input_number.ev_min_power_w`.
- **Sunny winter days:** Passive solar gain can raise `T_room`; the hard `T_max` guard immediately cancels any active `BOOST`.
- **Sudden frost after mild afternoon:** Tighten `T_min` automatically when `T_outside < 0 °C`.

## 5. Implementation Plan
- [ ] Phase 0: Implement central write layer (`effective_offset`) and Shadow Mode entities.
- [ ] Phase 1: Verify Daikin offset / DHW write access and Easee/Equalizer sensors.
- [ ] Phase 2: Run Shadow Mode (>= 14 days) and record normalized `€/Kd` baseline.
- [ ] Phase 3: Enable active control with 30m hold time, 20m Easee/DHW lockout, and fail-safes.
- [ ] Phase 4: Perform normalized A/B evaluation (`kWh/Kd`, solar, wind) and fine-tune.

## 6. Open Questions & Decisions
1. Which entity/protocol provides the most reliable write access for Daikin heating-curve offset (Daikin integration vs. ESPAltherma/P1P2)?
2. Does the Easee charger operate strictly in **3-phase** (`min 4.1 kW`) or automatic **1/3-phase switching**?
3. Default PV surplus priority between 11:00 and 15:00: top up DHW tank first (~2 kWh) or route directly to EV?
