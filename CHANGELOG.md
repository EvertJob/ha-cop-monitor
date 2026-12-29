# Changelog

All notable changes, new features, and bug fixes for **COP Monitor for Home Assistant** are documented in this file and linked to their corresponding GitHub Issues.

---

## [v3.4.1] — 2026-12-29

### Fixed (HACS / Marketplace Review Follow-Up)
- **`simulate_sample` attribute names:** Fixed `AttributeError` by reading `sim_calc.last_thermal_w` and `sim_calc.last_delta_t` (matching `CopCalculator`), covered by a coordinator unit test.
- **`backfill_history` statistics & season safety:**
  - Fixed `AttributeError` on `StatisticData` (`TypedDict`) by using dictionary indexing (`["sum"]`) instead of attribute access.
  - Imported backfilled energy and COP statistics strictly **before** each sensor's first existing statistic, with cumulative energy sums aligned to end seamlessly at that first existing sum (preventing jumps or short-term statistic mismatches).
  - Swapped in rebuilt season curve (`temp_bins`/`recent_samples`) and heat-loss accumulators only when they actually contain data.
- **Active Control baseline preservation & automatic restore:**
  - Reads and persists the user's current device offset (`baseline_offset`) before the first active write; skips writing if the entity cannot be read.
  - Applies active adjustments relative to `baseline_offset` (clamped to the target `number` entity's bounds) instead of overwriting with `0.0`.
  - Automatically restores the exact stored `baseline_offset` during defrost/holiday mode, when switching back to Shadow Mode, when changing target entity, or when unloading/removing the integration.
  - Documented Shadow Mode and Active Control in `README.md` and `docs/MANUAL.md`.
- **Card HTML escaping:** Added `_esc()` to all remaining `_num()` and WebSocket/period values inserted into `innerHTML` in `cop-monitor-banner-card.js`, `cop-monitor-card.js`, and `cop-monitor-curve-card.js`.
- **Tests:** Added coordinator/service unit tests (`tests/test_coordinator_services.py`) covering `simulate_sample`, `backfill_history`, `export_report`, and Active Control baseline/restore lifecycle.

---

## [v3.4.0] — 2026-12-29

### Security & Stability (HACS / Marketplace Review Fixes)
- **Removed `/config/www/` file export from `export_report`:** Removed `save_to_www` and `/local/` file writing so household energy/temperature reports are only returned directly via the service response (`SupportsResponse.ONLY`).
- **XSS prevention in all 4 Lovelace cards:** Escaped all entity names, states, units, attributes, and card config text with `_esc()` before inserting into `innerHTML` in `cop-monitor-card.js`, `cop-monitor-banner-card.js`, `cop-monitor-flow-card.js`, and `cop-monitor-curve-card.js`.
- **Isolated `simulate_sample` dry-run:** Runs simulations on a temporary `CopCalculator` instance and returns the computed result via service response (`SupportsResponse.OPTIONAL`) without polluting real daily/monthly/season/total counters or long-term statistics.
- **Safe `backfill_history` statistics & season swap:**
  - Built season bins, curve samples, and heat-loss totals in a temporary calculator and only swapped them in when `hours_processed > 0`.
  - Carried the running `sum` forward chronologically for unprocessed/idle hours in the 14-day window instead of assigning the final total sum to idle hours.

### Added (Phase 0/1 Smart Control — [#18](https://github.com/EvertJob/ha-cop-monitor/issues/18), [#19](https://github.com/EvertJob/ha-cop-monitor/issues/19))

### Added
- **Central Write Layer & Shadow Mode (`controller.py`):**
  - Implemented `SmartControlController` with `clamp(base_autotuner_offset + price_optimizer_offset, -3.5, +3.5)` and `shadow` mode default (logs & previews without writing to the heat pump).
  - Added hardware safety precedence (defrost & holiday mode override), clean-hour filter (`solar < 100 W/m²`, `dT_out < 2 °C`), daily autotuner stepping (`±0.5 °C`, clamp `±3.0 °C`), and modular PV surplus handling (`0 W` when no PV sensors are configured).
- **Dynamic Config/Options Flow & New Sensors:**
  - Added optional entity selectors with auto-suggestions for Daikin offset (`number.*`), solar irradiance (`W/m²`), P1/Equalizer grid import & export, PV generation, Easee EV power/status, weather, and holiday mode, plus configurable `control_mode`, `ev_phase_mode`, `ev_min_surplus_w`, `pv_priority`, and Daikin 2-point heating curve (`[1-00]..[1-03]`) in all 6 languages.
  - Added `Shadow Effectieve Offset`, `Stooklijn Doeltemperatuur`, and `Autotuner Schone Meeturen` sensors plus unit tests in `tests/test_controller.py`.

---

## [v3.3.0] — 2026-12-22

### Added
- **Full GUI Customization, Section Toggles & Custom Entity Tiles across all 4 Lovelace Cards ([#21](https://github.com/EvertJob/ha-cop-monitor/issues/21)):**
  - **`cop-monitor-card`:** Added visual GUI toggles for every section/KPI (`show_hero`, `show_day_cop`, `show_mode_cop`, `show_month_scop`, `show_kwh_today`, `show_cost_saving`, `show_starts_defrost`, `show_spec_score`, `show_heat_loss`, `show_live_cost`), configurable grid columns (`2`–`4`), and 4 custom entity tile slots (`custom_1_entity`/`label` through `custom_4_entity`/`label`) with automatic numeric/unit formatting.
  - **`cop-monitor-banner-card`:** Added visual GUI toggles (`show_integral`, `show_power_in`, `show_power_out`, `show_cop_scop`) and 2 custom extra metric slots (`extra_1_entity`/`label`, `extra_2_entity`/`label`).
  - **`cop-monitor-curve-card`:** Added visual GUI toggles and defaults (`show_legend`, `show_silent_bar`, `show_season_box`, `show_period_compare`, `default_zoom`, `default_period`).
  - **`cop-monitor-flow-card`:** Added visual GUI toggles (`show_dhw_tank`, `show_chips`) and 2 custom bottom status chip slots (`custom_chip_1_entity`/`label`, `custom_chip_2_entity`/`label`) supporting both binary and sensor entities.
  - All new options and editor labels are localized in all 6 supported languages (`EN`, `NL`, `DE`, `FR`, `ES`, `PL`).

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
