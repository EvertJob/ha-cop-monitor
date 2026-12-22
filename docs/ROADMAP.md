# Roadmap — COP Monitor & Smart Heatpump Control

This roadmap tracks the evolution of **COP Monitor** and the connected **Smart Heatpump & Energy Control** architecture ([EPIC #20](https://github.com/EvertJob/ha-cop-monitor/issues/20) · [GitHub Project #3](https://github.com/users/EvertJob/projects/3)).

---

## Phase Overview

```mermaid
flowchart LR
    V32["✅ v3.2.0 Foundation<br/>COP Monitor, 4 Cards,<br/>6 Languages, CI & Bots"] --> F0["Phase 0<br/>Central Write Layer<br/>& Safety Guards"]
    F0 --> F1["Phase 1<br/>Sensors, Daikin Write<br/>& Easee/Weather"]
    F1 --> F2["Phase 2<br/>Shadow Mode >= 14d<br/>& Plotly Baseline"]
    F2 --> F3["Phase 3<br/>Active Control<br/>RFC-001 & RFC-002"]
    F3 --> F4["Phase 4<br/>Normalized A/B<br/>& Fine-Tuning"]
    F4 --> V40["🚀 Backlog / v4.0<br/>Multi-Brand Specs,<br/>EMHASS & HACS Default"]
```

---

## ✅ Completed (`v3.0.0` – `v3.2.0`)
- Event-driven COP/SCOP/SEER engine (`SEPEMO H2/H3/H4`, water compensation $\rho(T)\cdot c_p(T)$, trapezoidal integration).
- `Energy Integral (°min)`, `Heat Loss Coefficient (W/K)`, `Heating Degree Days (Kd)`, `kWh/Kd`, `Defrost Loss (%)`, `DHW Share (%)`, `Spec Performance Score (%)`, `Live Cost per kWh Heat (€/kWh)`.
- Diagnostic `binary_sensor` entities: `Short-Cycling Detection` and `Frequent Defrost`.
- Services: `simulate_sample`, `backfill_history` (up to 10 years LTS), and `export_report` (CSV / Markdown).
- 4 interactive Lovelace cards in **6 languages** (`EN`, `NL`, `DE`, `FR`, `ES`, `PL`), smooth SVG animations, and period/YoY comparison.
- Bilingual [GitHub Pages Portal & Calculator](https://evertjob.github.io/ha-cop-monitor/), `pytest` CI, `hassfest`, `HACS`, and repository bots.

---

## 🔨 Active Roadmap ([EPIC #20](https://github.com/EvertJob/ha-cop-monitor/issues/20))

### Phase 0 — Architecture & Central Write Layer
- [x] Implement single central write layer: `effective_offset = clamp(base_autotuner_offset + price_optimizer_offset, -3.5, +3.5)` (`controller.py`).
- [x] Enforce hardware safety guards (defrost, holiday protection) and Shadow Mode default (`control_mode = "shadow"`).

### Phase 1 — Sensors & Hardware Integration
- [x] Add configurable Daikin Altherma leaving-water offset entity (`number.*`), 2-point heating curve parameters (`[1-00]..[1-03]`), and `Heating Curve Target` sensor.
- [x] Add configurable Easee/Equalizer (`1/3-phase`, `ev_min_surplus_w`), P1/grid import & export, optional PV (`0 W` when absent), `pv_priority` (`dhw_first` / `ev_first`), and solar irradiance (`W/m²`) in Config/Options Flow.

### Phase 2 — Shadow Mode (minimum 14 days)
- [ ] **[RFC-001 (#18)](https://github.com/EvertJob/ha-cop-monitor/issues/18):** Run Shadow Mode for `HeatPrice(t) = ElecPrice(t) / COP_hat(t)` and Easee/DHW PV arbitration.
- [ ] **[RFC-002 (#19)](https://github.com/EvertJob/ha-cop-monitor/issues/19):** Run Shadow Mode for clean-hour filtering + **Plotly heating-curve scatterplot**.
- [ ] Record normalized baseline (`kWh/Kd`, `€/Kd`, solar irradiance, wind, starts/day).

### Phase 3 — Active Control & Fail-Safes
- [ ] **Enable RFC-002:** Max `1× per 24h`, step `±0.5 °C`, hard software clamp `±3.0 °C`.
- [ ] **Enable RFC-001:** Mild heating-curve offset (`±1.5 to 2.0 °C`), min `30m` hold time, min `20m` compressor runtime, `20m` Easee/DHW anti-hunting lockout.
- [ ] Test fail-safes (API outage, HA restart, manual override, `T_max` guard).

### Phase 4 — Normalized Evaluation & Fine-Tuning
- [ ] Execute 2×14-day normalized A/B comparison (`kWh/Kd`, `€/Kd`, solar, wind).
- [ ] Fine-tune comfort band, PV thresholds, and heating curve parameters.

---

## 🚀 Future / Backlog (`v3.3+` & `v4.0`)
- **Multi-Brand Reference Curves (`specs.py`):** Add curves for Weheat, Mitsubishi Ecodan, Vaillant aroTHERM, and Panasonic Aquarea.
- **EMHASS / Predbat Integration:** Export live `1 °C` COP bins directly for external LP optimizers.
- **HACS Default Repository:** Submit integration to `hacs/default`.
