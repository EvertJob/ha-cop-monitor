# Technische Handleiding — COP Monitor (`v3.0.2`)

## Inhoudsopgave

1. [Inleiding & Overzicht](#1-inleiding--overzicht)
2. [Architectuur & Bestandsstructuur](#2-architectuur--bestandsstructuur)
3. [Configuratie & Auto-detectie (`config_flow.py`)](#3-configuratie--auto-detectie-config_flowpy)
4. [Entiteiten, Opslag (`Store`), WebSocket & Services](#4-entiteiten-opslag-store-websocket--services)
   - [4.1 Sensoren (`sensor.py`) — 24 entiteiten](#41-sensoren-sensorpy--24-entiteiten)
   - [4.2 Knoppen (`button.py`)](#42-knoppen-buttonpy)
   - [4.3 `Store` & WebSocket API](#43-store--websocket-api)
   - [4.4 Services (`simulate_sample` & `backfill_history`)](#44-services-simulate_sample--backfill_history)
5. [De 4 Lovelace-kaarten (`frontend/`)](#5-de-4-lovelace-kaarten-frontend)
   - [5.1 Status Banner (`custom:cop-monitor-banner-card`)](#51-status-banner-customcop-monitor-banner-card)
   - [5.2 COP Monitor KPI-kaart (`custom:cop-monitor-card`)](#52-cop-monitor-kpi-kaart-customcop-monitor-card)
   - [5.3 Stooklijn, Seizoen & Jaarvergelijking (`custom:cop-monitor-curve-card`)](#53-stooklijn-seizoen--jaarvergelijking-customcop-monitor-curve-card)
   - [5.4 Live Warmtepompschema (`custom:cop-monitor-flow-card`)](#54-live-warmtepompschema-customcop-monitor-flow-card)
6. [Officiële berekeningen & formules](#6-officiële-berekeningen--formules)
   - [6.1 Eenheidsnormalisatie](#61-eenheidsnormalisatie)
   - [6.2 Thermisch vermogen & watercompensatie](#62-thermisch-vermogen--watercompensatie)
   - [6.3 Begrensde trapezium-energie-integratie](#63-begrensde-trapezium-energie-integratie)
   - [6.4 Energy Integral (graadminuten)](#64-energy-integral-graadminuten)
   - [6.5 SEPEMO H2 / H3 / H4, COP, SCOP & SEER](#65-sepemo-h2--h3--h4-cop-scop--seer)
   - [6.6 Carnot-COP & Exergetisch rendement](#66-carnot-cop--exergetisch-rendement)
   - [6.7 Warmtevraag-regressie & Bivalentiepunt](#67-warmtevraag-regressie--bivalentiepunt)
   - [6.8 Warmteverliescoëfficiënt (`W/K`)](#68-warmteverliescoëfficiënt-wk)
   - [6.9 Graaddagen (`Kd`) & Verbruik per graaddag (`kWh/Kd`)](#69-graaddagen-kd--verbruik-per-graaddag-kwhkd)
   - [6.10 Defrost-verlies, Tapwater-aandeel & Gemiddelde looptijd](#610-defrost-verlies-tapwater-aandeel--gemiddelde-looptijd)
   - [6.11 Kosten & besparing t.o.v. aardgas](#611-kosten--besparing-tov-aardgas)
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
| `manifest.json` | Domein `cop_monitor`, `after_dependencies: ["frontend", "http"]`. |
| `const.py` | Configuratiesleutels, standaardwaarden, `CARD_VERSION = "3.0.2"` en service-constanten. |
| `specs.py` | Fabrieksreferentiecurves (EN 14511 / EN 14825 W35) voor Daikin Altherma 3 (incl. `EHVX08S23EJ6V`) & generieke richtlijn. |
| `calculator.py` | Pure rekenmodule (`CopCalculator`) voor normalisatie, $\rho(T)\cdot c_p(T)$, trapezium-integratie, Energy Integral, SEPEMO H2/H3/H4, Carnot/exergie, warmteverlies `W/K`, graaddagen, defrost-verlies, tapwater-aandeel, regressie en seizoensopbouw. |
| `__init__.py` | `CopMonitorCoordinator`, event-listeners, middernacht-timer (`00:00` lokale tijd), `Store`-opslag, WebSocket-API (`cop_monitor/get_curve_data` & `cop_monitor/get_period_stats`), services (`simulate_sample` & `backfill_history`) en JS-registratie. |
| `config_flow.py` | Config Flow + Options Flow met automatische sensor-suggesties (`_suggest_entities`). |
| `sensor.py` | Alle 24 sensor-entiteiten + `RestoreEntity`-herstel over herstarts en middernacht. |
| `button.py` | 2 reset-knoppen (*Reset dagtellers* en *Reset alle SCOP-tellers*). |
| `services.yaml` | UI-definitie van `cop_monitor.simulate_sample` en `cop_monitor.backfill_history`. |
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
| `reference_model` | Nee | `daikin_altherma_3_8` | Fabrieksreferentiecurve uit `specs.py` (incl. `daikin_ehvx08s23ej6v`) |
| `min_power_w` | Nee | `100` W | Drempelvermogen voor actief bedrijf / standby-scheiding |
| `max_cop` | Nee | `10.0` | Bovengrens om meetpieken uit `Live COP` te filteren |
| `water_temp_compensation` | Nee | `true` | Automatische $\rho(T)\cdot c_p(T)$-correctie voor puur water |
| `fluid_heat_capacity` | Nee | `1.163` | Handmatige factor in `Wh/(L·K)` (voor bijv. glycol) |
| `max_dt_seconds` | Nee | `600` s | Maximale tijdstap tussen 2 metingen |
| `gas_price_per_m3` | Nee | `1.30` €/m³ | Referentie-gasprijs voor besparingsberekening |

*\*Vereiste: óf `thermal_power_entity`, óf alle drie de velden `flow_entity` + `supply_temp_entity` + `return_temp_entity` moeten ingevuld zijn.*

---

## 4. Entiteiten, Opslag (`Store`), WebSocket & Services

### 4.1 Sensoren (`sensor.py`) — 24 entiteiten

1. `Live COP` (`{entry_id}_live_cop`) — actuele COP + diagnostische attributen (`thermal_power_w`, `electric_power_w`, `h2_power_w`, `buh_power_w`, `aux_pump_power_w`, `delta_t_c`, `mode`, `mode_class`, `status_since`, `outside_temp_c`, `room_temp_c`, `carnot_cop`, `exergy_efficiency_pct`, `energy_integral_deg_min`, `last_run_simulated`, `daily_heating_cop`, `daily_dhw_cop`).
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
16. `Gemiddelde looptijd per start` (`{entry_id}_avg_run_minutes`, `min`, attr `starts_today`, `active_minutes_today`).
17. `Warmteverliescoëfficiënt` (`{entry_id}_heat_loss_w_per_k`, `W/K`, attr `estimated_loss_at_minus10_kw`, `sample_degree_hours`).
18. `Graaddagen vandaag` (`{entry_id}_heating_degree_days`, `Kd`, attr `avg_outside_temp_c`, `kwh_per_degree_day`).
19. `Verbruik per graaddag` (`{entry_id}_kwh_per_degree_day`, `kWh/Kd`).
20. `Defrost-verlies` (`{entry_id}_defrost_loss_pct`, `%`, attr `defrost_minutes_today`, `defrost_elec_kwh`, `defrost_elec_pct`, `defrost_cycles_today`).
21. `Tapwater-aandeel vandaag` (`{entry_id}_dhw_share_pct`, `%`, attr `dhw_elec_share_pct`, `heating_elec_share_pct`, `dhw_thermal_share_pct`, `heating_thermal_share_pct`).
22. `Koelrendement SEER` (`{entry_id}_total_seer`).
23. `Kosten per kWh warmte` (`{entry_id}_cost_per_kwh_heat`, `€/kWh` — bij `price_entity`).
24. `Besparing t.o.v. aardgas vandaag` (`{entry_id}_daily_gas_saving_eur`, `€` — bij `price_entity`).

### 4.2 Knoppen (`button.py`)
- **`Reset dagtellers`** — reset alle dagtotalen naar `0`.
- **`Reset alle SCOP-tellers`** — reset dag-, maand- en totaal-SCOP naar `0`.

### 4.3 `Store` & WebSocket API
- `Store(hass, 1, f"cop_monitor_{entry.entry_id}")` slaat elke 5 minuten en bij afsluiten de `1 °C`-buitentemperatuurbins, max. 450 recente scatterpunten, stookseizoentotalen en warmteverlies-accumulatoren op in `.storage/`.
- **`cop_monitor/get_curve_data`**: levert alle bins, scatterpunten, lineaire regressie, bivalentiepunt, referentiecurve en stookseizoendata aan `cop-monitor-curve-card`.
- **`cop_monitor/get_period_stats`**: haalt uurlijkse Recorder Long-Term Statistics (LTS) op voor de gekozen periode (`season`, `30d`, `month`, `year` of `custom` met `start_date`/`end_date`) en vergelijkt deze automatisch met exact dezelfde periode **1 jaar eerder** (COP, stroomverbruik, warmteopbrengst, gemiddelde buitentemperatuur en `kWh/Kd`).

### 4.4 Services (`simulate_sample` & `backfill_history`)

#### `cop_monitor.simulate_sample` (dry-run test)
Test Live COP, Dag-COP, SCOP en kWh-tellers zonder echte entiteiten te wijzigen (`last_run_simulated: true`).

```yaml
action: cop_monitor.simulate_sample
data:
  power_w: 1450
  thermal_power_w: 5800
  duration_seconds: 300
  mode: Heating
```

#### `cop_monitor.backfill_history` (historische backfill)
Reconstrueert historische uurstatistieken uit de Home Assistant Recorder (`power_entity`, `thermal_power_entity` / `flow` + `ΔT`, `buh_power_entity`, `outside_temp_entity`) voor maximaal `3650` dagen terug en schrijft de uurlijkse `mean`- en `sum`-statistieken weg naar de Long-Term Statistics van Home Assistant (`live_cop`, `daily_elec_kwh`, `daily_thermal_kwh`, `heat_loss_w_per_k`, `kwh_per_degree_day`, `heating_degree_days`). Ook worden `temp_bins` en stookseizoentotalen indien gewenst aangevuld.

```yaml
action: cop_monitor.backfill_history
data:
  days: 365
  write_curve_bins: true
```

---

## 5. De 4 Lovelace-kaarten (`frontend/`)

Alle 4 de kaarten worden automatisch geregistreerd via `add_extra_js_url(hass, f"{url}?v=3.0.2")` en hebben een eigen visuele UI-editor.

### 5.1 Status Banner (`custom:cop-monitor-banner-card`)
![Status Banner](../assets/cop-monitor-banner-card-preview.png)
- **YAML:** `type: custom:cop-monitor-banner-card`, `prefix: warmtepomp`
- **Toont:** Bedrijfsstatus, tijd sinds laatste wissel, Energy Integral (`°min`), Opname (`W` & `kWh`), Afgifte (`W` & `kWh`), COP Actueel, COP Vandaag (met doel- & buitentemp) en SCOP.

### 5.2 COP Monitor KPI-kaart (`custom:cop-monitor-card`)
![COP Monitor KPI Card](../assets/cop-monitor-card-preview.png)
- **YAML:** `type: custom:cop-monitor-card`, `title: Warmtepomp COP Monitor`, `prefix: warmtepomp`
- **Toont:** Kleurgecodeerde Live COP, Warmte vs. Stroom balk, ΔT, Buitentemp, Exergie/Carnot, Dag-COP (H2/Verwarming/Tapwater), Maand/SCOP, kWh vandaag, Kosten/Besparing en Starts/Defrost.

### 5.3 Stooklijn, Seizoen & Jaarvergelijking (`custom:cop-monitor-curve-card`)
![Stooklijn & Seizoen Dynamisch](../assets/cop-monitor-curve-card-dynamic.jpg)
![Periode & Vergelijking met vorig jaar](../assets/cop-monitor-period-compare.jpg)
- **YAML:** `type: custom:cop-monitor-curve-card`, `title: Warmtevraag versus buitentemperatuur`, `prefix: warmtepomp`
- **Interactieve grafiek:**
  - **Klikbare legenda-pills:** Zet **COP**, **Warmtevraag (kW)**, **Elektrisch (kW)**, **Binnentemp (°C)**, **Fabrieksref. (W35)** en **Meetpunten** afzonderlijk aan/uit.
  - **Dynamische assen & zoom:** Linker Y-as schaalt automatisch op de actieve reeksen; rechter Y-as past zich aan de gemeten binnentemperaturen aan. Met **Zoom actief bereik** zoom je direct in op het daadwerkelijk gemeten buitentemperatuurbereik.
  - **Hover-tooltip & crosshair:** Beweeg met muis of vinger over de grafiek om per `1 °C`-bin de exacte COP, fabrieksreferentie, warmtevraag, elektrisch vermogen en binnentemperatuur te zien.
- **Stookseizoen & Jaarvergelijking (YoY):**
  - Stille-modus-balk (`-8°` t/m `+18°`), **Warmteverlies bij `-10 °C`**, **Bivalentiepunt** en **Stookseizoen SCOP (H2 & H3)**.
  - **Periodekiezer:** `Stookseizoen`, `30 dagen`, `Deze maand`, `Dit jaar` of `Aangepast` (met `Van`/`t/m` datumkiezers) met automatische **vergelijking t.o.v. vorig jaar** voor Gem. COP, Stroomverbruik, Warmteopbrengst en `kWh / Graaddag`.

### 5.4 Live Warmtepompschema (`custom:cop-monitor-flow-card`)
![Live Warmtepompschema](../assets/cop-monitor-flow-card-preview.png)
- **YAML:** `type: custom:cop-monitor-flow-card`, `title: Warmtepomp Live Schema`, `prefix: warmtepomp`
- **Toont:** Buitenunit (temp, draaiende ventilator, `W`, `rps`, `A`, pers/zuig, verdamper, vloeistof), Hydrobox (`W`, aanvoer/setpoint, retour, `ΔT`, flow, pomp `%`, druk, BUH), 3-wegklep + geanimeerde leidingen richting Woning/Vloerverwarming of Tapwater (DHW), en statuschips onderaan.

---

## 6. Officiële berekeningen & formules

> 🧮 **[Interactieve Rekenmachine openen](https://evertjob.github.io/ha-cop-monitor/)** — vul direct je eigen waarden in en bekijk live de ingevulde formules en uitkomsten.

### 6.1 Eenheidsnormalisatie

```math
P_{\text{W}} = P_{\text{kW}} \times 1000, \qquad \dot{V}_{\text{L/min}} = \frac{\dot{V}_{\text{m}^3/\text{h}} \times 1000}{60}
```

### 6.2 Thermisch vermogen & watercompensatie

```math
Q_{\text{W}} = \dot{V}_{\text{L/min}} \times 60 \times C_{\text{eff}} \times (T_{\text{aanvoer}} - T_{\text{retour}})
```

Met `water_temp_compensation = true` op de gemiddelde watertemperatuur (begrensd op 0–90 °C):

```math
T_{\text{gem}} = \frac{T_{\text{aanvoer}} + T_{\text{retour}}}{2}
```

```math
\rho(T) \approx 1{,}0001 - 4{,}5\cdot 10^{-5} T - 3{,}7\cdot 10^{-6} T^2, \qquad c_p(T) \approx 4{,}217 - 2{,}2\cdot 10^{-3} T + 2{,}8\cdot 10^{-5} T^2
```

```math
C_{\text{eff}} = \frac{\rho(T_{\text{gem}}) \cdot c_p(T_{\text{gem}})}{3{,}6}\ \left[\frac{\text{Wh}}{\text{L}\cdot\text{K}}\right]
```

Bij een glycolmengsel kan `water_temp_compensation` uitgeschakeld worden en geldt handmatig `fluid_heat_capacity` (standaard `1.163 Wh/(L·K)`).

### 6.3 Begrensde trapezium-energie-integratie
Voor $0 < \Delta t \le \text{max-dt}$ (`dt_util.now()`, lokale tijd):

```math
\Delta E_{\text{kWh}} = \frac{P_{\text{vorige}} + P_{\text{huidige}}}{2} \times \frac{\Delta t}{3.600.000}
```

Bij gaten groter dan `max_dt_seconds` (bijv. na herstart of sensoruitval) wordt het gat overgeslagen om spookverbruik te voorkomen.

### 6.4 Energy Integral (graadminuten)
Tijdens actief verwarmen (`mode_class == "heating"` en elektrisch vermogen $\ge$ `min_power_w`):

```math
\text{EI}_{\text{nieuw}} = \text{clamp}\left(\text{EI}_{\text{oud}} + (T_{\text{aanvoer}} - T_{\text{doel}}) \cdot \frac{\Delta t}{60},\ -300,\ +300\right)\ \left[\text{°min}\right]
```

Wanneer de warmtepomp in rust/idle is, wordt de Energy Integral gereset naar `0 °min`.

### 6.5 SEPEMO H2 / H3 / H4, COP, SCOP & SEER
- **H2:** compressor/unit (`power_entity`)
- **H3:** H2 + BUH (`buh_power_entity`)
- **H4:** H3 + externe pompen (`aux_pump_power_entity`)
- **Live COP** (mits niet in defrost, elektrisch vermogen $\ge$ `min_power_w` en `0.1 ≤ COP ≤ max_cop`):

```math
\text{COP}_{\text{live}} = \frac{Q_{\text{W}}}{P_{\text{el, totaal}}}
```

- **SCOP / SPF (Dag, Maand, Totaal, Seizoen) & SEER (bij actief koelen wanneer `T_aanvoer < T_retour`):**

```math
\text{SCOP} = \frac{\sum E_{\text{th, kWh}}}{\sum E_{\text{el, kWh}}}, \qquad \text{SEER} = \frac{\sum E_{\text{koel, th, kWh}}}{\sum E_{\text{koel, el, kWh}}}
```

(altijd gewogen over de totale energie, nooit een ongewogen gemiddelde van losse COP-metingen).

### 6.6 Carnot-COP & Exergetisch rendement

```math
\text{COP}_{\text{Carnot}} = \frac{T_{\text{aanvoer}} + 273{,}15}{T_{\text{aanvoer}} - T_{\text{buiten}}}, \qquad \eta_{\text{ex}} = \frac{\text{COP}_{\text{live}}}{\text{COP}_{\text{Carnot}}} \times 100\%
```

### 6.7 Warmtevraag-regressie & Bivalentiepunt
Uit alle `1 °C`-buitentemperatuurbins (minimaal 3 bins) wordt via kleinste-kwadratenregressie de lineaire warmtevraag bepaald:

```math
Q_{\text{vraag}}(T_{\text{buiten}}) = a \cdot T_{\text{buiten}} + b
```

```math
a = \frac{\sum (T_i - \bar{T})(Q_i - \bar{Q})}{\sum (T_i - \bar{T})^2}, \qquad b = \bar{Q} - a \cdot \bar{T}
```

- **Warmteverlies bij `-10 °C`:** $Q_{\text{vraag}}(-10) = \max(0,\ -10a + b)$ in `kW`.
- **Bivalentiepunt:** de laagste buitentemperatuur $T \in [-15, 14]$ °C waarvoor de warmtevraag $\le$ het maximale fabrieksvermogen volgens `specs.py`.

### 6.8 Warmteverliescoëfficiënt (`W/K`)
Tijdens actief verwarmen (niet-gesimuleerd) bij `T_kamer − T_buiten ≥ 3,0 K` wordt tijdgewogen geïntegreerd over het stookseizoen:

```math
H_{\text{verlies}} = \frac{\sum (Q_{\text{W}} \cdot \Delta t)}{\sum ((T_{\text{kamer}} - T_{\text{buiten}}) \cdot \Delta t)}\ \left[\frac{\text{W}}{\text{K}}\right]
```

De bijbehorende schatting bij `-10 °C` (t.o.v. `20 °C` binnen, $\Delta T = 30$ K) is:

```math
Q_{-10\text{ °C, schatting}} = \frac{H_{\text{verlies}} \times 30}{1000}\ [\text{kW}]
```

### 6.9 Graaddagen (`Kd`) & Verbruik per graaddag (`kWh/Kd`)
De tijdgewogen gemiddelde buitentemperatuur vandaag is:

```math
\bar{T}_{\text{buiten, dag}} = \frac{\sum (T_{\text{buiten}} \cdot \Delta t)}{\sum \Delta t}
```

Daaruit volgen de verwarmingsgraaddagen (referentie `18 °C`):

```math
\text{HDD}_{\text{dag}} = \max(0,\ 18{,}0 - \bar{T}_{\text{buiten, dag}})\ [\text{Kd}]
```

En het genormaliseerde verwarmingsverbruik per graaddag (indien $\text{HDD}_{\text{dag}} \ge 0{,}5$ Kd):

```math
\text{Verbruik per graaddag} = \frac{E_{\text{el, verwarming, dag}}}{\text{HDD}_{\text{dag}}}\ \left[\frac{\text{kWh}}{\text{Kd}}\right]
```

### 6.10 Defrost-verlies, Tapwater-aandeel & Gemiddelde looptijd

```math
\text{Defrost-verlies (tijd)} = \frac{t_{\text{defrost, dag}}}{t_{\text{actief, dag}}} \times 100\%, \qquad \text{Defrost (stroom)} = \frac{E_{\text{el, defrost, dag}}}{E_{\text{el, totaal, dag}}} \times 100\%
```

```math
\text{Tapwater-aandeel (stroom)} = \frac{E_{\text{el, DHW, dag}}}{E_{\text{el, verwarming, dag}} + E_{\text{el, DHW, dag}}} \times 100\%, \qquad \text{Tapwater (warmte)} = \frac{E_{\text{th, DHW, dag}}}{E_{\text{th, totaal, dag}}} \times 100\%
```

```math
\text{Gemiddelde looptijd per start} = \frac{t_{\text{actief, dag}} / 60}{\text{Compressorstarts vandaag}}\ [\text{min}]
```

### 6.11 Kosten & besparing t.o.v. aardgas
Met referentie `8,8 kWh` nuttige warmte per m³ aardgas (HR-ketel):

```math
\text{Kosten per kWh warmte} = \frac{\text{Dagkosten (€)}}{E_{\text{th, dag}}}\ \left[\frac{\text{€}}{\text{kWh}}\right]
```

```math
\text{Besparing (€)} = \left(\frac{E_{\text{th, dag}}}{8{,}8} \times \text{gasprijs (€/m}^3\text{)}\right) - \text{Dagkosten (€)}
```

---

## 7. Fabrieksspecificaties-database (`specs.py`)

Bevat EN 14511/14825 W35-referentiepunten (`-10, -7, 2, 7, 12, 15 °C`) met nominale COP en max. thermisch vermogen (`kW`) voor:
- `daikin_altherma_3_4` — Daikin Altherma 3 (4 kW · W35)
- `daikin_altherma_3_6` — Daikin Altherma 3 (6 kW · W35)
- `daikin_altherma_3_8` — Daikin Altherma 3 (8 kW · W35)
- `daikin_ehvx08s23ej6v` — Daikin Altherma 3 R F (`EHVX08S23EJ6V` · 8 kW · W35):
  `-10 °C: 2.45 (6.50 kW)`, `-7 °C: 2.74 (7.28 kW)`, `2 °C: 3.50 (7.80 kW)`, `7 °C: 4.60 (7.50 kW)`, `12 °C: 5.30 (8.00 kW)`, `15 °C: 5.80 (8.30 kW)`
- `daikin_altherma_3_11` — Daikin Altherma 3 H HT (11–14 kW · W35)
- `daikin_altherma_3_16` — Daikin Altherma 3 H HT (16 kW · W35)
- `generic_w35` — Algemene Lucht-Water richtlijn (W35)
- `none` — Geen referentiecurve

---

## 8. Aandachtspunten, beperkingen & tips

1. **Meetnauwkeurigheid:** Elektriciteit wordt bij voorkeur extern gemeten via een kWh-meter, warmte via ESPAltherma of een externe warmtemeter. Voor officiële ±2%-normnauwkeurigheid is een EN 1434 / MID klasse 2 ultrasone warmtemeter met Pt500-sensoren nodig.
2. **Stooklijn-opbouw:** De grafiek vult zich automatisch zodra de warmtepomp actief verwarmt (vermogen $\ge$ `min_power_w`, elke 3 min bij veranderende omstandigheden), of met terugwerkende kracht via `cop_monitor.backfill_history`.
3. **Energie-dashboard:** Gebruik `Dagelijks elektrisch verbruik` (`kWh`) alleen als los apparaat in het Home Assistant Energie-dashboard als je hoofdkWh-meter er nog niet in staat (anders dubbeltelling).
