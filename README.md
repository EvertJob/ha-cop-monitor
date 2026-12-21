# COP Monitor for Home Assistant

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=EvertJob&repository=ha-cop-monitor&category=integration)

Event-driven **COP & SCOP Monitor** voor warmtepompen in Home Assistant (`v3.0.0`), gebouwd volgens het **SEPEMO-raamwerk (H2, H3, H4)** met fabrieksspecificaties (Daikin Altherma W35), Energy Integral (`°min`), stookseizoen-analyse, exergetisch rendement (Carnot) en **4 ingebouwde Lovelace-kaarten**.

> 📖 **[Volledige technische handleiding (met inhoudsopgave, formules & architectuur)](docs/HANDLEIDING.md)**

![COP Monitor Dashboard Overzicht](assets/dashboard-overview.png)

---

## Belangrijkste functies

- **Automatische entiteitsdetectie:** Scant je Home Assistant-sensoren bij het toevoegen en stelt passende vermogens-, flow-, temperatuur-, modus-, defrost-, stille-modus- en prijssensoren voor.
- **Fabrieksspecificaties-database (`specs.py`):** Vergelijk je praktijkprestaties direct met Daikin Altherma 3 (4–16 kW · W35) of een algemene W35-richtlijn.
- **SEPEMO H2 / H3 / H4 & Stookseizoen:** Aparte meting voor unit (H2), incl. BUH/COP1 (H3) en incl. externe pompen (H4), plus stookseizoentellers (`1 okt – 30 apr`).
- **Energy Integral (`°min`) & Stooklijn-analyse:** Graadminuten, lineaire warmtevraag-regressie (`kW` bij `-10 °C`), bivalentiepunt en buitentemperatuurbins opgeslagen in HA `Store`.
- **Temperatuurgecompenseerde waterberekening:** Automatische correctie voor $\rho(T) \cdot c_p(T)$ bij Flow × $\Delta T$ (uit te schakelen voor glycolmengsels).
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

### 3. Stooklijn & Warmtevraag (`custom:cop-monitor-curve-card`)
![COP Monitor Curve Card](assets/cop-monitor-curve-card-preview.png)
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

## Installatie via HACS

1. Klik op de blauwe **Open in HACS**-knop bovenaan (of open **HACS → Integraties → ⋮ → Aangepaste repositories** en voeg `https://github.com/EvertJob/ha-cop-monitor` toe als categorie **Integratie**).
2. Installeer **COP Monitor** en herstart Home Assistant.
3. Ga naar **Instellingen → Apparaten & diensten → Integratie toevoegen → COP Monitor**.

## Documentatie & Sensor-uitleg

Alle configuratie-opties, alle 18 sensoren, de 2 reset-knoppen, de volledige kaarten-uitleg en alle officiële thermodynamische en SEPEMO-formules staan uitgebreid beschreven in **[docs/HANDLEIDING.md](docs/HANDLEIDING.md)**.
