# Technische Handleiding — COP Monitor (`v3.0.0`)

## Inhoudsopgave

1. [Inleiding & Overzicht](#1-inleiding--overzicht)
2. [Architectuur & Bestandsstructuur](#2-architectuur--bestandsstructuur)
3. [Configuratie & Auto-detectie (`config_flow.py`)](#3-configuratie--auto-detectie-config_flowpy)
4. [Entiteiten, Opslag (`Store`), WebSocket & Services](#4-entiteiten-opslag-store-websocket--services)
5. [De 4 Lovelace-kaarten (`frontend/`)](#5-de-4-lovelace-kaarten-frontend)
   - [5.1 Status Banner (`custom:cop-monitor-banner-card`)](#51-status-banner-customcop-monitor-banner-card)
   - [5.2 COP Monitor KPI-kaart (`custom:cop-monitor-card`)](#52-cop-monitor-kpi-kaart-customcop-monitor-card)
   - [5.3 Stooklijn & Seizoen (`custom:cop-monitor-curve-card`)](#53-stooklijn--seizoen-customcop-monitor-curve-card)
   - [5.4 Live Warmtepompschema (`custom:cop-monitor-flow-card`)](#54-live-warmtepompschema-customcop-monitor-flow-card)
6. [Officiële berekeningen & normen](#6-officiële-berekeningen--normen)
   - [6.1 Eenheidsnormalisatie](#61-eenheidsnormalisatie)
   - [6.2 Thermisch vermogen & watercompensatie](#62-thermisch-vermogen--watercompensatie)
   - [6.3 Begrensde trapezium-energie-integratie](#63-begrensde-trapezium-energie-integratie)
   - [6.4 Energy Integral (graadminuten)](#64-energy-integral-graadminuten)
   - [6.5 SEPEMO H2 / H3 / H4 & SCOP / SEER](#65-sepemo-h2--h3--h4--scop--seer)
   - [6.6 Carnot-COP & Exergetisch rendement](#66-carnot-cop--exergetisch-rendement)
   - [6.7 Warmtevraag-regressie & Bivalentiepunt](#67-warmtevraag-regressie--bivalentiepunt)
   - [6.8 Kosten & besparing t.o.v. aardgas](#68-kosten--besparing-tov-aardgas)
7. [Fabrieksspecificaties-database (`specs.py`)](#7-fabrieksspecificaties-database-specspy)
8. [Aandachtspunten, beperkingen & tips](#8-aandachtspunten-beperkingen--tips)

---

## 1. Inleiding & Overzicht

**COP Monitor** (`domain: cop_monitor`, `iot_class: calculated`, minimale Home Assistant-versie `2024.11.0`) is een volledig *event-driven* integratie voor het nauwkeurig meten, analyseren en visualiseren van warmtepompprestaties in Home Assistant.

![Dashboard Overzicht](../assets/dashboard-overview.png)

---

## 2. Architectuur & Bestandsstructuur

| Bestand | Functie |
|---|---|
| `manifest.json` | Domein `cop_monitor`, versie `3.0.0`, `after_dependencies: ["frontend", "http"]`. |
| `const.py` | Configuratiesleutels, standaardwaarden en service-constanten. |
| `specs.py` | Fabrieksreferentiecurves (EN 14511 / EN 14825 W35) voor Daikin Altherma 3 & generieke richtlijn. |
| `calculator.py` | Pure rekenmodule (`CopCalculator`) voor normalisatie, $\rho(T)\cdot c_p(T)$, trapezium-integratie, Energy Integral, SEPEMO H2/H3/H4, Carnot/exergie, defrost, pendeldetectie, regressie en seizoensopbouw. |
| `__init__.py` | `CopMonitorCoordinator`, event-listeners, middernacht-timer (`00:00` lokale tijd), `Store`-opslag, WebSocket-API (`cop_monitor/get_curve_data`), service `cop_monitor.simulate_sample` en JS-registratie. |
| `config_flow.py` | Config Flow + Options Flow met automatische sensor-suggesties (`_suggest_entities`). |
| `sensor.py` | Alle 18 sensor-entiteiten + `RestoreEntity`-herstel over herstarts en middernacht. |
| `button.py` | 2 reset-knoppen (*Reset dagtellers* en *Reset alle SCOP-tellers*). |
| `services.yaml` | UI-definitie van `cop_monitor.simulate_sample`. |
| `strings.json` & `translations/nl.json` | Nederlandse labels en foutmeldingen. |
| `brand/icon.png` | 256×256 merkicoon voor HACS. |
| `frontend/cop-monitor-*.js` | 4 zelfstandige Lovelace-kaarten met eigen `<ha-form>` visuele editors. |

---

## 3. Configuratie & Auto-detectie (`config_flow.py`)

Via **Instellingen → Apparaten & diensten → Integratie toevoegen → COP Monitor** (of later via **Configureren**) zijn alle velden instelbaar:

| Sleutel | Verplicht | Standaard | Beschrijving |
|---|---|---|---|
| `name` | Ja | `Warmtepomp` | Apparaatnaam in Home Assistant |
| `power_entity` | Ja | Auto | Elektrisch vermogen compressor/unit (**SEPEMO H2**, `W` of `kW`) |
| `buh_power_entity` | Nee | Auto | Elektrisch vermogen back-up heater / BUH (**SEPEMO H3**) |
| `aux_pump_power_entity` | Nee | — | Externe afgifte-/buffervatpomp (**SEPEMO H4**) |
| `thermal_power_entity` | Nee* | Auto | Direct thermisch vermogen (`W` of `kW`) |
| `flow_entity` | Nee* | Auto | Waterdebiet (`L/min` of `m³/h`) |
| `supply_temp_entity` | Nee* | Auto | Aanvoertemperatuur (`°C`) |
| `supply_setpoint_entity` | Nee | Auto | Gewenste aanvoertemperatuur voor Energy Integral (`°C`) |
| `return_temp_entity` | Nee* | Auto | Retourtemperatuur (`°C`) |
| `room_temp_entity` | Nee | Auto | Binnentemperatuur (`°C`) |
| `room_setpoint_entity` | Nee | Auto | Kamer setpoint (`°C`) |
| `mode_entity` | Nee | Auto | Bedrijfsmodus (`Heating`, `DHW`, `Cooling`, `Off`) |
| `defrost_entity` | Nee | Auto | Defrost-sensor (`sensor` of `binary_sensor`) |
| `silent_mode_entity` | Nee | Auto | Stille modus / fluisterstand (`sensor` of `binary_sensor`) |
| `outside_temp_entity` | Nee | Auto | Buitentemperatuur (`°C`) |
| `price_entity` | Nee | Auto | Stroomprijs (`€/kWh`) |
| `reference_model` | Nee | `daikin_altherma_3_8` | Fabrieksreferentiecurve uit `specs.py` |
| `min_power_w` | Nee | `100` W | Drempelvermogen voor actief bedrijf / standby-scheiding |
| `max_cop` | Nee | `10.0` | Bovengrens om meetpieken uit `Live COP` te filteren |
| `water_temp_compensation` | Nee | `true` | Automatische $\rho(T)\cdot c_p(T)$-correctie voor puur water |
| `fluid_heat_capacity` | Nee | `1.163` | Handmatige factor in `Wh/(L·K)` (voor bijv. glycol) |
| `max_dt_seconds` | Nee | `600` s | Maximale tijdstap tussen 2 metingen |
| `gas_price_per_m3` | Nee | `1.30` €/m³ | Referentie-gasprijs voor besparingsberekening |

*\*Vereiste: óf `thermal_power_entity`, óf alle drie de velden `flow_entity` + `supply_temp_entity` + `return_temp_entity` moeten ingevuld zijn.*

---

## 4. Entiteiten, Opslag (`Store`), WebSocket & Services

### 4.1 Sensoren (`sensor.py`)
1. `Live COP` (`{entry_id}_live_cop`) — actuele COP + alle diagnostische attributen (`thermal_power_w`, `electric_power_w`, `h2_power_w`, `buh_power_w`, `delta_t_c`, `mode`, `mode_class`, `status_since`, `carnot_cop`, `exergy_efficiency_pct`, `energy_integral_deg_min`, `last_run_simulated`).
2. `Dag-COP` (`{entry_id}_daily_cop`) — SCOP vandaag.
3. `Dag-COP H2 (zonder BUH)` (`{entry_id}_daily_cop_h2`).
4. `Dag-COP Verwarming` (`{entry_id}_daily_heating_cop`).
5. `Dag-COP Tapwater` (`{entry_id}_daily_dhw_cop`).
6. `Maand-COP` (`{entry_id}_monthly_cop`).
7. `Totaal SCOP` (`{entry_id}_total_scop`).
8. `Stookseizoen SCOP` (`{entry_id}_season_scop`) — 1 okt t/m 30 apr (H2, H3, kWh, meeturen).
9. `Dagelijks elektrisch verbruik` (`{entry_id}_daily_elec_kwh`, `energy`, `total_increasing`, `kWh`).
10. `Dagelijkse warmteopbrengst` (`{entry_id}_daily_thermal_kwh`, `energy`, `total_increasing`, `kWh`).
11. `BUH-verbruik vandaag` (`{entry_id}_daily_buh_elec_kwh`, `kWh`).
12. `Defrost-verbruik vandaag` (`{entry_id}_daily_defrost_elec_kwh`, `kWh`, attr `defrost_cycles`).
13. `Exergetisch rendement` (`{entry_id}_exergy_efficiency`, `%`, attr `carnot_cop`).
14. `Energy Integral` (`{entry_id}_energy_integral`, `°min`).
15. `Compressorstarts vandaag` (`{entry_id}_daily_compressor_starts`, attr `avg_run_minutes`).
16. `Koelrendement SEER` (`{entry_id}_total_seer`).
17. `Kosten per kWh warmte` (`{entry_id}_cost_per_kwh_heat`, `€/kWh` — bij `price_entity`).
18. `Besparing t.o.v. aardgas vandaag` (`{entry_id}_daily_gas_saving_eur`, `€` — bij `price_entity`).

### 4.2 Knoppen (`button.py`)
- **`Reset dagtellers`** — reset alle dagtotalen naar `0`.
- **`Reset alle SCOP-tellers`** — reset dag-, maand- en totaal-SCOP naar `0`.

### 4.3 `Store` & WebSocket API
- `Store(hass, 1, f"cop_monitor_{entry.entry_id}")` slaat elke 5 minuten en bij afsluiten de `1 °C`-buitentemperatuurbins, max. 450 recente scatterpunten en stookseizoentotalen op in `.storage/` (zonder de recorder-database te belasten).
- `cop_monitor/get_curve_data` levert deze data + regressie + referentiecurve direct aan de grafiekkaart.

### 4.4 Dry-run testservice (`cop_monitor.simulate_sample`)
Test Live COP, Dag-COP, SCOP en kWh-tellers zonder echte entiteiten te wijzigen (`last_run_simulated: true`).

---

## 5. De 4 Lovelace-kaarten (`frontend/`)

Alle 4 de kaarten worden automatisch geregistreerd via `add_extra_js_url(hass, f"{url}?v=3.0.0")` en hebben een eigen visuele UI-editor.

### 5.1 Status Banner (`custom:cop-monitor-banner-card`)
![Status Banner](../assets/cop-monitor-banner-card-preview.png)
- **YAML:** `type: custom:cop-monitor-banner-card`, `prefix: warmtepomp`
- **Toont:** Bedrijfsstatus, tijd sinds laatste wissel, Energy Integral (`°min`), Opname (`W` & `kWh`), Afgifte (`W` & `kWh`), COP Actueel, COP Vandaag (met doel- & buitentemp) en SCOP.

### 5.2 COP Monitor KPI-kaart (`custom:cop-monitor-card`)
![COP Monitor KPI Card](../assets/cop-monitor-card-preview.png)
- **YAML:** `type: custom:cop-monitor-card`, `title: Warmtepomp COP Monitor`, `prefix: warmtepomp`
- **Toont:** Kleurgecodeerde Live COP, Warmte vs. Stroom balk, ΔT, Buitentemp, Exergie/Carnot, Dag-COP (H2/Verwarming/Tapwater), Maand/SCOP, kWh vandaag, Kosten/Besparing en Starts/Defrost.

### 5.3 Stooklijn & Seizoen (`custom:cop-monitor-curve-card`)
![Stooklijn & Seizoen](../assets/cop-monitor-curve-card-preview.png)
- **YAML:** `type: custom:cop-monitor-curve-card`, `title: Warmtevraag versus buitentemperatuur`, `prefix: warmtepomp`
- **Toont:** Scatterpunten + trendlijnen voor **COP**, **Warmtevraag (kW)**, **Elektrisch (kW)**, **Binnentemp (°C)** en **Fabrieksreferentie (W35)**, de **Stille modus**-balk (`-8°` t/m `+18°`), het berekende **Warmteverlies bij -10 °C**, het **Bivalentiepunt** en de **Stookseizoen-samenvatting** (H2, H3, meeturen, kWh-totalen).

### 5.4 Live Warmtepompschema (`custom:cop-monitor-flow-card`)
![Live Warmtepompschema](../assets/cop-monitor-flow-card-preview.png)
- **YAML:** `type: custom:cop-monitor-flow-card`, `title: Warmtepomp Live Schema`, `prefix: warmtepomp`
- **Toont:** Buitenunit (temp, draaiende ventilator, `W`, `rps`, `A`, pers/zuig, verdamper, vloeistof), Hydrobox (`W`, aanvoer/setpoint, retour, `ΔT`, flow, pomp `%`, druk, BUH), 3-wegklep + geanimeerde leidingen richting Woning/Vloerverwarming of Tapwater (DHW), en de statuschips onderaan.
- Alle 32 sensoren worden automatisch gedetecteerd of kunnen in de visuele editor handmatig worden gekozen.

---

## 6. Officiële berekeningen & normen

### 6.1 Eenheidsnormalisatie
- `kW` → `W`: $\times 1000$
- `m³/h` → `L/min`: $\times 1000 / 60$

### 6.2 Thermisch vermogen & watercompensatie
$$Q_{\text{W}} = \dot{V}_{\text{L/min}} \times 60 \times C_{\text{eff}} \times (T_{\text{aanvoer}} - T_{\text{retour}})$$
Met `water_temp_compensation = true` op $T_{\text{gem}} = \frac{T_{\text{aanvoer}} + T_{\text{retour}}}{2}$:
$$\rho(T) \approx 1{,}0001 - 4{,}5\cdot 10^{-5} T - 3{,}7\cdot 10^{-6} T^2, \qquad c_p(T) \approx 4{,}217 - 2{,}2\cdot 10^{-3} T + 2{,}8\cdot 10^{-5} T^2$$
$$C_{\text{eff}} = \frac{\rho(T_{\text{gem}}) \cdot c_p(T_{\text{gem}})}{3{,}6}$$

### 6.3 Begrensde trapezium-energie-integratie
Voor $0 < \Delta t \le \text{max\_dt\_seconds}$ (`dt_util.now()`, lokale tijd):
$$\Delta E_{\text{kWh}} = \frac{P_{\text{vorige}} + P_{\text{huidige}}}{2} \times \frac{\Delta t}{3.600.000}$$

### 6.4 Energy Integral (graadminuten)
Tijdens actief verwarmen:
$$\text{EI}_{\text{nieuw}} = \text{clamp}\left(\text{EI}_{\text{oud}} + (T_{\text{aanvoer}} - T_{\text{aanvoer\_doel}}) \cdot \frac{\Delta t}{60},\ -300,\ +300\right)$$

### 6.5 SEPEMO H2 / H3 / H4 & SCOP / SEER
- **H2:** compressor/unit (`power_entity`)
- **H3:** H2 + BUH (`buh_power_entity`)
- **H4:** H3 + externe pompen (`aux_pump_power_entity`)
- **SCOP / SPF:** $\frac{\sum E_{\text{th, kWh}}}{\sum E_{\text{el, kWh}}}$ (nooit gemiddelde van losse COP's)
- **SEER:** bij koelen ($T_{\text{aanvoer}} < T_{\text{retour}}$) apart geteld in `total_cooling_*`.

### 6.6 Carnot-COP & Exergetisch rendement
$$\text{COP}_{\text{Carnot}} = \frac{T_{\text{aanvoer}} + 273{,}15}{T_{\text{aanvoer}} - T_{\text{buiten}}}, \qquad \eta_{\text{ex}} = \frac{\text{Live COP}}{\text{COP}_{\text{Carnot}}} \times 100\%$$

### 6.7 Warmtevraag-regressie & Bivalentiepunt
Uit de `1 °C`-temperatuurbins wordt via kleinste-kwadratenregressie de lineaire warmtevraag $Q_{\text{vraag}}(T_{\text{buiten}}) = a \cdot T_{\text{buiten}} + b$ berekend:
- **Warmteverlies bij `-10 °C`:** $Q_{\text{vraag}}(-10)$ in `kW`.
- **Bivalentiepunt:** de laagste buitentemperatuur waarvoor $Q_{\text{vraag}}(T) \le Q_{\text{max, ref}}(T)$.

### 6.8 Kosten & besparing t.o.v. aardgas
$$\text{Besparing (€)} = \left(\frac{E_{\text{th, dag}}}{8{,}8} \times \text{gasprijs}\right) - \text{dagkosten (€)}$$

---

## 7. Fabrieksspecificaties-database (`specs.py`)

Bevat EN 14511/14825 W35-referentiepunten (`-10, -7, 2, 7, 12, 15 °C`) met nominale COP en max. thermisch vermogen (`kW`) voor:
- `daikin_altherma_3_4` (4 kW · W35)
- `daikin_altherma_3_6` (6 kW · W35)
- `daikin_altherma_3_8` (8 kW · W35)
- `daikin_altherma_3_11` (11–14 kW HT · W35)
- `daikin_altherma_3_16` (16 kW HT · W35)
- `generic_w35` (algemene richtlijn)
- `none` (uit)

---

## 8. Aandachtspunten, beperkingen & tips

1. **Meetnauwkeurigheid:** Elektriciteit wordt extern gemeten (`kWh`-meters), warmte via ESPAltherma (interne Daikin-sensoren). Voor officiële ±2%-normnauwkeurigheid is een EN 1434 / MID klasse 2 ultrasone warmtemeter met Pt500-sensoren nodig.
2. **Stooklijn-opbouw:** De `Warmtevraag versus buitentemperatuur`-grafiek vult zich automatisch zodra de warmtepomp actief verwarmt (`>= min_power_w` en elke 3 min bij veranderende omstandigheden).
3. **Energie-dashboard:** Gebruik `Dagelijks elektrisch verbruik` (`kWh`) alleen als los apparaat als je `sensor.warmtepomp_energy_import` nog niet in je Energie-dashboard hebt staan (anders dubbeltelling).
