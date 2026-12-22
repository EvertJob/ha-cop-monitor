# COP Monitor for Home Assistant

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=EvertJob&repository=ha-cop-monitor&category=integration)

Event-driven **COP & SCOP Monitor** voor warmtepompen in Home Assistant (`v3.0.3`), gebouwd volgens het **SEPEMO-raamwerk (H2, H3, H4)** met fabrieksspecificaties (Daikin Altherma W35 incl. `EHVX08S23EJ6V`), Energy Integral (`°min`), stookseizoen-analyse, warmteverlies (`W/K`), graaddagen (`Kd`), historische backfill, jaar-op-jaar vergelijking en **4 ingebouwde Lovelace-kaarten**.

> 📖 **[Volledige technische handleiding (alle 24 sensoren, configuratie & architectuur)](docs/HANDLEIDING.md)** · 📋 **[Changelog & opgeloste issues](CHANGELOG.md)** · 🗺️ **[Roadmap & RFC's](docs/ROADMAP.md)**

![COP Monitor Dashboard Overzicht](assets/dashboard-overview.png)

---

## Belangrijkste functies

- **Automatische entiteitsdetectie:** Scant je Home Assistant-sensoren bij het toevoegen en stelt passende vermogens-, flow-, temperatuur-, modus-, defrost-, stille-modus- en prijssensoren voor.
- **Fabrieksspecificaties-database (`specs.py`):** Vergelijk je praktijkprestaties direct met Daikin Altherma 3 (4–16 kW · W35), specifiek Daikin Altherma 3 R F (`EHVX08S23EJ6V`) of een algemene W35-richtlijn.
- **SEPEMO H2 / H3 / H4 & Stookseizoen:** Aparte meting voor unit (H2), incl. BUH/COP1 (H3) en incl. externe pompen (H4), plus stookseizoentellers (`1 okt – 30 apr`).
- **Gebouw- & rendementsanalyse:** Berekent live en cumulatief het **Warmteverlies (`W/K`)**, **Graaddagen (`Kd`)**, **Verbruik per graaddag (`kWh/Kd`)**, **Defrost-verlies (`%`)**, **Tapwater-aandeel (`%`)**, **Gemiddelde looptijd per start (`min`)** en **Exergetisch rendement (`%` van Carnot)**.
- **Historische Backfill & Jaarvergelijking (YoY):** Reconstrueer tot 10 jaar historie via `cop_monitor.backfill_history` in Home Assistant Long-Term Statistics en vergelijk in de grafiekkaart periodes (`Stookseizoen`, `30 dagen`, `Deze maand`, `Dit jaar`, `Aangepast`) direct met vorig jaar.
- **4 ingebouwde Lovelace-kaarten** (automatisch geregistreerd, elk met eigen visuele UI-editor).
- **Dry-run testservice:** `cop_monitor.simulate_sample` om zonder draaiende warmtepomp te testen.

---

## De 4 Dashboardkaarten

### 1. Status Banner (`custom:cop-monitor-banner-card`)
![COP Monitor Banner Card](assets/cop-monitor-banner-card-preview.png)
```yaml
type: custom:cop-monitor-banner-card
prefix: warmtepomp
```

### 2. COP Monitor KPI-kaart (`custom:cop-monitor-card`)
![COP Monitor Card](assets/cop-monitor-card-preview.png)
```yaml
type: custom:cop-monitor-card
title: Warmtepomp COP Monitor
prefix: warmtepomp
```

### 3. Stooklijn, Seizoen & Jaarvergelijking (`custom:cop-monitor-curve-card`)
Interactieve grafiek met klikbare legenda, automatische schaling van linker- en rechter Y-as, hover-tooltip met crosshair, actief-bereik-zoom en een periodekiezer met vergelijking t.o.v. vorig jaar.

![COP Monitor Curve Card Dynamisch](assets/cop-monitor-curve-card-dynamic.jpg)
![Periode & Vergelijking met vorig jaar](assets/cop-monitor-period-compare.jpg)
```yaml
type: custom:cop-monitor-curve-card
title: Warmtevraag versus buitentemperatuur
prefix: warmtepomp
```

### 4. Live Warmtepompschema (`custom:cop-monitor-flow-card`)
![COP Monitor Live Schema](assets/cop-monitor-flow-card-preview.png)
```yaml
type: custom:cop-monitor-flow-card
title: Warmtepomp Live Schema
prefix: warmtepomp
grid_options:
  columns: full
```

---

## Alle rekensommen & formules

> 🧮 **[Open de Interactieve Rekenmachine (live invullen & berekenen)](https://evertjob.github.io/ha-cop-monitor/)** — vul je eigen debiet, aanvoer/retour, vermogen en temperaturen in en zie direct elke formule met jouw getallen meerekenen.

### 1. Eenheidsnormalisatie

```math
P_{\text{W}} = P_{\text{kW}} \times 1000, \qquad \dot{V}_{\text{L/min}} = \frac{\dot{V}_{\text{m}^3/\text{h}} \times 1000}{60}
```

### 2. Thermisch vermogen & temperatuurgecompenseerd water ($\rho \cdot c_p$)

```math
Q_{\text{W}} = \dot{V}_{\text{L/min}} \times 60 \times C_{\text{eff}} \times (T_{\text{aanvoer}} - T_{\text{retour}})
```

Wanneer `water_temp_compensation = true` op de gemiddelde watertemperatuur (begrensd op 0–90 °C):

```math
T_{\text{gem}} = \frac{T_{\text{aanvoer}} + T_{\text{retour}}}{2}
```

```math
\rho(T) \approx 1{,}0001 - 4{,}5\cdot 10^{-5} T - 3{,}7\cdot 10^{-6} T^2, \qquad c_p(T) \approx 4{,}217 - 2{,}2\cdot 10^{-3} T + 2{,}8\cdot 10^{-5} T^2
```

```math
C_{\text{eff}} = \frac{\rho(T_{\text{gem}}) \cdot c_p(T_{\text{gem}})}{3{,}6}\ \left[\frac{\text{Wh}}{\text{L}\cdot\text{K}}\right]
```

*(Standaard handmatige factor zonder compensatie: `1.163 Wh/(L·K)`).*

### 3. Begrensde trapezium-energie-integratie
Voor geldige intervallen $0 < \Delta t \le \text{max-dt}$ (standaard `600 s`):

```math
\Delta E_{\text{kWh}} = \frac{P_{\text{vorige}} + P_{\text{huidige}}}{2} \times \frac{\Delta t}{3.600.000}
```

### 4. SEPEMO H2 / H3 / H4, Live COP, SCOP & SEER
- **H2:** compressor/unit (`power_entity`) · **H3:** H2 + BUH (`buh_power_entity`) · **H4:** H3 + externe pompen (`aux_pump_power_entity`)
- **Live COP** (mits elektrisch vermogen $\ge$ `min_power_w`, geen defrost en `0.1 ≤ COP ≤ max_cop`):

```math
\text{COP}_{\text{live}} = \frac{Q_{\text{W}}}{P_{\text{el, totaal}}}
```

- **SCOP (Dag, Maand, Totaal, Stookseizoen) & SEER (koelen):**

```math
\text{SCOP} = \frac{\sum E_{\text{th, kWh}}}{\sum E_{\text{el, kWh}}}, \qquad \text{SEER} = \frac{\sum E_{\text{koel, th, kWh}}}{\sum E_{\text{koel, el, kWh}}}
```

### 5. Carnot-COP & Exergetisch rendement

```math
\text{COP}_{\text{Carnot}} = \frac{T_{\text{aanvoer}} + 273{,}15}{T_{\text{aanvoer}} - T_{\text{buiten}}}, \qquad \eta_{\text{ex}} = \frac{\text{COP}_{\text{live}}}{\text{COP}_{\text{Carnot}}} \times 100\%
```

### 6. Energy Integral (graadminuten)
Tijdens actief verwarmen (begrensd tussen `-300` en `+300 °min`; terug naar `0` in rust):

```math
\text{EI}_{\text{nieuw}} = \text{clamp}\left(\text{EI}_{\text{oud}} + (T_{\text{aanvoer}} - T_{\text{doel}}) \cdot \frac{\Delta t}{60},\ -300,\ +300\right)
```

### 7. Warmtevraag-regressie & Bivalentiepunt
Uit de `1 °C`-buitentemperatuurbins ($\ge 3$ bins) via kleinste-kwadratenregressie:

```math
Q_{\text{vraag}}(T_{\text{buiten}}) = a \cdot T_{\text{buiten}} + b, \qquad a = \frac{\sum (T_i - \bar{T})(Q_i - \bar{Q})}{\sum (T_i - \bar{T})^2}, \qquad b = \bar{Q} - a \cdot \bar{T}
```

- **Warmteverlies bij `-10 °C`:** $Q_{\text{vraag}}(-10) = \max(0,\ -10a + b)$ `[kW]`
- **Bivalentiepunt:** laagste buitentemperatuur $T \in [-15, 14]$ °C waarvoor warmtevraag $\le$ max. fabrieksvermogen.

### 8. Warmteverliescoëfficiënt (`W/K`)
Tijdgewogen gemiddelde tijdens actief verwarmen bij `T_kamer − T_buiten ≥ 3,0 K`:

```math
H_{\text{verlies}} = \frac{\sum (Q_{\text{W}} \cdot \Delta t)}{\sum ((T_{\text{kamer}} - T_{\text{buiten}}) \cdot \Delta t)}\ \left[\frac{\text{W}}{\text{K}}\right], \qquad Q_{-10\text{ °C}} = \frac{H_{\text{verlies}} \times 30}{1000}\ [\text{kW}]
```

### 9. Graaddagen (`Kd`) & Verbruik per graaddag (`kWh/Kd`)

```math
\bar{T}_{\text{buiten, dag}} = \frac{\sum (T_{\text{buiten}} \cdot \Delta t)}{\sum \Delta t}, \qquad \text{HDD}_{\text{dag}} = \max(0,\ 18{,}0 - \bar{T}_{\text{buiten, dag}})\ [\text{Kd}]
```

```math
\text{Verbruik per graaddag} = \frac{E_{\text{el, verwarming, dag}}}{\text{HDD}_{\text{dag}}}\ \left[\frac{\text{kWh}}{\text{Kd}}\right] \quad (\text{bij } \text{HDD}_{\text{dag}} \ge 0{,}5\text{ Kd})
```

### 10. Defrost-verlies, Tapwater-aandeel & Gemiddelde looptijd

```math
\text{Defrost-verlies (tijd)} = \frac{t_{\text{defrost, dag}}}{t_{\text{actief, dag}}} \times 100\%, \qquad \text{Defrost (stroom)} = \frac{E_{\text{el, defrost, dag}}}{E_{\text{el, totaal, dag}}} \times 100\%
```

```math
\text{Tapwater-aandeel (stroom)} = \frac{E_{\text{el, DHW, dag}}}{E_{\text{el, verwarming, dag}} + E_{\text{el, DHW, dag}}} \times 100\%
```

```math
\text{Gemiddelde looptijd per start} = \frac{t_{\text{actief, dag}} / 60}{\text{Compressorstarts vandaag}}\ [\text{min}]
```

### 11. Kosten & besparing t.o.v. aardgas
Met referentie `8,8 kWh` nuttige warmte per m³ aardgas:

```math
\text{Kosten per kWh warmte} = \frac{\text{Dagkosten (€)}}{E_{\text{th, dag}}}, \qquad \text{Besparing (€)} = \left(\frac{E_{\text{th, dag}}}{8{,}8} \times \text{gasprijs}\right) - \text{Dagkosten (€)}
```

---

## Installatie via HACS

1. Klik op de blauwe **Open in HACS**-knop bovenaan (of open **HACS → Integraties → ⋮ → Aangepaste repositories** en voeg `https://github.com/EvertJob/ha-cop-monitor` toe als categorie **Integratie**).
2. Installeer **COP Monitor** en herstart Home Assistant.
3. Ga naar **Instellingen → Apparaten & diensten → Integratie toevoegen → COP Monitor**.

## Documentatie & Sensor-uitleg

Alle configuratie-opties, alle 24 sensoren, de 2 reset-knoppen, beide services (`simulate_sample` en `backfill_history`), de volledige kaarten-uitleg en de fabrieksspecificaties staan uitgebreid beschreven in **[docs/HANDLEIDING.md](docs/HANDLEIDING.md)**.
