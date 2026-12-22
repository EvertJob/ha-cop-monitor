---
title: "[IDEA] Automatic Heating Curve Autotuner Based on Energy Integral & Room Temperature"
labels: ["idea", "home-assistant", "heatpump", "architecture"]
status: "Concept / Backlog"
complexity: "Medium"
priority: "High"
---

# 💡 [IDEA] Automatic Heating Curve Autotuner Based on Energy Integral & Room Temperature

## 1. Summary & Objective
A static 2-point heating curve on the Daikin Altherma is almost always a compromise: during mild weather (`8–14 °C`) the supply temperature is often slightly too high (causing compressor short-cycling), while during cold snaps (`< 0 °C`) the house can warm up too slowly or overshoot if the slope is too steep.

**Objective:** Use a slow, self-tuning **Heating Curve Autotuner** driven by `Energy Integral (°min)`, room temperature deviation, building heat loss (`W/K`), and `Short-Cycling Detection` from `cop_monitor` (`v3.2.0`) to automatically adjust `base_autotuner_offset` (max **1× per 24 hours**, step **±0.5 °C**, hard clamp **±3.0 °C**). All actuation passes through the **single central write layer**:

```text
effective_offset = clamp(base_autotuner_offset + price_optimizer_offset, min=-3.5, max=+3.5)
```

---

## 2. Architecture & Workflow

```mermaid
flowchart TD
    A["COP Monitor v3.2.0<br/>(Energy Integral, W/K, Short-Cycling)"] --> C["Clean-Hour Filter<br/>(No defrost/DHW/holiday/override<br/>Solar < 100 W/m² · dT_out < 2 °C)"]
    B["Room Temp & Setpoint<br/>+ Weather (Solar, T_outside)"] --> C

    C -->|"Min 8 clean hours in 24h"| D{"Daily Evaluation<br/>(03:00 AM, max 1x/24h)"}
    D -->|"T_room > target + 0.3 °C<br/>OR Short-cycling / EI > +60 °min"| E["Decrease base_autotuner_offset<br/>by -0.5 °C"]
    D -->|"T_room < target - 0.3 °C<br/>AND EI < -60 °min"| F["Increase base_autotuner_offset<br/>by +0.5 °C"]
    D -->|"Within target deadband"| G["Keep current base_autotuner_offset"]

    E --> H["Hard Clamp ±3.0 °C<br/>+ Central Write Layer<br/>clamp(base + price, -3.5, +3.5)"]
    F --> H
    G --> H
    H --> I["Daikin Altherma"]
```

---

## 3. Technical & Functional Design (The 10 Facets)

### 3.1 Thermodynamics & Hardware Safety
- **Prevent short-cycling & boost COP:** Tuning the heating curve as low as possible for the current outside temperature keeps the compressor modulating longer (`binary_sensor.warmtepomp_pendel_detectie = off`) and raises SCOP (~2–3% COP gain per `1 °C` lower supply temperature).
- **Slow control for floor inertia:** Because concrete underfloor heating lags 3–6 hours, `base_autotuner_offset` updates at most **1× per 24 hours** by **±0.5 °C**.
- **Hard software clamp:** `base_autotuner_offset` is clamped to **[-3.0 °C, +3.0 °C]** (and combined with RFC-001 at `±3.5 °C` in the central write layer).
- **Safety precedence:** Defrost, legionella, freeze protection, and `T_room < T_min` exclude the hour from learning and always take priority.

### 3.2 Energy & Financial Management
- **Direct energy savings:** An overly steep heating curve wastes 5–12% electricity over a heating season. Aligning supply temperature with actual building heat loss (`W/K`) reduces `kWh/Kd` without sacrificing comfort.
- **Peak reduction:** Smooth modulation avoids unnecessary BUH activation.

### 3.3 Data, Sensors & Integrations (Required Entities)
- **COP Monitor (`v3.2.0`):** `energy_integral` (`°min`), `heat_loss_w_per_k` (`W/K`), `avg_run_minutes` (`min`), `short_cycling`, `frequent_defrost`.
- **Daikin & Climate:** `room_temp`, `room_setpoint`, `leaving_water_temperature`, `leaving_water_setpoint`, `outdoor_temperature`, `i_o_mode`, `defrost_operation`.
- **Filter sources:** Solar irradiance (`W/m²`), `input_boolean.holiday_mode`, and `optimizer_state` from RFC-001.
- **Data quality:** Only **clean hours** are counted; `unknown`/`unavailable` sensors skip the hour.

### 3.4 Logic, Algorithm & Control (Pseudocode / State Machine)
```python
# Evaluate each hour t for "clean hour" eligibility:
is_clean_hour = (
    mode == "heating"
    and not defrost_active
    and not dhw_active_in_hour
    and not holiday_mode
    and not manual_override
    and price_optimizer_offset == 0.0   # Learn only without temporary price boost/coast
    and solar_irradiance_w_m2 < 100.0   # Exclude passive solar gain
    and (max_t_out_hour - min_t_out_hour) < 2.0  # Stable outside temperature
)

# Daily at 03:00 AM (max 1x per 24 hours):
if clean_hours_last_24h >= 8:
    err_room = avg_room_temp - avg_room_setpoint
    avg_ei = avg_energy_integral_deg_min

    if (err_room > 0.3) or (short_cycling_detected and err_room >= -0.1) or (avg_ei > 60):
        base_autotuner_offset = clamp(base_autotuner_offset - 0.5, -3.0, +3.0)
    elif (err_room < -0.3) and (avg_ei < -60):
        base_autotuner_offset = clamp(base_autotuner_offset + 0.5, -3.0, +3.0)

# Central write layer (shared with RFC-001):
effective_offset = clamp(base_autotuner_offset + price_optimizer_offset, -3.5, +3.5)
```

### 3.5 Fail-Safes & Fallbacks
- **Insufficient clean hours (`< 8`):** No adjustment; current `base_autotuner_offset` remains unchanged.
- **Home Assistant crash / sensor outage:** Persistent `±3.0 °C` bounded offset keeps the Daikin safe and stable.
- **One-click reset:** Reset `base_autotuner_offset` to `0.0 °C` anytime.

### 3.6 Visualization & UX (Dashboard Concept)
- **Daily user:** Simple indicator (`Heating curve correction: -1.0 °C`, status `Stable` / `Tuning` / `Insufficient clean hours`) + reset button.
- **Admin telemetry (Plotly Scatterplot):**
  - X-axis: **Outside temperature (`°C`)** (`-10 °C` to `+20 °C`)
  - Y-axis: **Supply temperature (`°C`)**
  - Line: Current Daikin 2-point heating curve (incl. offset)
  - Scatter points: Measured **ideal supply temperature** during clean hours (colored by `Energy Integral` or `COP`).

### 3.7 Data Retention & Success Metrics (KPIs)
- **LTS / `Store`:** `base_autotuner_offset`, `clean_hours_today`, `avg_room_error`, `daily_compressor_starts`, `avg_run_minutes`, `kWh/Kd`.
- **Success metrics:** Compare 14 days Shadow Mode vs. 14 days active:
  1. Fewer compressor starts/day and higher `Average Runtime per Start` (`min`).
  2. Room temperature within `±0.25 °C` of setpoint.
  3. Lower `kWh/Kd` and higher `Spec Performance Score (%)`.

### 3.8 Scalability & Maintenance
- Completely decoupled from RFC-001 via `base_autotuner_offset`; works standalone even without dynamic electricity tariffs.

### 3.9 Dependencies & Prerequisites
- `cop_monitor` (`v3.2.0+`) with `supply_temp_entity`, `supply_setpoint_entity`, and `room_temp_entity` configured.
- Reliable solar irradiance sensor (`W/m²`) for the clean-hour filter.

### 3.10 Existing Solutions & Reuse (Adopt / Extend / Build)
- **Adopt:** `Plotly Graph Card` (HACS) for the heating-curve scatterplot and Weather/Solcast for solar irradiance.
- **Extend:** **`cop_monitor` (`v3.2.0`)** already computes `Energy Integral (°min)`, `W/K` heat loss, `Average Runtime per Start`, and `Short-Cycling Detection`.
- **Build:** The hourly clean-hour filter, 24h step logic (`±0.5 °C`, clamp `±3.0 °C`), and Shadow Mode recommendation sensor.

---

## 4. Edge Cases & Risks
- **Sunny spring days:** Without the `< 100 W/m²` filter, passive solar gain would falsely lower the heating curve.
- **Internal heat gains (cooking / guests / fireplace):** Bounded by `±0.5 °C / 24h` and the `>= 8` clean-hour requirement.
- **Coexistence with RFC-001:** Hours where `price_optimizer_offset != 0` are excluded from learning so the autotuner never fights temporary price boosts.

## 5. Implementation Plan
- [ ] Phase 0: Set up central write layer (`effective_offset`).
- [ ] Phase 1: Build clean-hour filter and link solar irradiance sensor.
- [ ] Phase 2: Run Shadow Mode (>= 14 days) + add Plotly heating-curve scatterplot.
- [ ] Phase 3: Enable active tuning (`±0.5 °C` per 24h, clamp `±3.0 °C`) + reset button.
- [ ] Phase 4: Evaluate starts/day, average runtime, and `kWh/Kd`.

## 6. Open Questions & Decisions
1. Which solar irradiance sensor (`W/m²`) is most accurate in your HA setup?
2. What are the current 2 fixed points (low/high outside temp + supply temp) of your Daikin heating curve?
3. Implement in Python inside `cop_monitor` (with `Store` persistence) or as a standalone HA Package / Pyscript?
