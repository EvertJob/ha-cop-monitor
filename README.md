# COP Monitor for Home Assistant

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=EvertJob&repository=ha-cop-monitor&category=integration)

Event-driven **COP & SCOP Monitor** voor warmtepompen in Home Assistant, gebouwd volgens het **SEPEMO-raamwerk (H2, H3, H4)** met nauwkeurige energie-integratie, defrost- en pendeldetectie, exergetisch rendement (Carnot) en automatische sensor-suggesties.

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
- **Dry-run testservice:** `cop_monitor.simulate_sample` om zonder draaiende warmtepomp te testen.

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
