# Changelog

All notable changes, new features, and bug fixes for **COP Monitor for Home Assistant** are documented in this file and linked to their corresponding GitHub Issues.

---

## [v3.2.0] — 2026-12-22

### Added
- **Full Multilingual Support (`EN`, `NL`, `DE`, `FR`, `ES`, `PL`) ([#17](https://github.com/EvertJob/ha-cop-monitor/issues/17)):**
  - Added integration translations (`translations/en.json`, `nl.json`, `de.json`, `fr.json`, `es.json`, `pl.json`) for the full Config Flow and Options Flow.
  - Added automatic `hass.language` switching across all 4 Lovelace cards (`cop-monitor-banner-card`, `cop-monitor-card`, `cop-monitor-curve-card`, `cop-monitor-flow-card`) and their visual editors.
- **GitHub Repository Bots ([#11](https://github.com/EvertJob/ha-cop-monitor/issues/11)):**
  - **Dependabot** (`.github/dependabot.yml`): weekly automated PRs for GitHub Actions updates.
  - **Issue & PR Triage Bot** (`.github/workflows/triage-bot.yml`): automatic labeling and welcome comments on new issues and PRs.
  - **Release Drafter** (`.github/workflows/release-drafter.yml` & `.github/release-drafter.yml`): maintains draft release notes grouped by category.
  - **Stale Bot** (`.github/workflows/stale.yml`): marks inactive issues/PRs after 60 days and closes after 14 days without activity.
- **Bilingual GitHub Pages Portal & English Documentation:**
  - Rewrote all repository documentation (`README.md`, `docs/MANUAL.md`, `docs/ROADMAP.md`, `docs/ideas/`) in English and built an interactive `EN / NL` GitHub Pages portal (`docs/index.html`).

---

## [v3.1.1] — 2026-12-22

### Added
- **Spec Performance Score & Diagnostics (`binary_sensor`) ([#5](https://github.com/EvertJob/ha-cop-monitor/issues/5)):**
  - Added `Spec Performance Score` (`%`) comparing Live COP against the interpolated `specs.py` curve at the current outside temperature.
  - Added diagnostic `binary_sensor` entities for `Short-Cycling Detection` (`< 18 min` avg runtime with `>= 4` starts) and `Frequent Defrost` (`>= 3` cycles and `>= 12%` loss or `< 50 min` interval).
- **Universal Card Entity Detection ([#6](https://github.com/EvertJob/ha-cop-monitor/issues/6)):**
  - Exposed configured entities in `Live COP` attributes so `cop-monitor-flow-card.js` auto-detects entities across any heat pump brand.
- **Live Cost per kWh Heat ([#7](https://github.com/EvertJob/ha-cop-monitor/issues/7)):**
  - Added `Live Cost per kWh Heat` (`€/kWh = electricity_price / Live COP`) with `gas_cost_per_kwh_heat` and `cheaper_than_gas` attributes for dynamic tariff automations.
- **Automated `pytest` Suite & CI ([#8](https://github.com/EvertJob/ha-cop-monitor/issues/8)):**
  - Added unit tests in `tests/test_calculator.py` and `.github/workflows/tests.yml`.
- **Season Report Export (`cop_monitor.export_report`) ([#9](https://github.com/EvertJob/ha-cop-monitor/issues/9)):**
  - Added service to export heating season totals, `1 °C` bins, and heat loss as Markdown or CSV (optionally saved to `/config/www/`).

### Fixed
- **CI Validation (`hassfest` & `pytest`) ([#10](https://github.com/EvertJob/ha-cop-monitor/issues/10)):**
  - Added `recorder` to `after_dependencies` in `manifest.json` and stubbed `homeassistant.const.Platform` in `tests/test_calculator.py`.
- **Smooth Flow Card Animations ([#4](https://github.com/EvertJob/ha-cop-monitor/issues/4)):**
  - Mounted SVG and CSS once (`_mount()`) in `cop-monitor-flow-card.js` so animations no longer stutter on Home Assistant state updates (`b0b7a72`).

---

## [v3.0.2] — 2026-12-21

### Added
- **6 New Analytics Sensors, History Backfill, Daikin `EHVX08S23EJ6V` & Dynamic Curve Card ([#1](https://github.com/EvertJob/ha-cop-monitor/issues/1)):**
  - Added average runtime per start, building heat loss (`W/K`), heating degree days (`Kd`), `kWh/Kd`, defrost loss (`%`), and DHW share (`%`).
  - Added `cop_monitor.backfill_history` service, `daikin_ehvx08s23ej6v` reference curve, interactive curve card (`cop-monitor-curve-card.js`) with clickable legend, auto-scaling axes, hover tooltip, and period/YoY comparison (`cop_monitor/get_period_stats`).
- **Interactive Formula Calculator (`docs/index.html`):**
  - Added live browser calculator on GitHub Pages.

### Fixed
- **GitHub Markdown Math Rendering ([#2](https://github.com/EvertJob/ha-cop-monitor/issues/2)):**
  - Converted display formulas to ` ```math ` fenced blocks (`c3ee09c`, `1d90f59`).
- **Interactive Calculator JS `TypeError` ([#3](https://github.com/EvertJob/ha-cop-monitor/issues/3)):**
  - Fixed missing `manualCapRow` lookup and lowered responsive column breakpoint to `640px` (`d3a1084`, `77e32cf`).

---

## [v3.0.0] — 2026-12-21

- Initial `v3` release with SEPEMO H2/H3/H4, temperature-compensated water capacity $\rho(T)\cdot c_p(T)$, Energy Integral (`°min`), Carnot/exergy efficiency, `specs.py`, heating season tracking, and 4 Lovelace cards with visual editors.
