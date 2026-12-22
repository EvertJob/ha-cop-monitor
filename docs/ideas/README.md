# Architecture & RFCs — Smart Heatpump & Energy Control

> 🗺️ See also the full **[Project Roadmap](../ROADMAP.md)**, **[EPIC #20](https://github.com/EvertJob/ha-cop-monitor/issues/20)**, and **[GitHub Project #3](https://github.com/users/EvertJob/projects/3)**.

This directory contains structured **RFCs (Request for Comments)** for the Home Assistant + heat pump + energy management architecture:
- **Heat Pump:** Daikin Altherma 3 R F (`EHVX08S23EJ6V`, underfloor heating + DHW tank)
- **Telemetry & Analytics:** `cop_monitor` (`v3.2.0`) + ESPAltherma + external kWh meters
- **EV & Grid Balancing:** 3-phase Easee EV charger with local Easee Equalizer (P1/HAN)
- **Dynamic Tariffs:** EPEX day-ahead prices (`Nordpool` / `ENTSO-E` / `Tibber`) + PV surplus

---

## Shared Architecture Rules

1. **Single Central Write Layer (prevent race conditions):**
   Only one central coordinator writes the heating-curve offset to the Daikin Altherma:
   ```text
   effective_offset = clamp(base_autotuner_offset + price_optimizer_offset, min=-3.5, max=+3.5)
   ```
   Individual automations must never write directly to the same Daikin setpoint concurrently.
2. **Shadow Mode First:**
   Every new control strategy runs in **Shadow Mode** for at least **14 days** (calculating, logging to LTS, and visualizing on the dashboard without actuating hardware).
3. **Adopt / Extend / Build:**
   Build on `cop_monitor` (`v3.2.0`), the local **Easee Equalizer** (hardware load balancing), and existing dynamic price integrations (`Nordpool` / `ENTSO-E` / `Tibber`).
4. **Hardware Safety Over Price:**
   Defrost, legionella run, freeze protection, and `T_room < T_min` always take precedence. Minimum hold time per mode switch: **30 minutes**; minimum compressor runtime: **20 minutes**.

---

## RFC Index

| RFC | Title | Status | Complexity | Priority |
|---|---|---|---|---|
| [RFC-001](001-thermische-batterij-prijs-optimizer.md) | Thermal Battery & COP-Weighted Dynamic Price Optimizer (EPEX + PV + Easee) | Concept / Backlog | High | High |
| [RFC-002](002-stooklijn-autotuner.md) | Automatic Heating Curve Autotuner Based on Energy Integral & Room Temperature | Concept / Backlog | Medium | High |

---

## Interaction Between RFC-001 and RFC-002

```mermaid
flowchart LR
    CM["cop_monitor v3.2.0<br/>(COP bins, EI, W/K, kWh/Kd)"] --> AT["RFC-002: Curve Autotuner<br/>(Slow base: max 1x/24h, ±0.5 °C)"]
    CM --> PO["RFC-001: Price Optimizer<br/>(Fast layer: EPEX + PV + Easee)"]
    AT -->|"base_autotuner_offset"| SUM["Central Write Layer<br/>clamp(base + price, -3.5, +3.5)"]
    PO -->|"price_optimizer_offset"| SUM
    SUM -->|"effective_offset"| WP["Daikin Altherma"]
```
