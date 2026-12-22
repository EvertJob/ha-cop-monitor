# Changelog

Alle belangrijke wijzigingen, nieuwe functies en opgeloste fouten voor **COP Monitor for Home Assistant** worden hier bijgehouden, gekoppeld aan de bijbehorende GitHub Issues.

---

## [v3.2.0] — 2026-12-22

### Nieuwe functies
- **Volledige meertaligheid (NL, EN, DE, FR, ES, PL) ([#17](https://github.com/EvertJob/ha-cop-monitor/issues/17)):**
  - Integratie-vertalingen (`translations/nl.json`, `en.json`, `de.json`, `fr.json`, `es.json`, `pl.json`) voor de volledige Config Flow & Options Flow.
  - Alle 4 Lovelace-kaarten (`cop-monitor-banner-card`, `cop-monitor-card`, `cop-monitor-curve-card`, `cop-monitor-flow-card`) en hun visuele editors schakelen nu automatisch mee op `hass.language` in alle 6 talen.
- **GitHub Repository Bots toegevoegd ([#11](https://github.com/EvertJob/ha-cop-monitor/issues/11)):**
  - **Dependabot** (`.github/dependabot.yml`): wekelijkse automatische PR's voor updates van GitHub Actions.
  - **Issue & PR Triage Bot** (`.github/workflows/triage-bot.yml`): automatische labels (`bug`, `enhancement`, `documentation`, `triage`) en welkomstreactie bij nieuwe issues en PR's.
  - **Release Drafter** (`.github/workflows/release-drafter.yml` & `.github/release-drafter.yml`): houdt automatisch een concept-release bij per categorie.
  - **Stale Bot** (`.github/workflows/stale.yml`): markeert inactieve issues/PR's na 60 dagen en sluit ze na 14 dagen zonder reactie.

---

## [v3.1.0] — 2026-12-22

### Nieuwe functies
- **Prestatiescore t.o.v. fabrieksspec & Pendel-/Defrost-diagnose ([#5](https://github.com/EvertJob/ha-cop-monitor/issues/5)):**
  - Nieuwe sensor `Prestatiescore t.o.v. spec` (`%`) die de Live COP vergelijkt met de geïnterpoleerde `specs.py`-curve bij de actuele buitentemperatuur.
  - Nieuwe `binary_sensor`-entiteiten `Pendel-detectie` (`< 18 min` gem. looptijd bij `>= 4` starts) en `Frequente defrost` (`>= 3` cycli en `>= 12%` verlies of `< 50 min` interval).
- **Engelse vertaling & universele kaart-detectie ([#6](https://github.com/EvertJob/ha-cop-monitor/issues/6)):**
  - `strings.json` en `translations/en.json` toegevoegd naast `translations/nl.json` voor internationale HACS-gebruikers.
  - `Live COP` geeft geconfigureerde entiteiten mee in attribuut `entities`, waardoor `cop-monitor-flow-card.js` merkonafhankelijk werkt.
- **Live kosten per kWh warmte ([#7](https://github.com/EvertJob/ha-cop-monitor/issues/7)):**
  - Nieuwe sensor `Live kosten per kWh warmte` (`€/kWh` = `actuele stroomprijs / Live COP`) inclusief vergelijking met de gasprijs (`cheaper_than_gas`) voor dynamische energietarieven.
- **Geautomatiseerde `pytest`-testsuite & GitHub Actions CI ([#8](https://github.com/EvertJob/ha-cop-monitor/issues/8)):**
  - Unit-tests toegevoegd in `tests/test_calculator.py` + workflow `.github/workflows/tests.yml`.
- **Seizoensrapport & CSV/Markdown-export ([#9](https://github.com/EvertJob/ha-cop-monitor/issues/9)):**
  - Nieuwe service `cop_monitor.export_report` om het stookseizoen, `1 °C`-bins en warmteverlies als `.md` of `.csv` te exporteren (en optioneel op te slaan in `/config/www/`).

### Opgeloste fouten
- **CI (`hassfest` & `pytest`) ([#10](https://github.com/EvertJob/ha-cop-monitor/issues/10)):**
  - `recorder` toegevoegd aan `after_dependencies` in `manifest.json` zodat `hassfest` slaagt.
  - Minimale `homeassistant.const.Platform`-stub toegevoegd in `tests/test_calculator.py` zodat `pytest` zonder volledige HA-installatie draait.

---

## [v3.0.3] — 2026-12-22

### Opgeloste fouten
- **Vloeiende animaties in Live Warmtepompschema ([#4](https://github.com/EvertJob/ha-cop-monitor/issues/4)):**
  - *Oorzaak:* `set hass(hass)` bouwde bij elke statusupdate in Home Assistant de volledige `shadowRoot.innerHTML` opnieuw op, waardoor de CSS-animaties van de ventilator (`spin`) en leidingen (`flowAnim`) telkens vanaf frame 0 opnieuw startten en stotterden.
  - *Oplossing:* De SVG en CSS worden nu nog maar éénmalig gemount (`_mount()`); updates passen alleen nog gewijzigde teksten, kleuren en klassen aan (`b0b7a72`).
- **`manifest.json` & documentatie gelijkgetrokken naar `3.0.3`.**

---

## [v3.0.2] — 2026-12-21

### Nieuwe functies
- **Uitbreiding sensoren, historische backfill, Daikin `EHVX08S23EJ6V` & dynamische stooklijn ([#1](https://github.com/EvertJob/ha-cop-monitor/issues/1)):**
  - 6 nieuwe sensoren toegevoegd: *Gemiddelde looptijd per start* (`min`), *Warmteverliescoëfficiënt* (`W/K`), *Graaddagen vandaag* (`Kd`), *Verbruik per graaddag* (`kWh/Kd`), *Defrost-verlies* (`%`) en *Tapwater-aandeel vandaag* (`%`).
  - Service `cop_monitor.backfill_history` toegevoegd om tot 3650 dagen historische uurstatistieken uit de Recorder te reconstrueren en weg te schrijven naar Long-Term Statistics (`mean_type`).
  - Fabrieksreferentiecurve `daikin_ehvx08s23ej6v` (*Daikin Altherma 3 R F · 8 kW · W35*) toegevoegd aan `specs.py`.
  - `cop-monitor-curve-card.js` vernieuwd met klikbare legenda, automatisch schalende assen, zoom op actief bereik, hover-tooltip met crosshair en een periodekiezer (`Stookseizoen`, `30 dagen`, `Deze maand`, `Dit jaar`, `Aangepast`) inclusief jaar-op-jaar (YoY) vergelijking via `cop_monitor/get_period_stats` (`4354bc1`, `9de7b18`).
- **Interactieve formule-rekenmachine op GitHub Pages (`docs/index.html`):**
  - Losse webpagina waarop eigen meetwaarden ingevuld kunnen worden en alle rekensommen live worden doorgerekend (`cf61ce5`).

### Opgeloste fouten
- **GitHub Markdown formule-weergave ([#2](https://github.com/EvertJob/ha-cop-monitor/issues/2)):**
  - *Oorzaak:* `$$...$$` binnen opsommingen en meerdere underscores (`_`) binnen inline `$...$` werden door GitHub als cursieve Markdown geparst.
  - *Oplossing:* Alle formules in `README.md` en `docs/HANDLEIDING.md` omgezet naar ` ```math `-blokken (`c3ee09c`, `1d90f59`).
- **Interactieve rekenmachine toonde geen formulekaarten ([#3](https://github.com/EvertJob/ha-cop-monitor/issues/3)):**
  - *Oorzaak:* `el.manualCapRow` ontbrak in de elementenlijst, waardoor `calc()` afbrak met een `TypeError` vóórdat `#output` gevuld werd; daarnaast zakte de 2-koloms indeling te vroeg onder elkaar (`< 920px`).
  - *Oplossing:* Element-lookup hersteld en breekpunt verlaagd naar `640px` (`d3a1084`, `77e32cf`).

---

## [v3.0.0] — 2026-12-21

- Eerste volledige `v3`-release met SEPEMO H2/H3/H4, watercompensatie $\rho(T)\cdot c_p(T)$, Energy Integral (`°min`), Carnot/exergie, `specs.py`, stookseizoen-opslag en 4 Lovelace-kaarten met visuele editors.
