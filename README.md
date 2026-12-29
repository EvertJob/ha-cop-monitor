# COP Monitor for Home Assistant

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=EvertJob&repository=ha-cop-monitor&category=integration)

Event-driven **COP & SCOP Monitor** for heat pumps in Home Assistant (`v3.4.1`), built on the **SEPEMO framework (H2, H3, H4)** with factory reference curves (Daikin Altherma W35 incl. `EHVX08S23EJ6V`), Energy Integral (`°min`), heating season analytics, building heat loss (`W/K`), heating degree days (`Kd`), historical backfill, year-over-year comparison, diagnostic binary sensors, optional **Shadow Mode / Active Control** heating-curve autotuner, and **4 built-in multilingual Lovelace cards** (`EN`, `NL`, `DE`, `FR`, `ES`, `PL`).

> 🌐 **[Interactive GitHub Pages Portal & Live Formula Calculator (EN / NL)](https://evertjob.github.io/ha-cop-monitor/)**  
> 📖 **[Full Technical Manual](docs/MANUAL.md)** · 📋 **[Changelog](CHANGELOG.md)** · 🗺️ **[Project Roadmap](docs/ROADMAP.md)** · 💡 **[Architecture RFCs](docs/ideas/README.md)**

![COP Monitor Dashboard Overview](assets/dashboard-overview.png)

---

## Key Features

- **Automatic Entity Detection:** Scans your Home Assistant sensors during setup and pre-fills matching power, flow, temperature, mode, defrost, silent-mode, and price entities.
- **Factory Reference Database (`specs.py`):** Compare real-world COP against Daikin Altherma 3 (4–16 kW · W35), Daikin Altherma 3 R F (`EHVX08S23EJ6V`), or a generic W35 reference curve.
- **SEPEMO H2 / H3 / H4 & Heating Season:** Separate tracking for unit (H2), incl. backup heater/BUH (H3), and incl. external pumps (H4), plus heating season totals (`Oct 1 – Apr 30`).
- **Building & Efficiency Analytics:** Live and cumulative **Heat Loss (`W/K`)**, **Heating Degree Days (`Kd`)**, **Consumption per Degree-Day (`kWh/Kd`)**, **Defrost Loss (`%`)**, **DHW Share (`%`)**, **Average Runtime per Start (`min`)**, **Spec Performance Score (`%`)**, **Exergy Efficiency (`%` of Carnot)**, and **Live Cost per kWh Heat (`€/kWh`)**.
- **Diagnostics (`binary_sensor`):** Automatic **Short-Cycling Detection** and **Frequent Defrost** alerts.
- **Historical Backfill & YoY Comparison:** Reconstruct up to 10 years of hourly Long-Term Statistics via `cop_monitor.backfill_history` and compare periods (`Season`, `30 days`, `This month`, `This year`, `Custom`) year-over-year in the curve card.
- **Season Report Export:** Export heating season totals and `1 °C` bins as Markdown or CSV directly in the service response via `cop_monitor.export_report`.
- **4 Built-in Lovelace Cards:** Auto-registered with visual `<ha-form>` editors, per-tile toggles, custom entity slots, and automatic `EN / NL / DE / FR / ES / PL` language switching.
- **Dry-Run Test Service:** Test calculations safely on an isolated temporary calculator without modifying real counters or Long-Term Statistics via `cop_monitor.simulate_sample`.
- **Smart Control (Shadow Mode & Optional Active Control):** Built-in 2-point heating curve monitoring, clean-hour filtering (`solar < 100 W/m²`, stable outside temperature), and optional heating-curve offset autotuning with automatic baseline preservation and restoration.

---

## Smart Control: Shadow Mode vs. Active Control

COP Monitor includes an optional heating-curve autotuner and central write layer (`control_mode` in **Settings → Devices & services → COP Monitor → Configure**):

- **Shadow Mode (`shadow`, default):** Strictly **read-only**. Computes and exposes the recommended offset (`Shadow Effectieve Offset`), 2-point weather-compensated target (`Stooklijn Doeltemperatuur`), and clean measurement hours (`Autotuner Schone Meeturen`) without ever writing to your heat pump. Recommended for at least 14 days to verify behavior before enabling active control.
- **Active Control (`active`, opt-in):** **Modifies your heat pump settings** by writing to the configured leaving-water offset `number` entity (e.g., `number.*_offset`).
  - **Baseline preservation:** Before the first write, COP Monitor reads and stores the current value of the selected `number` entity as your `baseline_offset`. If the entity is unavailable or cannot be read, **no write is performed**.
  - **Relative adjustments & safety clamps:** Autotuner steps (`±0.5 °C`, max 1× per 24 h after ≥ 8 clean hours, clamped to `±3.0 °C`) and combined adjustments (`±3.5 °C`) are applied **relative to your `baseline_offset`** (`baseline_offset + effective_offset`) and clamped to the `number` entity's `min`/`max` bounds.
  - **Automatic restore:** During defrost or holiday mode, when switching back to **Shadow Mode**, when changing the target entity, or when disabling/removing the integration, COP Monitor automatically restores the exact stored `baseline_offset`.

---

## The 4 Dashboard Cards

### 1. Status Banner (`custom:cop-monitor-banner-card`)
![COP Monitor Banner Card](assets/cop-monitor-banner-card-preview.png)
```yaml
type: custom:cop-monitor-banner-card
prefix: warmtepomp
```

### 2. COP Monitor KPI Card (`custom:cop-monitor-card`)
![COP Monitor Card](assets/cop-monitor-card-preview.png)
```yaml
type: custom:cop-monitor-card
prefix: warmtepomp
```

### 3. Heating Curve, Season & Year-over-Year (`custom:cop-monitor-curve-card`)
Interactive chart with clickable legend pills, auto-scaling dual Y-axes, crosshair hover tooltip, active-range zoom, and period selector with year-over-year comparison.

![COP Monitor Curve Card](assets/cop-monitor-curve-card-dynamic.jpg)
![Period & Year-over-Year Comparison](assets/cop-monitor-period-compare.jpg)
```yaml
type: custom:cop-monitor-curve-card
prefix: warmtepomp
```

### 4. Live Heat Pump Schematic (`custom:cop-monitor-flow-card`)
![COP Monitor Flow Card](assets/cop-monitor-flow-card-preview.png)
```yaml
type: custom:cop-monitor-flow-card
prefix: warmtepomp
grid_options:
  columns: full
```

---

## Formulas & Calculations

> 🧮 **[Open the Interactive Formula Calculator (EN / NL)](https://evertjob.github.io/ha-cop-monitor/#calculator)** — enter your own flow, temperatures, power, and prices to see every formula evaluated live.

### 1. Unit Normalization

```math
P_{\text{W}} = P_{\text{kW}} \times 1000, \qquad \dot{V}_{\text{L/min}} = \frac{\dot{V}_{\text{m}^3/\text{h}} \times 1000}{60}
```

### 2. Thermal Power & Temperature-Compensated Water ($\rho \cdot c_p$)

```math
Q_{\text{W}} = \dot{V}_{\text{L/min}} \times 60 \times C_{\text{eff}} \times (T_{\text{supply}} - T_{\text{return}})
```

When `water_temp_compensation = true` at average water temperature (clamped to 0–90 °C):

```math
T_{\text{avg}} = \frac{T_{\text{supply}} + T_{\text{return}}}{2}
```

```math
\rho(T) \approx 1.0001 - 4.5\cdot 10^{-5} T - 3.7\cdot 10^{-6} T^2, \qquad c_p(T) \approx 4.217 - 2.2\cdot 10^{-3} T + 2.8\cdot 10^{-5} T^2
```

```math
C_{\text{eff}} = \frac{\rho(T_{\text{avg}}) \cdot c_p(T_{\text{avg}})}{3.6}\ \left[\frac{\text{Wh}}{\text{L}\cdot\text{K}}\right]
```

*(Manual default without compensation, e.g. for glycol mixtures: `1.163 Wh/(L·K)`).*

### 3. Bounded Trapezoidal Energy Integration
For valid intervals $0 < \Delta t \le \text{max-dt}$ (default `600 s`):

```math
\Delta E_{\text{kWh}} = \frac{P_{\text{prev}} + P_{\text{curr}}}{2} \times \frac{\Delta t}{3,600,000}
```

### 4. SEPEMO H2 / H3 / H4, Live COP, SCOP & SEER
- **H2:** compressor/unit (`power_entity`) · **H3:** H2 + BUH (`buh_power_entity`) · **H4:** H3 + external pumps (`aux_pump_power_entity`)
- **Live COP** (when electric power $\ge$ `min_power_w`, not defrosting, and `0.1 ≤ COP ≤ max_cop`):

```math
\text{COP}_{\text{live}} = \frac{Q_{\text{W}}}{P_{\text{el, total}}}
```

- **SCOP (Daily, Monthly, Total, Season) & SEER (Cooling):**

```math
\text{SCOP} = \frac{\sum E_{\text{th, kWh}}}{\sum E_{\text{el, kWh}}}, \qquad \text{SEER} = \frac{\sum E_{\text{cool, th, kWh}}}{\sum E_{\text{cool, el, kWh}}}
```

### 5. Carnot COP & Exergy Efficiency

```math
\text{COP}_{\text{Carnot}} = \frac{T_{\text{supply}} + 273.15}{T_{\text{supply}} - T_{\text{outside}}}, \qquad \eta_{\text{ex}} = \frac{\text{COP}_{\text{live}}}{\text{COP}_{\text{Carnot}}} \times 100\%
```

### 6. Energy Integral (Degree-Minutes)
During active heating (clamped to `[-300, +300] °min`; resets to `0` when idle):

```math
\text{EI}_{\text{new}} = \text{clamp}\left(\text{EI}_{\text{old}} + (T_{\text{supply}} - T_{\text{target}}) \cdot \frac{\Delta t}{60},\ -300,\ +300\right)
```

### 7. Heat Demand Regression & Bivalence Point
Least-squares linear regression across `1 °C` outside-temperature bins ($\ge 3$ bins):

```math
Q_{\text{demand}}(T_{\text{out}}) = a \cdot T_{\text{out}} + b, \qquad a = \frac{\sum (T_i - \bar{T})(Q_i - \bar{Q})}{\sum (T_i - \bar{T})^2}, \qquad b = \bar{Q} - a \cdot \bar{T}
```

- **Heat loss at `-10 °C`:** $Q_{\text{demand}}(-10) = \max(0,\ -10a + b)$ `[kW]`
- **Bivalence point:** lowest $T \in [-15, 14]$ °C where heat demand $\le$ factory max thermal capacity.

### 8. Building Heat Loss Coefficient (`W/K`)
Time-weighted average during active heating when `T_room − T_outside ≥ 3.0 K`:

```math
H_{\text{loss}} = \frac{\sum (Q_{\text{W}} \cdot \Delta t)}{\sum ((T_{\text{room}} - T_{\text{outside}}) \cdot \Delta t)}\ \left[\frac{\text{W}}{\text{K}}\right], \qquad Q_{-10\text{ °C}} = \frac{H_{\text{loss}} \times 30}{1000}\ [\text{kW}]
```

### 9. Heating Degree Days (`Kd`) & Consumption per Degree-Day (`kWh/Kd`)

```math
\bar{T}_{\text{out, day}} = \frac{\sum (T_{\text{out}} \cdot \Delta t)}{\sum \Delta t}, \qquad \text{HDD}_{\text{day}} = \max(0,\ 18.0 - \bar{T}_{\text{out, day}})\ [\text{Kd}]
```

```math
\text{kWh per Degree-Day} = \frac{E_{\text{el, heating, day}}}{\text{HDD}_{\text{day}}}\ \left[\frac{\text{kWh}}{\text{Kd}}\right] \quad (\text{for } \text{HDD}_{\text{day}} \ge 0.5\text{ Kd})
```

### 10. Defrost Loss, DHW Share & Average Runtime

```math
\text{Defrost Loss (time)} = \frac{t_{\text{defrost, day}}}{t_{\text{active, day}}} \times 100\%, \qquad \text{Defrost (elec)} = \frac{E_{\text{el, defrost, day}}}{E_{\text{el, total, day}}} \times 100\%
```

```math
\text{DHW Share (elec)} = \frac{E_{\text{el, DHW, day}}}{E_{\text{el, heating, day}} + E_{\text{el, DHW, day}}} \times 100\%
```

```math
\text{Avg Runtime per Start} = \frac{t_{\text{active, day}} / 60}{\text{Compressor Starts Today}}\ [\text{min}]
```

### 11. Heat Cost & Gas Boiler Savings
Using `8.8 kWh` useful heat per m³ of natural gas:

```math
\text{Live Heat Cost} = \frac{\text{Electricity Price (€/kWh)}}{\text{COP}_{\text{live}}}, \qquad \text{Daily Heat Cost} = \frac{\text{Daily Cost (€)}}{E_{\text{th, day}}}
```

```math
\text{Gas Savings (€)} = \left(\frac{E_{\text{th, day}}}{8.8} \times \text{gas price}\right) - \text{Daily Cost (€)}
```

---

## Installation via HACS

1. Click the **Open in HACS** badge above (or open **HACS → Integrations → ⋮ → Custom repositories** and add `https://github.com/EvertJob/ha-cop-monitor` as **Integration**).
2. Install **COP Monitor** and restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration → COP Monitor**.

## Documentation

All configuration options, all 27+ sensors, 2 diagnostic binary sensors, 2 reset buttons, Smart Control (Shadow Mode & Active Control), all 3 services (`simulate_sample`, `backfill_history`, `export_report`), card options, and factory specs are documented in **[docs/MANUAL.md](docs/MANUAL.md)** and on the **[GitHub Pages Portal](https://evertjob.github.io/ha-cop-monitor/)**.
