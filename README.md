# COP Monitor for Home Assistant

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=EvertJob&repository=ha-cop-monitor&category=integration)

Event-driven **COP & SCOP Monitor** voor warmtepompen in Home Assistant, gebouwd volgens het **SEPEMO-raamwerk (H2, H3, H4)** met nauwkeurige energie-integratie, defrost- en pendeldetectie, exergetisch rendement (Carnot) en automatische sensor-suggesties.

> 📖 **[Volledige technische handleiding (integratie, kaarten & officiële formules)](docs/HANDLEIDING.md)**

## Belangrijkste functies

- **Automatische entiteitsdetectie:** Scant je Home Assistant-sensoren bij het toevoegen en stelt passende vermogens-, flow-, temperatuur-, modus-, defrost- en prijssensoren voor.
- **Multi-unit ondersteuning:** Voeg meerdere warmtepompen naast elkaar toe als losse apparaten.
- **SEPEMO H2 / H3 / H4:**
  - **H2:** Compressor/unit zonder back-up heater (BUH)
  - **H3:** Compressor/unit + BUH
  - **H4:** Inclusief optionele externe afgifte-/bufferpomp
- **Event-driven energie-integratie:** Begrensde trapeziumsom op lokale tijd (`00:00` reset) zonder zware polling.
- **Temperatuurgecompenseerde waterberekening:** Automatische correctie voor $\rho(T) \cdot c_p(T)$ bij Flow × $\Delta T$ (uit te schakelen voor glycolmengsels).
- **Modus- & cyclusanalyse:** Aparte *Dag-COP Verwarming*, *Dag-COP Tapwater (DHW)*, *Defrost-verbruik & cycli*, *Compressorstarts & gem. run-duur* en *Exergetisch rendement (%) t.o.v. Carnot*.
- **Energie-dashboard & kosten:** Cumulatieve `kWh`-sensoren (`total_increasing`), *Kosten per kWh warmte (€/kWh)* en *Besparing t.o.v. aardgas (€)*.
- **Ingebouwde Lovelace-kaart:** `custom:cop-monitor-card` wordt automatisch geregistreerd (geen handmatige Lovelace-resource nodig).
- **Dry-run testservice:** `cop_monitor.simulate_sample` om zonder draaiende warmtepomp te testen.

## Dashboardkaart (`custom:cop-monitor-card`)

![COP Monitor Card voorbeeld](assets/cop-monitor-card-preview.png)

De kaart wordt automatisch geregistreerd zodra je de integratie toevoegt en Home Assistant herstart (ververs daarna je browser met `Ctrl+F5`).

1. Open je dashboard en klik op **Bewerken → Kaart toevoegen → COP Monitor Card**.
2. Of gebruik onderstaande YAML-configuratie:

```yaml
type: custom:cop-monitor-card
title: Warmtepomp COP Monitor
prefix: warmtepomp
```

*(Pas `prefix` aan als je bij het toevoegen een andere apparaatnaam hebt gekozen, bijv. `daikin_altherma` → `sensor.daikin_altherma_live_cop`.)*

**Wat de kaart toont:**
- **Live COP** (kleurgecodeerd) + **Warmte vs. Stroom** (inclusief eventueel BUH-vermogen), **ΔT**, **Buitentemperatuur** en **Exergetisch rendement (%) t.o.v. Carnot**.
- **Dag-COP** (totaal & **SEPEMO H2** zonder BUH), **Verwarming vs. Tapwater**, **Maand-COP / Totaal SCOP**.
- **Warmte / Stroom (kWh vandaag)**, **Kosten per kWh warmte & Besparing t.o.v. aardgas (€)** en **Compressorstarts / Defrost-cycli**.

## Live Warmtepompschema (`custom:cop-monitor-flow-card`)

![COP Monitor Live Schema voorbeeld](assets/cop-monitor-flow-card-preview.png)

Naast de COP-kaart wordt automatisch een **visueel installatieschema** meegeleverd met live stromende leidingen, temperaturen, pompstand, waterdruk, compressor-toerental, 3-wegklep (verwarming vs. tapwater) en DHW-boilertemperatuur:

```yaml
type: custom:cop-monitor-flow-card
title: Warmtepomp Live Schema
prefix: warmtepomp
grid_options:
  columns: full
```

Beide kaarten ondersteunen de **visuele kaart-editor** (*Bewerken → Kaart bewerken*) met zoekbare Home Assistant entiteit-kiezers.

---

## Sensor-uitleg per kaart

### 1. `custom:cop-monitor-card`
| Optie | Betekenis | Voorbeeld / Eenheid |
|---|---|---|
| `title` | Titel bovenaan de kaart | `Warmtepomp COP Monitor` |
| `prefix` | Naam-prefix van je `cop_monitor`-sensoren (`sensor.<prefix>_live_cop`) | `warmtepomp` |

### 2. `custom:cop-monitor-flow-card`
Alle velden hieronder zijn **optioneel** (zonder invullen zoekt de kaart automatisch naar bekende sensoren, of je kiest ze zelf in de visuele editor):

| Optie | Wat hoort hier? | Eenheid / Type |
|---|---|---|
| `title` | Titel bovenaan het schema | Tekst |
| `prefix` | Prefix van je `cop_monitor`-apparaat | `warmtepomp` |
| `live_cop_entity` | Live COP-sensor (voor de COP-pil rechtsboven) | `sensor.*_live_cop` |
| `power_entity` | Elektrisch vermogen van de warmtepompunit/compressor | `W` |
| `buh_power_entity` | Elektrisch vermogen van de back-up heater (BUH) | `W` |
| `thermal_power_entity` | Thermisch vermogen / warmteopbrengst | `W` |
| `outside_temp_entity` | Buitentemperatuur | `°C` |
| `supply_temp_entity` | Aanvoertemperatuur (vertrekkend water) | `°C` |
| `supply_setpoint_entity` | Gewenste aanvoertemperatuur (stooklijn-doel) | `°C` |
| `return_temp_entity` | Retourtemperatuur (ingaand water) | `°C` |
| `target_delta_t_entity` | Doel-temperatuurverschil (ΔT) voor verwarmen | `°C` |
| `flow_entity` | Waterdebiet / flow door de warmtepomp | `l/min` |
| `pump_level_entity` | Toerental/aansturing van de circulatiepomp | `%` |
| `pressure_entity` | Waterdruk in het cv-circuit | `bar` |
| `room_temp_entity` | Gemeten binnentemperatuur in de woning | `°C` |
| `room_setpoint_entity` | Ingestelde kamertemperatuur (thermostaat) | `°C` |
| `tank_temp_entity` | Huidige temperatuur van het tapwatervat (DHW) | `°C` |
| `tank_setpoint_entity` | Ingestelde doeltemperatuur van het tapwatervat | `°C` |
| `mode_entity` | Actuele bedrijfsmodus (`Heating`, `DHW`, `Cooling`, `Off`) | Tekst / `enum` |
| `defrost_entity` | Ontdooi-status (`ON` / `OFF` of `on` / `off`) | `sensor` / `binary_sensor` |
| `compressor_freq_entity` | Compressorfrequentie / toerental | `rps` of `Hz` |
| `compressor_current_entity` | Elektrische stroom van de inverter/compressor | `A` |
| `discharge_temp_entity` | Dampleiding- / persgastemperatuur | `°C` |
| `suction_temp_entity` | Zuigleidingtemperatuur van het koelcircuit | `°C` |
| `heat_exchanger_temp_entity` | Temperatuur van de verdamper / warmtewisselaar | `°C` |
| `liquid_temp_entity` | Vloeistofleidingtemperatuur van het koelcircuit | `°C` |
| `thermostat_entity` | Thermostaatvraag aan/uit (`ON`/`OFF`) | `sensor` / `binary_sensor` |
| `flow_switch_entity` | Waterstromingsschakelaar (`ON`/`OFF`) | `sensor` / `binary_sensor` |
| `water_pump_op_entity` | Status interne waterpomp (`ON`/`OFF`) | `sensor` / `binary_sensor` |
| `circ_pump_entity` | Status externe circulatiepomp (`ON`/`OFF`) | `sensor` / `binary_sensor` |
| `reheat_entity` | Tapwater-reheat status (`ON`/`OFF`) | `sensor` / `binary_sensor` |
| `freeze_entity` | Vorstbeveiliging status (`ON`/`OFF`) | `sensor` / `binary_sensor` |
| `silent_entity` | Stille modus / geluidsreductie (`ON`/`OFF`) | `sensor` / `binary_sensor` |

## Installatie via HACS

1. Open **HACS → Integraties → ⋮ (menu rechtsboven) → Aangepaste repositories**.
2. Voeg de URL van deze GitHub-repository toe als categorie **Integratie**.
3. Zoek naar **COP Monitor**, installeer en herstart Home Assistant.
4. Ga naar **Instellingen → Apparaten & diensten → Integratie toevoegen → COP Monitor**.

## Testen zonder draaiende warmtepomp

Gebruik onder **Ontwikkelhulpmiddelen → Acties**:

```yaml
action: cop_monitor.simulate_sample
data:
  power_w: 1200
  flow_l_min: 15
  supply_temp_c: 35
  return_temp_c: 30
  duration_seconds: 300
  mode: heating
```

Reset daarna de tellers met de knop **Reset dagtellers** of **Reset alle SCOP-tellers** op de apparaatpagina.
