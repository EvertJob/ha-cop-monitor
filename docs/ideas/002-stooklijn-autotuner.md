---
title: "[IDEE] Automatische Stooklijn-Autotuner op basis van Energy Integral & Binnentemperatuur"
labels: ["idea", "home-assistant", "heatpump", "architecture"]
status: "Concept / Backlog"
complexity: "Gemiddeld"
priority: "High"
---

# 💡 [IDEE] Automatische Stooklijn-Autotuner op basis van Energy Integral & Binnentemperatuur

## 1. Samenvatting & Doelstelling
Een vaste 2-punts stooklijn op de Daikin Altherma is in de praktijk bijna altijd een compromis: bij zacht weer (`8–14 °C`) is de aanvoertemperatuur vaak net te hoog (waardoor de compressor gaat pendelen), terwijl bij koud weer (`< 0 °C`) de woning soms net te traag opwarmt of juist te warm wordt als de helling te steil staat.

**Doelstelling:** Laat een trage, zelflerende **Stooklijn-Autotuner** op basis van `Energy Integral (°min)`, gemeten binnentemperatuurafwijking, `W/K` warmteverlies en `Pendel-detectie` uit `cop_monitor` (`v3.2.0`) automatisch de ideale `basis_autotuner_offset` berekenen (maximaal **1× per 24 uur** in stapjes van **±0,5 °C**). De aansturing verloopt altijd via de **éne centrale schrijflaag**:

```text
effectieve_offset = clamp(basis_autotuner_offset + prijs_optimizer_offset, min=-3.5, max=+3.5)
```

---

## 2. Architectuur & Workflow

```mermaid
flowchart TD
    A["COP Monitor v3.2.0<br/>(Energy Integral, W/K, Pendel-detectie)"] --> C["Schone Meeturen Filter<br/>(Geen defrost/DHW/vakantie/override<br/>Zon < 100 W/m² · dT_buiten < 2 °C)"]
    B["Binnentemp & Setpoint<br/>+ Weerdata (Zon, T_buiten)"] --> C

    C -->|"Min. 8 schone uren in 24u"| D{"Dagelijkse Evaluatie<br/>(03:00 's nachts, max 1x/24u)"}
    D -->|"T_kamer > doel + 0.3 °C<br/>OF Pendelen / EI > +60 °min"| E["Verlaag basis_autotuner_offset<br/>met -0.5 °C"]
    D -->|"T_kamer < doel - 0.3 °C<br/>EN EI < -60 °min"| F["Verhoog basis_autotuner_offset<br/>met +0.5 °C"]
    D -->|"Binnen doelbandbreedte"| G["Behoud huidige basis_autotuner_offset"]

    E --> H["Harde Clamp ±3.0 °C<br/>+ Centrale Schrijflaag<br/>clamp(basis + prijs, -3.5, +3.5)"]
    F --> H
    G --> H
    H --> I["Daikin Altherma"]
```

---

## 3. Technische & Functionele Uitwerking (De 10 Facetten)

### 3.1 Thermodynamica & Hardware-veiligheid
- **Voorkomen van pendelen & verhoogde COP:** Door de stooklijn geleidelijk zo laag mogelijk in te regelen voor de actuele buitentemperatuur, blijft de compressor langer en lager moduleren (`binary_sensor.warmtepomp_pendel_detectie = off`) en stijgt de SCOP (elke `1 °C` lagere aanvoertemperatuur levert ~2–3% hogere COP op).
- **Trage regeling i.v.m. vloerverwarming:** Omdat een dekvloer 3–6 uur naijlt, past de autotuner zijn `basis_autotuner_offset` **maximaal 1× per 24 uur** aan met maximaal **±0,5 °C** per stap.
- **Harde software-clamp:** `basis_autotuner_offset` is begrensd op **[-3,0 °C, +3,0 °C]** (en in de centrale schrijflaag samen met RFC-001 geclampt op `±3,5 °C`).
- **Veiligheidsprioriteit:** Defrost, legionellarun, vorstbeveiliging en `T_kamer < T_min` sluiten het meetuur uit én krijgen altijd voorrang.

### 3.2 Energie- & Financieel Management
- **Directe energiebesparing:** Een te steile stooklijn kost onnodig 5–12% extra stroom per stookseizoen. Door de aanvoertemperatuur automatisch op het werkelijke warmteverlies (`W/K`) af te stemmen, daalt `kWh/Kd` zonder verlies aan comfort.
- **Geen netbelasting-piek:** De autotuner verlaagt juist piekvermogen en BUH-inzet doordat de woning gelijkmatig op temperatuur blijft.

### 3.3 Data, Sensoren & Integraties (Benodigde Entities)
- **COP Monitor (`v3.2.0`):** `sensor.warmtepomp_energy_integral` (`°min`), `sensor.warmtepomp_warmteverliescoefficient` (`W/K`), `sensor.warmtepomp_gemiddelde_looptijd_per_start` (`min`), `binary_sensor.warmtepomp_pendel_detectie`, `binary_sensor.warmtepomp_frequente_defrost`.
- **Daikin & Klimaat:** `sensor.altherma_climatecontrol_room_temperature`, `sensor.room_temperature_setpoint`, `sensor.water_leaving_temperature`, `sensor.leaving_water_setpoint`, `sensor.outdoor_temperature`, `sensor.i_o_mode`, `sensor.defrost_operation`.
- **Filterbronnen:** Zoninstraling (`W/m²` uit weerintegratie/buienradar/solcast), `input_boolean.vakantiemodus`, en `optimizer_state` uit RFC-001 (`MANUAL_OVERRIDE` / actieve `BOOST` uitsluiten).
- **Datakwaliteit:** Alleen **schone meeturen** worden meegeteld; bij `unknown`/`unavailable` sensoren wordt het uur overgeslagen.

### 3.4 Logica, Algoritme & Besturing (Pseudocode / State Machine)
```python
# Elk uur t beoordelen of het een "schoon meetuur" is:
is_clean_hour = (
    mode == "heating"
    and not defrost_active
    and not dhw_active_in_hour
    and not holiday_mode
    and not manual_override
    and prijs_optimizer_offset == 0.0   # Alleen leren zonder snelle prijs-boost/coast
    and solar_irradiance_w_m2 < 100.0   # Geen passieve zonopwarming
    and (max_t_out_hour - min_t_out_hour) < 2.0  # Stabiele buitentemperatuur
)

# Dagelijks om 03:00 (max 1x per 24 uur):
if clean_hours_last_24h >= 8:
    err_room = avg_room_temp - avg_room_setpoint
    avg_ei = avg_energy_integral_deg_min

    if (err_room > 0.3) or (short_cycling_detected and err_room >= -0.1) or (avg_ei > 60):
        basis_autotuner_offset = clamp(basis_autotuner_offset - 0.5, -3.0, +3.0)
    elif (err_room < -0.3) and (avg_ei < -60):
        basis_autotuner_offset = clamp(basis_autotuner_offset + 0.5, -3.0, +3.0)

# Centrale schrijflaag (gedeeld met RFC-001):
effectieve_offset = clamp(basis_autotuner_offset + prijs_optimizer_offset, -3.5, +3.5)
```

### 3.5 Fail-Safes & Fallback-mechanismes
- **Te weinig schone uren (`< 8` uren):** Geen aanpassing; de huidige `basis_autotuner_offset` blijft ongewijzigd.
- **Home Assistant crash / sensoruitval:** Omdat `basis_autotuner_offset` begrensd is tot `±3,0 °C` en persistent in HA `Store` / `input_number` staat, blijft de Daikin veilig en stabiel draaien.
- **Reset-knop:** Eén klik om `basis_autotuner_offset` direct terug te zetten naar `0.0 °C`.

### 3.6 Visualisatie & UX (Dashboard concept)
- **Dagelijkse gebruiker:** Toon alleen `Huidige stooklijn-correctie: -1,0 °C` + status (`Stabiel`, `Aan het fijnregelen`, `Onvoldoende schone uren`) en een reset-knop.
- **Beheerder-telemetrie (Plotly Scatterplot):**
  - X-as: **Buitentemperatuur (`°C`)** (`-10 °C` tot `+20 °C`)
  - Y-as: **Aanvoertemperatuur (`°C`)**
  - Lijn 1: Huidige Daikin 2-punts stooklijn (inclusief offset)
  - Puntenwolk: Gemeten **ideale aanvoertemperatuur** uit alle schone meeturen (gekleurd op `Energy Integral` of `COP`), zodat je visueel direct ziet of de Daikin-stooklijn te hoog of te laag ligt.

### 3.7 Dataretentie & Succesmeting (KPI's)
- **Opslag in LTS / `Store`:** `basis_autotuner_offset`, `clean_hours_today`, `avg_room_error`, `compressorstarts_vandaag`, `gemiddelde_looptijd_per_start`, `kWh/Kd`.
- **Succesmeting:** Vergelijk vóór en na activatie (min. 14 dagen Shadow Mode vs. 14 dagen actief):
  1. Daling van aantal compressorstarts per dag en stijging van `Gemiddelde looptijd per start` (`min`).
  2. Kamertemperatuurafwijking binnen `±0,25 °C` van setpoint.
  3. Lagere `kWh/Kd` en hogere `Prestatiescore t.o.v. spec (%)`.

### 3.8 Schaalbaarheid & Onderhoud
- Volledig gescheiden van RFC-001 via de trage `basis_autotuner_offset`-laag; werkt ook zelfstandig voor gebruikers zonder dynamisch energiecontract.

### 3.9 Afhankelijkheden & Randvoorwaarden
- `cop_monitor` (`v3.2.0` of hoger) met geconfigureerde `supply_temp_entity`, `supply_setpoint_entity` (voor Energy Integral) en `room_temp_entity`.
- Betrouwbare zoninstralings-sensor (`W/m²`) voor het schone-meeturen-filter.

### 3.10 Bestaande Oplossingen & Hergebruik (Adopt / Extend / Build)
- **Adopt:** Bestaande `Plotly Graph Card` (HACS) voor de stooklijn-scatterplot en `Weather`/Solcast-integratie voor zoninstraling.
- **Extend:** **`cop_monitor` (`v3.2.0`)** berekent al `Energy Integral (°min)`, `W/K` warmteverlies, `Gemiddelde looptijd per start` en `Pendel-detectie`.
- **Build:** De uurlijkse schone-meeturen-filter, de 24-uurs staplogica (`±0,5 °C`, clamp `±3,0 °C`) en de Shadow Mode advies-sensor (`aanbevolen_stooklijn_offset`).

---

## 4. Randgevallen (Edge Cases) & Risico's
- **Zonnige voorjaarsdagen:** Zonder `< 100 W/m²` filter zou passieve zonwarmte de autotuner onterecht laten denken dat de stooklijn te hoog staat, wat bij bewolkte avonden voor een koud huis zorgt.
- **Open haard / veel bezoek / koken:** Plotselinge interne warmtewinst verhoogt `T_kamer` tijdelijk; door max `±0,5 °C` per 24u en min. `8` schone uren dempt dit vanzelf uit.
- **Samenwerking met RFC-001:** Wanneer `prijs_optimizer_offset != 0`, worden die uren uitgesloten van het schone-uren-leerproces zodat de autotuner niet gaat compenseren voor tijdelijke prijs-boosts.

## 5. Uitwerkingsplan (Taken voor later)
- [ ] Fase 0: Centrale schrijflaag (`effectieve_offset`) inrichten.
- [ ] Fase 1: Schone-meeturen-filter bouwen + zoninstraling-sensor koppelen.
- [ ] Fase 2: Shadow Mode (min. 14 dagen advies-offset loggen + Plotly stooklijn-scatterplot op dashboard).
- [ ] Fase 3: Actieve sturing (`±0,5 °C` per 24u, harde clamp `±3,0 °C`) + reset-knop testen.
- [ ] Fase 4: Evaluatie op starts/dag, gemiddelde looptijd en `kWh/Kd`.

## 6. Open Vragen & Beslispunten
1. Welke zoninstraling-sensor (`W/m²`) is momenteel het nauwkeurigst beschikbaar in jouw Home Assistant (eigen weerstation, Buienradar, OpenWeatherMap, of Solcast/Forecast.Solar)?
2. Wat zijn de huidige 2 punten (laag/hoog buitentemp + aanvoertemp) van de vaste stooklijn in jouw Daikin Altherma?
3. Wil je de autotuner volledig in **Python binnen `cop_monitor`** bouwen (met `Store`-opslag) of als losse **Home Assistant Package / Pyscript**?
