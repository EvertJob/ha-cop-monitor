# Roadmap — COP Monitor & Smart Heatpump Control

Dit document geeft het complete ontwikkelpad weer voor **COP Monitor** en het gekoppelde **Smart Heatpump & Energy Control** project ([EPIC #20](https://github.com/EvertJob/ha-cop-monitor/issues/20)).

---

## Overzicht per Fase

```mermaid
flowchart LR
    V32["✅ v3.2.0 Basis<br/>COP Monitor, 4 Kaarten,<br/>6 Talen, CI & Bots"] --> F0["Fase 0<br/>Centrale Schrijflaag<br/>& Guards"]
    F0 --> F1["Fase 1<br/>Sensoren, Daikin Write<br/>& Easee/Weer"]
    F1 --> F2["Fase 2<br/>Shadow Mode >= 14d<br/>& Plotly Baseline"]
    F2 --> F3["Fase 3<br/>Actieve Aansturing<br/>RFC-001 & RFC-002"]
    F3 --> F4["Fase 4<br/>Genormaliseerde A/B<br/>& Finetuning"]
    F4 --> V40["🚀 Backlog / v4.0<br/>Multi-merk Specs,<br/>EMHASS & HACS Default"]
```

---

## ✅ Gerealiseerd (`v3.0.0` – `v3.2.0`)
- Event-driven COP/SCOP/SEER rekenengine (`SEPEMO H2/H3/H4`, watercompensatie $\rho(T)\cdot c_p(T)$, trapezium-integratie).
- `Energy Integral (°min)`, `Warmteverliescoëfficiënt (W/K)`, `Graaddagen (Kd)`, `kWh/Kd`, `Defrost-verlies (%)`, `Tapwater-aandeel (%)`, `Prestatiescore t.o.v. spec (%)`, `Live kosten per kWh warmte (€/kWh)`.
- Diagnostische `binary_sensor`-entiteiten: `Pendel-detectie` en `Frequente defrost`.
- Services: `simulate_sample`, `backfill_history` (tot 10 jaar LTS) en `export_report` (CSV / Markdown).
- 4 interactieve Lovelace-kaarten in **6 talen** (`NL`, `EN`, `DE`, `FR`, `ES`, `PL`), inclusief vloeiende SVG-animaties en periode-/jaarvergelijking (YoY).
- Interactieve [formule-rekenmachine](https://evertjob.github.io/ha-cop-monitor/) op GitHub Pages, `pytest` CI, `hassfest`, `HACS` en repository-bots.

---

## 🔨 Actieve Roadmap ([EPIC #20](https://github.com/EvertJob/ha-cop-monitor/issues/20))

### Fase 0 — Architectuur & Centrale Schrijflaag
- [ ] Eén centrale schrijflaag inrichten: `effectieve_offset = clamp(basis_autotuner_offset + prijs_optimizer_offset, -3.5, +3.5)`.
- [ ] Harde hardware-veiligheidsguards (defrost, legionella, vorstbeveiliging, `T_kamer < T_min`) en 2-uurs `MANUAL_OVERRIDE`.

### Fase 1 — Sensoren & Hardware-koppeling
- [ ] Schrijftoegang voor Daikin Altherma stooklijn-offset en DHW-aansturing verifiëren.
- [ ] Easee + Equalizer (fasestromen + `input_number.ev_min_power_w`), P1-meter, EPEX-prijzen (`Nordpool`/`ENTSO-E`/`Tibber`) en zoninstraling (`W/m²`) koppelen.

### Fase 2 — Shadow Mode (minimaal 14 dagen)
- [ ] **[RFC-001 (#18)](https://github.com/EvertJob/ha-cop-monitor/issues/18):** Shadow Mode voor `Warmteprijs(t) = Stroomprijs(t) / COP_hat(t)` en Easee/DHW PV-advies.
- [ ] **[RFC-002 (#19)](https://github.com/EvertJob/ha-cop-monitor/issues/19):** Shadow Mode voor schone-meeturen-filter + **Plotly stooklijn-scatterplot** op dashboard.
- [ ] Genormaliseerde baseline vastleggen (`kWh/Kd`, `€/Kd`, zoninstraling, wind, starts/dag).

### Fase 3 — Actieve Aansturing & Fail-Safes
- [ ] **RFC-002 activeren:** Max `1× per 24 uur`, stap `±0,5 °C`, harde software-clamp `±3,0 °C`.
- [ ] **RFC-001 activeren:** Lichte stooklijn-offset (`±1,5 à 2,0 °C`), min. `30 min` houd-tijd, min. `20 min` compressordraaitijd, `20 min` Easee/DHW anti-dans lockout.
- [ ] Fail-safes testen (API-uitval, HA-herstart, handmatige override, `T_max`-guard).

### Fase 4 — Evaluatie & Finetuning
- [ ] 2×14 dagen genormaliseerde A/B-vergelijking (`kWh/Kd`, `€/Kd`, zon, wind) uitvoeren.
- [ ] Comfortbandbreedte, PV-drempels en stooklijn-parameters finetunen.

---

## 🚀 Toekomst / Backlog (`v3.3+` & `v4.0`)
- **Multi-merk referentiecurves (`specs.py`):** Uitbreiden naast Daikin Altherma 3 met o.a. Weheat, Mitsubishi Ecodan, Vaillant aroTHERM en Panasonic Aquarea.
- **EMHASS / Predbat koppeling:** Rechtstreeks exporteren van de actuele `1 °C`-COP-curve uit `cop_monitor` naar externe LP-optimizers.
- **HACS Default opname:** Integratie aanmelden in `hacs/default` zodra de basis stabiel draait en alle documentatie/branding compleet is.
