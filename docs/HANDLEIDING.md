# Technische Handleiding — COP Monitor (`v2.2.2`)

> [!NOTE]
> Deze handleiding beschrijft de volledige werking, architectuur, dashboardkaarten, officiële berekeningen en aandachtspunten van **COP Monitor** ([EvertJob/ha-cop-monitor](https://github.com/EvertJob/ha-cop-monitor)).

---

## 1. Architectuur van de integratie (`custom_components/cop_monitor/`)

**COP Monitor** is een volledig *event-driven* Home Assistant custom integration (`domain: cop_monitor`, `iot_class: calculated`, minimale HA-versie `2024.11.0`).

### Bestandsstructuur
| Bestand | Functie |
|---|---|
| `manifest.json` | Metadata, domein `cop_monitor`, versie `2.2.2`, `after_dependencies: ["frontend", "http"]`. |
| `const.py` | Alle configuratiesleutels, standaardwaarden en service-constanten. |
| `calculator.py` | Pure, HA-onafhankelijke rekenmodule (`CopCalculator`) voor normalisatie, $\rho(T)\cdot c_p(T)$, trapezium-integratie, SEPEMO H2/H3/H4, Carnot/exergie, defrost en pendeldetectie. |
| `__init__.py` | `CopMonitorCoordinator`, event-listeners (`async_track_state_change_event`), middernacht-timer (`async_track_time_change`), service `cop_monitor.simulate_sample` en automatische JS-registratie voor de kaarten. |
| `config_flow.py` | Config Flow + Options Flow met automatische entiteitsdetectie (`_suggest_entities`). |
| `sensor.py` | Alle 15 sensor-entiteiten en `RestoreEntity`-herstel over herstarts en middernacht. |
| `button.py` | 2 reset-knoppen (*Reset dagtellers* en *Reset alle SCOP-tellers*). |
| `services.yaml` | UI-definitie van `cop_monitor.simulate_sample`. |
| `strings.json` & `translations/nl.json` | Nederlandse labels en foutmeldingen voor de UI. |
| `brand/icon.png` | 256×256 merkicoon voor HACS-validatie. |
| `frontend/cop-monitor-card.js` | Lovelace-kaart `custom:cop-monitor-card` + visuele editor. |
| `frontend/cop-monitor-flow-card.js` | Live SVG-installatieschema `custom:cop-monitor-flow-card` + visuele editor. |

---

## 2. Configuratie & Auto-detectie (`config_flow.py`)

Bij het toevoegen via **Instellingen → Apparaten & diensten → Integratie toevoegen → COP Monitor** scant `_suggest_entities()` alle bestaande `sensor`-entiteiten op `device_class`, `unit_of_measurement` en NL/EN-trefwoorden.

### Configuratievelden
| Sleutel | Verplicht | Standaard | Beschrijving |
|---|---|---|---|
| `name` | Ja | `Warmtepomp` | Apparaatnaam in Home Assistant |
| `power_entity` | Ja | Auto | Elektrisch vermogen compressor/unit (**SEPEMO H2**, `W` of `kW`) |
| `buh_power_entity` | Nee | Auto | Elektrisch vermogen back-up heater / BUH (**SEPEMO H3**, `W` of `kW`) |
| `aux_pump_power_entity` | Nee | — | Externe afgifte-/buffervatpomp (**SEPEMO H4**, `W` of `kW`) |
| `thermal_power_entity` | Nee* | Auto | Direct thermisch vermogen (`W` of `kW`) |
| `flow_entity` | Nee* | Auto | Waterdebiet (`L/min` of `m³/h`) |
| `supply_temp_entity` | Nee* | Auto | Aanvoertemperatuur (`°C`) |
| `return_temp_entity` | Nee* | Auto | Retourtemperatuur (`°C`) |
| `mode_entity` | Nee | Auto | Bedrijfsmodus (`Heating`, `DHW`, `Cooling`, `Off`) |
| `defrost_entity` | Nee | Auto | Defrost-sensor (`sensor` of `binary_sensor`) |
| `outside_temp_entity` | Nee | Auto | Buitentemperatuur (`°C`) |
| `price_entity` | Nee | Auto | Actuele stroomprijs (`€/kWh`) |
| `min_power_w` | Nee | `100` W | Onder deze drempel wordt `Live COP` uitgefilterd en stroom als standby geteld |
| `max_cop` | Nee | `10.0` | Bovengrens om meetpieken uit `Live COP` te filteren |
| `water_temp_compensation` | Nee | `true` | Automatische $\rho(T)\cdot c_p(T)$-correctie voor puur water |
| `fluid_heat_capacity` | Nee | `1.163` | Handmatige factor in `Wh/(L·K)` (bijv. voor glycol als compensatie uit staat) |
| `max_dt_seconds` | Nee | `600` s | Maximale tijdstap tussen 2 metingen voor kWh-integratie |
| `gas_price_per_m3` | Nee | `1.30` €/m³ | Referentie-gasprijs voor de dagelijkse besparing |

*\*Vereiste: óf `thermal_power_entity`, óf alle drie de velden `flow_entity` + `supply_temp_entity` + `return_temp_entity` moeten zijn ingevuld.*

---

## 3. Entiteiten, Persistentie & Services

### Aangemaakte sensoren per warmtepomp
1. **`Live COP`** (`{entry_id}_live_cop`, `measurement`): actuele COP met o.a. `thermal_power_w`, `electric_power_w`, `h2_power_w`, `buh_power_w`, `aux_pump_power_w`, `delta_t_c`, `mode`, `outside_temp_c`, `fluid_heat_capacity`, `carnot_cop`, `exergy_efficiency_pct` en `last_run_simulated`.
2. **`Dag-COP`** (`{entry_id}_daily_cop`, `RestoreEntity`): totale SCOP vandaag (inclusief alle dagtotalen als attributen).
3. **`Dag-COP H2 (zonder BUH)`** (`{entry_id}_daily_cop_h2`, `RestoreEntity`): SCOP vandaag op systeemgrens H2.
4. **`Dag-COP Verwarming`** (`{entry_id}_daily_heating_cop`, `RestoreEntity`): SCOP vandaag voor ruimteverwarming.
5. **`Dag-COP Tapwater`** (`{entry_id}_daily_dhw_cop`, `RestoreEntity`): SCOP vandaag voor sanitair warm tapwater (DHW).
6. **`Maand-COP`** (`{entry_id}_monthly_cop`, `RestoreEntity`): SCOP van de lopende kalendermaand.
7. **`Totaal SCOP`** (`{entry_id}_total_scop`, `RestoreEntity`): cumulatieve SCOP sinds start/reset.
8. **`Dagelijks elektrisch verbruik`** (`{entry_id}_daily_elec_kwh`, `energy`, `total_increasing`, `kWh`).
9. **`Dagelijkse warmteopbrengst`** (`{entry_id}_daily_thermal_kwh`, `energy`, `total_increasing`, `kWh`).
10. **`BUH-verbruik vandaag`** (`{entry_id}_daily_buh_elec_kwh`, `energy`, `total_increasing`, `kWh`).
11. **`Defrost-verbruik vandaag`** (`{entry_id}_daily_defrost_elec_kwh`, `energy`, `total_increasing`, `kWh`, met attribuut `defrost_cycles`).
12. **`Exergetisch rendement`** (`{entry_id}_exergy_efficiency`, `%`, met attribuut `carnot_cop`).
13. **`Compressorstarts vandaag`** (`{entry_id}_daily_compressor_starts`, `total_increasing`, met attribuut `avg_run_minutes`).
14. **`Kosten per kWh warmte`** (`{entry_id}_cost_per_kwh_heat`, `€/kWh`, alleen indien `price_entity` is gekozen).
15. **`Besparing t.o.v. aardgas vandaag`** (`{entry_id}_daily_gas_saving_eur`, `€`, `monetary`, alleen indien `price_entity` is gekozen).

### Knoppen (`button.py`)
- **`Reset dagtellers`:** zet alle dagtellers (`daily_*`, `defrost_cycles`, `compressor_starts`, `last_run_simulated`) terug op `0`.
- **`Reset alle SCOP-tellers`:** zet dag-, maand- en totaal-SCOP-tellers terug op `0`.

### Testservice: `cop_monitor.simulate_sample`
Voert een *dry-run* uit door `CopCalculator.process_sample(..., override_dt_seconds=duration_seconds, simulated=True)` aan te roepen, zonder echte entiteiten te wijzigen. Zet `last_run_simulated: true` op `Live COP` tot de eerstvolgende echte meting of reset.

---

## 4. De Dashboardkaarten (`frontend/`)

Beide kaarten worden automatisch geregistreerd via `StaticPathConfig` en `add_extra_js_url(hass, f"{url}?v=2.2.2")`. De `?v=`-parameter voorkomt verouderde browser- of Cloudflare-caches.

### Kaart 1: `custom:cop-monitor-card`
Compacte KPI-kaart voor rendement, vermogensverhouding, kosten en besparing.
- **Kleurcodering Live COP:** groen ($\ge 4{,}0$), geel ($3{,}0\text{–}3{,}99$), oranje ($< 3{,}0$).
- **Visuele editor:** `title` en `prefix`.

### Kaart 2: `custom:cop-monitor-flow-card`
Interactief SVG-installatieschema met live stroming, draaiende ventilator (wanneer actief), 3-wegklep tussen **Woning / Vloerverwarming** en **Tapwater (DHW)**, koelcircuit-temperaturen en statuschips onderaan.
- **Auto-detectie:** zoekt automatisch naar standaard ESPAltherma- en Daikin Onecta-entiteiten als opties leeg blijven.
- **Visuele editor:** alle 32 opties zijn via `<ha-form>` met zoekbare entiteit-kiezers instelbaar.

---

## 5. Officiële berekeningen & normen

### 5.1 Eenheidsnormalisatie
- Vermogen in `kW` wordt genormaliseerd naar Watt: $P_{\text{W}} = P_{\text{kW}} \times 1000$.
- Volumestroom in $\text{m}^3/\text{h}$ wordt genormaliseerd naar $\text{L/min}$: $\dot{V}_{\text{L/min}} = \frac{\dot{V}_{\text{m}^3/\text{h}} \times 1000}{60}$.

### 5.2 Thermisch vermogen ($Q_{\text{th}}$) en watercompensatie
Wanneer geen directe warmtemeter is gekoppeld, wordt het thermisch vermogen berekend uit:
$$Q_{\text{W}} = \dot{V}_{\text{L/min}} \times 60 \times C_{\text{eff}} \times (T_{\text{aanvoer}} - T_{\text{retour}})$$

Bij ingeschakelde `water_temp_compensation` wordt $C_{\text{eff}}$ in $\text{Wh/(L}\cdot\text{K)}$ berekend op de gemiddelde watertemperatuur $T_{\text{gem}} = \frac{T_{\text{aanvoer}} + T_{\text{retour}}}{2}$:
$$\rho(T) \approx 1{,}0001 - 4{,}5\cdot 10^{-5} T - 3{,}7\cdot 10^{-6} T^2$$
$$c_p(T) \approx 4{,}217 - 2{,}2\cdot 10^{-3} T + 2{,}8\cdot 10^{-5} T^2$$
$$C_{\text{eff}} = \frac{\rho(T_{\text{gem}}) \cdot c_p(T_{\text{gem}})}{3{,}6}$$
*(Bij 35 °C geeft dit ca. `1,154 Wh/(L·K)` i.p.v. het vaste getal `1,163`, waarmee de systematische fout van +0,8% à +1,5% wordt gecorrigeerd.)*

### 5.3 Begrensde trapezium-energie-integratie
Voor elke geldige tijdstap $0 < \Delta t \le \text{max\_dt\_seconds}$ (standaard `600 s`) op basis van lokale tijd (`dt_util.now()`):
$$\Delta E_{\text{kWh}} = \frac{P_{\text{vorige}} + P_{\text{huidige}}}{2} \times \frac{\Delta t}{3.600.000}$$
Is $\Delta t > \text{max\_dt\_seconds}$ (bijv. na herstart of uitval), dan wordt het gat overgeslagen zodat er geen spookverbruik wordt opgeteld.

### 5.4 SEPEMO-systeemgrenzen & SCOP/SPF
- **H2:** alleen `power_entity` (compressor + bronventilator).
- **H3:** `power_entity + buh_power_entity` (inclusief elektrisch back-up element).
- **H4:** `power_entity + buh_power_entity + aux_pump_power_entity` (inclusief externe afgiftepompen).
- **SCOP / SPF** wordt altijd berekend als gewogen energiequotiënt:
  $$\text{SCOP} = \frac{\sum E_{\text{th, kWh}}}{\sum E_{\text{el, kWh}}}$$

### 5.5 Carnot-COP & Exergetisch rendement ($\eta_{\text{ex}}$)
Wanneer $T_{\text{aanvoer}} > T_{\text{buiten}}$ en `Live COP` geldig is:
$$\text{COP}_{\text{Carnot}} = \frac{T_{\text{aanvoer}} + 273{,}15}{T_{\text{aanvoer}} - T_{\text{buiten}}}, \qquad \eta_{\text{ex}} = \frac{\text{Live COP}}{\text{COP}_{\text{Carnot}}} \times 100\%$$
*(Praktijkrichtlijn voor goed ingeregelde installaties: ca. `45% – 55%`.)*

### 5.6 Kosten & besparing t.o.v. aardgas
- **Kosten per kWh warmte:** $\frac{\sum \text{dagkosten (€)}}{\sum E_{\text{th, dag (kWh)}}}$
- **Gas-equivalent:** `GAS_USEFUL_KWH_PER_M3 = 8.8` kWh nuttige warmte per $\text{m}^3$ aardgas (uitgaande van ca. 9,77 kWh/m³ onderwaarde bij 90% HR-ketelrendement).
- **Dagbesparing:** $\left(\frac{E_{\text{th, dag}}}{8{,}8} \times \text{gasprijs}\right) - \text{dagkosten (€)}$.

---

## 6. Wat je verder nog mist / aandachtspunten & toekomstige uitbreidingen

> [!IMPORTANT]
> Onderstaande punten zijn bewust nog niet ingebouwd of vormen fysieke/externe beperkingen om rekening mee te houden.

1. **Koelmodus (SEER / koelenergie apart):**
   - In de zomer bij actieve koeling geldt $T_{\text{aanvoer}} < T_{\text{retour}}$ ($\Delta T < 0$). `CopCalculator` klemt `valid_thermal_w = max(0.0, raw_thermal_w)`, waardoor koelvermogen nu op `0 W` uitkomt en de koel-SCOP (SEER) nog niet apart wordt bijgehouden.
2. **Meetnauwkeurigheid warmtemeting (EN 1434 / MID klasse 2):**
   - Je *elektrische* meters (`sensor.warmtepomp_power`, `sensor.kwh_meter_power_2`) zijn externe meters, maar je *warmteopbrengst* komt nu uit ESPAltherma (interne Daikin-sensoren). Voor officiële ±2%-normnauwkeurigheid is een externe ultrasone warmtemeter (EN 1434 MID klasse 2 met gepaarde Pt500-sensoren en geïsoleerd meterlichaam) nodig; als je die ooit plaatst, koppel je die 1-op-1 op `thermal_power_entity`.
3. **Cache-busting bij toekomstige JS-updates:**
   - In `__init__.py` staat nu `?v=2.2.2` hardcoded. Bij een toekomstige release waarin de `.js`-bestanden veranderen moet dit versienummer meeverhoogd worden (of dynamisch uit `manifest.json` gelezen worden).
4. **HACS Default Store (`hacs/default`):**
   - De repo `EvertJob/ha-cop-monitor` is 100% groen op `hassfest` en `hacs/action`, maar staat pas voor *iedereen* in HACS zodra je Pull Request op `hacs/default` is gemerged (voor jouzelf is hij al actief via Spook 👻).
5. **Home Assistant Energie-dashboard:**
   - `Dagelijks elektrisch verbruik` (`total_increasing`, `kWh`) kun je rechtstreeks als individueel apparaat toevoegen in het Home Assistant Energie-dashboard; pas wel op voor dubbeltelling als `sensor.warmtepomp_energy_import` al in je Energie-dashboard staat.
