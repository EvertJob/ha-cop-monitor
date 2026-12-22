---
title: "[IDEE] Thermische Batterij & COP-gewogen Dynamische Prijs-Optimizer (EPEX + PV + Easee)"
labels: ["idea", "home-assistant", "heatpump", "energy", "architecture"]
status: "Concept / Backlog"
complexity: "Hoog"
priority: "High"
---

# 💡 [IDEE] Thermische Batterij & COP-gewogen Dynamische Prijs-Optimizer (EPEX + PV + Easee)

## 1. Samenvatting & Doelstelling
Een warmtepomp met vloerverwarming en een tapwaterboiler (DHW) vormt een natuurlijke **thermische batterij**. Veel dynamische energie-automatiseringen sturen echter naïef op alleen de goedkoopste **stroomprijs (€/kWh)**, waardoor een warmtepomp 's nachts bij lage buitentemperatuur (lagere COP) of op een ongunstige aanvoertemperatuur draait — en per geleverde kWh warmte alsnog duurder uit is.

**Doelstelling:** Optimaliseer zowel **ruimteverwarming** (via een stabiele, lichte stooklijn-offset van `±1,5 à 2,0 °C`) als **DHW-opwarming** op basis van de **laagste verwachte warmteprijs**:

```math
\text{Warmteprijs}(t) = \frac{\text{Stroomprijs}(t)}{\widehat{\text{COP}}(T_{\text{buiten}}(t), T_{\text{aanvoer}})}
```

Hiermee worden dure piekuren (17:00–21:00) overbrugd, PV-overschot benut zonder dat de **3-fase Easee-lader (met Equalizer)** en de warmtepomp tegen elkaar in gaan "dansen", en blijft de compressor binnen veilige thermodynamische grenzen zonder pendelen. Alle aansturing loopt via de **éne centrale schrijflaag**:

```text
effectieve_offset = clamp(basis_autotuner_offset + prijs_optimizer_offset, min=-3.5, max=+3.5)
```

---

## 2. Architectuur & Workflow

```mermaid
flowchart TD
    A["EPEX Day-Ahead Prijzen<br/>(Nordpool / ENTSO-E / Tibber)"] --> D["Prijs-Optimizer Engine<br/>(Shadow / Actief)"]
    B["Weersverwachting T_buiten(t)<br/>+ Zoninstraling + Wind"] --> D
    C["COP Monitor v3.2.0<br/>(1°C COP-bins, W/K, kWh/Kd, EI)"] --> D
    E["Easee + Equalizer (3-fase)<br/>& PV-overschot / P1-ruimte"] --> D

    D -->|"Warmteprijs(t) = Prijs(t) / COP_hat(t)"| F{"Prioriteit & State Machine"}
    F -->|"Goedkoop / PV >= 1.8 kW"| G["BOOST: prijs_optimizer_offset = +1.5..+2.0 °C<br/>(of DHW indien EV-marge OK)"]
    F -->|"Normaal"| H["NOMINAL: prijs_optimizer_offset = 0.0 °C"]
    F -->|"Duur piekuur & T_kamer > T_min"| I["COAST: prijs_optimizer_offset = -1.5..-2.0 °C<br/>/ DHW uitstellen"]

    G --> J["Centrale Schrijflaag & Guards<br/>clamp(basis + prijs, -3.5, +3.5)<br/>Min. 30m hold · 20m lockout · T_kamer guard"]
    H --> J
    I --> J
    J --> K["Daikin Altherma 3 R F<br/>(EHVX08S23EJ6V)"]
```

---

## 3. Technische & Functionele Uitwerking (De 10 Facetten)

### 3.1 Thermodynamica & Hardware-veiligheid
- **Hardware-veiligheid gaat altijd boven prijs:** Defrost (`sensor.defrost_operation`), legionellarun, vorstbeveiliging (`sensor.vries_beveiliging`) en `T_kamer < T_min` pauzeren of overrulen elke `COAST`- of uitstel-actie onmiddellijk.
- **Compressor-levensduur (anti-pendel):** Elke moduswissel (`BOOST` ↔ `NOMINAL` ↔ `COAST`) heeft een minimale houd-tijd van **30 minuten** en een minimale compressordraaitijd van **20 minuten** (bewaakt i.c.m. `binary_sensor.warmtepomp_pendel_detectie`).
- **Stooklijn-offset i.p.v. kamersetpoint:** Vanwege de grote thermische traagheid van vloerverwarming (3–6 uur) stuurt de optimizer **primair op een lichte stooklijn-offset (`±1,5 à 2,0 °C`)**. De Daikin moduleert daardoor rustig zonder de vloer te laten doorschieten (overshoot).
- **COP-weging bij boost:** Een offset van `+2,0 °C` verlaagt de COP licht (~4–5%). Omdat $\widehat{\text{COP}}(T_{\text{buiten}}(t), T_{\text{aanvoer}})$ in de noemer zit, wordt alleen geboost wanneer de prijswinst groter is dan dit rendementsverlies.

### 3.2 Energie- & Financieel Management
- **3-fase Load Balancing (Easee + Equalizer):** De Easee Equalizer bewaakt hardwarematig de hoofdzekering per fase via P1/HAN. Om te voorkomen dat HA en de Equalizer tegen elkaar in gaan "dansen", geldt een strikte vermogenshiërarchie:
  1. **Comfort & vorstbeveiliging** (`T_kamer < T_min`)
  2. **Urgente DHW** (`T_boiler < T_dhw_min`, bijv. `< 36 °C`)
  3. **PV-overschot (< 4,1 kW vs. ≥ 4,1 kW):** Een 3-fase Easee-lader vereist minimaal `6 A` per fase (`~4,1 kW`, configureerbaar via `input_number` voor installaties met 1/3-fase schakeling). Onder `4,1 kW` gaat PV-overschot (vanaf `1,8 kW` 5-min gemiddelde export) **zonder concurrentie** naar een DHW-run of stooklijn-boost. Boven `4,1 kW` krijgt de EV voorrang (tenzij expliciet `DHW-prioriteit` aan staat).
- **Verwachte opbrengst:** 10–20% besparing op elektriciteitskosten voor verwarming & tapwater door piekuren (`17:00–21:00`) te mijden en terugleverkosten te beperken.

### 3.3 Data, Sensoren & Integraties (Benodigde Entities)
- **COP Monitor (`v3.2.0`):** `sensor.warmtepomp_live_cop`, `sensor.warmtepomp_verbruik_per_graaddag` (`kWh/Kd`), `sensor.warmtepomp_warmteverliescoefficient` (`W/K`), `sensor.warmtepomp_live_kosten_per_kwh_warmte`, `binary_sensor.warmtepomp_pendel_detectie`, WebSocket `cop_monitor/get_curve_data` (`1 °C`-bins).
- **Daikin & Klimaat:** `climate.altherma_climatecontrol`, `sensor.altherma_climatecontrol_room_temperature`, `sensor.watertanktemperature`, `sensor.defrost_operation`, `sensor.vries_beveiliging`.
- **Easee & Net:** `sensor.*_easee_power`, `sensor.*_easee_status`, Equalizer fasestromen (`L1/L2/L3`), P1 netto import/export (`W`).
- **Energie & Weer:** EPEX day-ahead prijssensor (`Nordpool` / `ENTSO-E` / `Tibber`), `weather.*` (`hourly` forecast met $T_{\text{buiten}}$, zoninstraling/`W/m²` en windsnelheid/`m/s`).
- **Datakwaliteit:** P1/PV-vermogens worden afgevlakt met een **3–5 min voortschrijdend gemiddelde**; `unknown`/`unavailable` states triggeren directe fallback naar `0.0 °C` offset.

### 3.4 Logica, Algoritme & Besturing (Pseudocode / State Machine)
```python
# 1. Warmteprijs per toekomstig uur t:
#    cop_hat = lookup_bin_cop(T_buiten(t)) or interpolate_spec("daikin_ehvx08s23ej6v", T_buiten(t))
#    warmteprijs(t) = stroomprijs(t) / max(1.5, cop_hat)

# 2. Anti-Dans Hysterese (Easee + Equalizer vs. DHW):
#    - DHW PV-boost start ALLEEN als:
#        gem_netto_export_5min >= 1800 W
#        AND gem_netto_export_5min < input_number.ev_min_power_w (default 4100 W, of ev_status != 'charging')
#        AND tijd_sinds_laatste_ev_of_dhw_wissel >= 20 min  # Lockout-timer
#    - DHW PV-boost stopt pas als:
#        gem_netto_import_3min > 500 W AND huidige_dhw_looptijd >= 20 min
#    - Een lopende DHW-cyclus wordt NOOIT afgebroken doordat de EV inplugt;
#      de Easee Equalizer regelt de EV-laadstroom tijdelijk terug.

# 3. Ruimteverwarming (State Machine met centrale schrijflaag):
#    Als defrost OR legionella OR vriesbeveiliging OR T_kamer < T_min:
#        prijs_optimizer_offset = 0.0
#    Anders als T_kamer >= T_max:
#        prijs_optimizer_offset = -2.0
#    Anders als state_hold_minutes < 30:
#        behoud huidige prijs_optimizer_offset
#    Anders als warmteprijs_nu <= p25(komende_12u) AND max(komende_6u) > 1.35 * warmteprijs_nu:
#        prijs_optimizer_offset = +1.5  # (max +2.0 °C)
#    Anders als warmteprijs_nu >= p80(komende_12u) AND T_kamer > (T_doel - 0.3):
#        prijs_optimizer_offset = -1.5  # (min -2.0 °C)
#    Anders:
#        prijs_optimizer_offset = 0.0
#
#    # Eén centrale schrijflaag:
#    effectieve_offset = clamp(basis_autotuner_offset + prijs_optimizer_offset, -3.5, +3.5)
```

### 3.5 Fail-Safes & Fallback-mechanismes
- **Prijs-API of internet uitval:** `prijs_optimizer_offset` valt direct terug op `0.0 °C`.
- **Home Assistant crash:** De Daikin Altherma blijft lokaal draaien op zijn eigen interne weersafhankelijke stooklijn; omdat alleen een milde offset (`±1,5 à 2,0 °C`, hard geclampt op `±3,5 °C`) wordt geschreven, is er nooit risico op bevriezing of oververhitting.
- **Handmatige override:** Zodra de bewoner handmatig de thermostaat of DHW wijzigt, gaat de optimizer 2 uur in `MANUAL_OVERRIDE`.
- **Hardware-laag:** De Easee Equalizer bewaakt altijd onafhankelijk van HA de hoofdzekering.

### 3.6 Visualisatie & UX (Dashboard concept)
- **Dagelijkse gebruiker:** Compacte status-chip (`Boost +1,5 °C`, `Nominaal`, `Coast -1,5 °C`, `DHW-PV`, `Override`), een prioriteitsschakelaar (`EV eerst` / `DHW eerst`) en een comfortbandbreedte-slider (`T_min` / `T_max`).
- **Beheerder-telemetrie (ApexCharts / Plotly):** 24u-grafiek met Stroomprijs (`€/kWh`) vs. berekende **Warmteprijs (`€/kWh warmte`)**, `prijs_optimizer_offset`, `effectieve_offset`, Easee-laadvermogen en DHW-blokken.

### 3.7 Dataretentie & Succesmeting (KPI's & Genormaliseerde A/B-Evaluatie)
- **Opslag in LTS:** `warmteprijs_live`, `prijs_optimizer_offset`, `effectieve_offset`, `optimizer_state` en `cop_monitor` tellers (`kWh/Kd`, `kosten_per_kwh_warmte`).
- **Genormaliseerde A/B-evaluatie (2×14 dagen):** Vergelijk 14 dagen **Shadow Mode** met 14 dagen actieve sturing genormaliseerd op:
  1. **Graaddagen (`kWh/Kd` en `€/Kd`)** uit `cop_monitor`
  2. **Zoninstraling (`W/m²`)** (passieve zonnewinst via ramen)
  3. **Windsnelheid (`m/s`)** (ventilatie-/infiltratieverlies)
  Alleen dagen binnen vergelijkbare weer-bins worden tegen elkaar afgezet om vertekening door één milde week te voorkomen.

### 3.8 Schaalbaarheid & Onderhoud
- Opgezet volgens het **Shadow Mode eerst**-principe (minimaal 14 dagen logging vóór actieve sturing).
- Modulaire scheiding tussen de snelle `Prijs-Optimizer` (RFC-001), de trage `Stooklijn-Autotuner` (RFC-002) en de éne centrale schrijflaag.

### 3.9 Afhankelijkheden & Randvoorwaarden
- `cop_monitor` (`v3.2.0` of hoger) met gevulde `1 °C`-bins.
- Werkende `Easee` + `Equalizer` integratie, P1-meter, dynamische prijsintegratie (`Nordpool` / `ENTSO-E` / `Tibber`) en uurlijkse weersverwachting incl. zoninstraling en wind.
- Beschrijfbare stooklijn-/watertemperatuur-offset op de Daikin Altherma.

### 3.10 Bestaande Oplossingen & Hergebruik (Adopt / Extend / Build)
- **Adopt:** `Nordpool`/`ENTSO-E`/`Tibber` (prijzen), `Easee Equalizer` (lokale hardware-load-balancing), optioneel `EMHASS` als externe LP-solver.
- **Extend:** **`cop_monitor` (`v3.2.0`)** levert al `1 °C`-COP-bins, `Live kosten per kWh warmte`, `kWh/Kd` en `Pendel-detectie`.
- **Build:** De centrale schrijflaag (`clamp(basis + prijs, -3.5, +3.5)`), de 20-min anti-dans lockout tussen Easee en DHW, en de 14-daagse Shadow Mode advies-sensor.

---

## 4. Randgevallen (Edge Cases) & Risico's
- **Zomer-/wintertijd (23u/25u dag):** Gebruik altijd timezone-aware `datetime`-objecten bij het indexeren van EPEX-prijzen.
- **1-fase vs. 3-fase Easee schakeling:** Wanneer de Easee terug kan schakelen naar 1-fase (`~1,4 kW` min.), moet de `4,1 kW`-drempel via `input_number.ev_min_power_w` aanpasbaar zijn.
- **Zonnige winterdag:** Hoge zoninstraling verwarmt de woonkamer passief; de harde `T_max`-guard moet een actieve `BOOST` direct afbreken zodra `T_kamer >= T_max`.
- **Plotse vorst na milde middag:** Bij snelle daling onder `0 °C` mag `COAST` niet te diep zakken; `T_min` wordt bij vorst automatisch strakker gezet.

## 5. Uitwerkingsplan (Taken voor later)
- [ ] Fase 0: Centrale schrijflaag (`effectieve_offset`) en Shadow Mode entiteiten aanmaken.
- [ ] Fase 1: Evaluatie bestaande tooling & testen schrijftoegang Daikin offset / DHW + Easee sensoren.
- [ ] Fase 2: Shadow Mode draaien (min. 14 dagen) + genormaliseerde `€/Kd`-baseline meten.
- [ ] Fase 3: Actieve sturing inschakelen met 30m hold-time, 20m Easee/DHW lockout en failsafes.
- [ ] Fase 4: Genormaliseerde A/B-analyse (`kWh/Kd`, zon, wind) & dashboard finetunen.

## 6. Open Vragen & Beslispunten
1. Via welke entiteit/koppeling wordt de stooklijn-offset op jouw Daikin het betrouwbaarst geschreven (Daikin-integratie offset vs. ESPAltherma/P1P2)?
2. Gebruikt de Easee bij jou vaste **3-fase** (`min. 4,1 kW`) of automatische **1/3-fase omschakeling**?
3. Wat heeft bij PV-overschot tussen 11:00 en 15:00 standaard voorrang: eerst DHW-boiler vullen (~2 kWh) of direct naar de EV?
