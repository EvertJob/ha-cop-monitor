# Architectuur & RFC-Overzicht — Smart Heatpump & Energy Control

> 🗺️ Zie ook de volledige **[Roadmap (Fase 0 t/m Backlog)](../ROADMAP.md)** en **[EPIC #20](https://github.com/EvertJob/ha-cop-monitor/issues/20)**.

Deze map bevat uitgewerkte **RFC's (Request for Comments)** voor de doorontwikkeling van het Home Assistant + warmtepomp + energiemanagementsysteem:
- **Warmtepomp:** Daikin Altherma 3 R F (`EHVX08S23EJ6V`, vloerverwarming + DHW-boiler)
- **Telemetrie & Berekeningen:** `cop_monitor` (`v3.2.0`) + ESPAltherma + externe kWh-meters
- **EV & Netbalancering:** 3-fase Easee EV-lader met lokale Easee Equalizer (P1/HAN)
- **Dynamische energie:** EPEX day-ahead prijzen (`Nordpool` / `ENTSO-E` / `Tibber`) + PV-overschot

---

## Gedeelde Architectuurregels

1. **Eén centrale schrijflaag (voorkom race conditions):**
   Alleen één centrale coordinator schrijft de stooklijn-offset naar de Daikin Altherma:
   ```text
   effectieve_offset = clamp(basis_autotuner_offset + prijs_optimizer_offset, min=-3.5, max=+3.5)
   ```
   Losse automatiseringen mogen nooit rechtstreeks concurrerend naar hetzelfde Daikin-setpoint schrijven.
2. **Shadow Mode eerst:**
   Elke nieuwe sturing draait eerst minimaal **14 dagen in Shadow Mode** (alleen berekenen, loggen in LTS en visualiseren op het dashboard).
3. **Bestaand gaat voor maatwerk (Adopt / Extend / Build):**
   We bouwen voort op `cop_monitor` (`v3.2.0`), de lokale **Easee Equalizer** (hardware-load-balancing) en bestaande prijsintegraties (`Nordpool` / `ENTSO-E` / `Tibber`).
4. **Hardware-veiligheid gaat boven prijs:**
   Defrost, legionellarun, vorstbeveiliging en `T_kamer < T_min` hebben altijd voorrang. Minimale houd-tijd per moduswissel: **30 minuten**; minimale compressordraaitijd: **20 minuten**.

---

## Overzicht van RFC's

| RFC | Titel | Status | Complexiteit | Prioriteit |
|---|---|---|---|---|
| [RFC-001](001-thermische-batterij-prijs-optimizer.md) | Thermische Batterij & COP-gewogen Dynamische Prijs-Optimizer (EPEX + PV + Easee) | Concept / Backlog | Hoog | High |
| [RFC-002](002-stooklijn-autotuner.md) | Automatische Stooklijn-Autotuner op basis van Energy Integral & Binnentemperatuur | Concept / Backlog | Gemiddeld | High |

---

## Samenhang tussen RFC-001 en RFC-002

```mermaid
flowchart LR
    CM["cop_monitor v3.2.0<br/>(COP-bins, EI, W/K, kWh/Kd)"] --> AT["RFC-002: Stooklijn-Autotuner<br/>(Trage basis: max 1x/24u, ±0.5 °C)"]
    CM --> PO["RFC-001: Prijs-Optimizer<br/>(Snelle laag: EPEX + PV + Easee)"]
    AT -->|"basis_autotuner_offset"| SUM["Centrale Schrijflaag<br/>clamp(basis + prijs, -3.5, +3.5)"]
    PO -->|"prijs_optimizer_offset"| SUM
    SUM -->|"effectieve_offset"| WP["Daikin Altherma"]
```
