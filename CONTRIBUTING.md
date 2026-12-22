# Contributing & AI Agent Workflow Instructions

This document defines the mandatory workflow for all future issues, bug fixes, feature requests, and architecture RFCs in **`EvertJob/ha-cop-monitor`**.

---

## 1. Language & Documentation Policy
- **GitHub Repository (English-first):** All READMEs, manuals (`docs/MANUAL.md`), RFCs (`docs/ideas/*.md`), Roadmap (`docs/ROADMAP.md`), Changelog (`CHANGELOG.md`), GitHub Issues, PRs, commit messages, and workflow bots MUST be written in **English**.
- **GitHub Pages Portal (`docs/index.html`):** Must remain **bilingual (`EN` / `NL`)** with a working language switcher that translates all sections, tables, and interactive calculator formulas live.
- **Home Assistant Integration & Cards:** Keep all 6 languages (`en`, `nl`, `de`, `fr`, `es`, `pl`) in `translations/*.json` and all 4 `frontend/cop-monitor-*.js` cards in sync.

## 2. Standard Workflow for Every Bug Fix or Feature
1. **Create a GitHub Issue first** (`gh issue create`) with clear description and labels (`bug`, `enhancement`, `documentation`, etc.).
2. **Implement & Test:**
   - Update `custom_components/cop_monitor/` and sync with the live Home Assistant directory (`z:\custom_components\cop_monitor\`).
   - Add or update unit tests in `tests/test_calculator.py`.
3. **Update `CHANGELOG.md`** and `docs/index.html` / `docs/MANUAL.md` if entities, services, or formulas changed.
4. **Commit & Link:** Include `Fixes #<issue_number>` in the commit message so GitHub links and closes the issue automatically.
5. **Verify CI & Project Board:** Ensure `Pytest Unit Tests`, `hassfest`, and `HACS` pass, and update **GitHub Project #3** (`Status: Done`).

## 3. Standard Workflow for New Ideas / RFCs
1. Evaluate all **10 mandatory facets** (Thermodynamics & Hardware Safety, Energy & Finance, Data/Entities, Algorithm/State Machine, Fail-Safes, UX, Data Retention/KPIs, Scalability, Prerequisites, Adopt/Extend/Build).
2. Write the RFC in `docs/ideas/NNN-short-slug.md` using `.github/ISSUE_TEMPLATE/idea-rfc.md`.
3. Enforce the **Shared Architecture Rules**:
   - Single central write layer: `effective_offset = clamp(base_autotuner_offset + price_optimizer_offset, -3.5, +3.5)`
   - **Shadow Mode (>= 14 days)** before active actuation
   - **Hardware safety over price** (defrost, legionella, freeze protection, `T_room < T_min`)
4. Create the corresponding GitHub Issue, link it in `docs/ideas/README.md`, `docs/ROADMAP.md`, and **GitHub Project #3**.
