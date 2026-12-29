const CARD_I18N = {
  nl: {
    default_title: "Warmtepomp COP Monitor", sim: "SIMULATIE", idle: "Rust", live_cop: "Live COP",
    heat: "Warmte", power: "Stroom", outside: "Buiten", exergy: "Exergie",
    day_cop: "Dag-COP", heating: "Verwarming", dhw: "Tapwater", month_scop: "Maand / SCOP",
    cumulative: "Cumulatief", heat_power: "Warmte / Stroom", kwh_today: "kWh vandaag",
    cost_saving: "Kosten / Besparing", saved: "Bespaard", starts_defrost: "Starts / Defrost",
    spec_score: "Spec-score", ref_cop: "Ref. COP", heat_loss: "Warmteverlies", deg_days: "Graaddagen",
    live_cost: "Live warmteprijs", gas_eq: "Gas-eq.",
    title_lbl: "Titel", prefix_lbl: "COP Monitor prefix (bijv. warmtepomp)", cols_lbl: "Aantal kolommen (2–4)",
    ed_hero: "Toon Live COP & Vermogensbalken", ed_day: "Toon Dag-COP tegel", ed_mode: "Toon Verwarming / Tapwater tegel",
    ed_month: "Toon Maand / SCOP tegel", ed_kwh: "Toon Warmte / Stroom kWh tegel", ed_cost: "Toon Kosten / Besparing tegel",
    ed_starts: "Toon Starts / Defrost tegel", ed_spec: "Toon Spec-prestatiescore tegel",
    ed_loss: "Toon Warmteverlies (W/K) tegel", ed_live_cost: "Toon Live warmteprijs tegel",
    ed_c_ent: "Extra tegel", ed_c_lbl: "Label extra tegel",
  },
  en: {
    default_title: "Heat Pump COP Monitor", sim: "SIMULATION", idle: "Idle", live_cop: "Live COP",
    heat: "Heat", power: "Power", outside: "Outside", exergy: "Exergy",
    day_cop: "Today COP", heating: "Heating", dhw: "DHW", month_scop: "Month / SCOP",
    cumulative: "Cumulative", heat_power: "Heat / Power", kwh_today: "kWh today",
    cost_saving: "Cost / Savings", saved: "Saved", starts_defrost: "Starts / Defrost",
    spec_score: "Spec Score", ref_cop: "Ref. COP", heat_loss: "Heat Loss", deg_days: "Degree-days",
    live_cost: "Live Heat Cost", gas_eq: "Gas eq.",
    title_lbl: "Title", prefix_lbl: "COP Monitor prefix (e.g. warmtepomp)", cols_lbl: "Grid columns (2–4)",
    ed_hero: "Show Live COP & Power bars", ed_day: "Show Today COP tile", ed_mode: "Show Heating / DHW tile",
    ed_month: "Show Month / SCOP tile", ed_kwh: "Show Heat / Power kWh tile", ed_cost: "Show Cost / Savings tile",
    ed_starts: "Show Starts / Defrost tile", ed_spec: "Show Spec Performance Score tile",
    ed_loss: "Show Building Heat Loss (W/K) tile", ed_live_cost: "Show Live Heat Cost tile",
    ed_c_ent: "Custom tile", ed_c_lbl: "Custom tile label",
  },
  de: {
    default_title: "Wärmepumpe COP Monitor", sim: "SIMULATION", idle: "Ruhe", live_cop: "Live COP",
    heat: "Wärme", power: "Strom", outside: "Außen", exergy: "Exergie",
    day_cop: "Tages-COP", heating: "Heizen", dhw: "Warmwasser", month_scop: "Monat / SCOP",
    cumulative: "Kumulativ", heat_power: "Wärme / Strom", kwh_today: "kWh heute",
    cost_saving: "Kosten / Ersparnis", saved: "Gespart", starts_defrost: "Starts / Abtauen",
    spec_score: "Spec-Wert", ref_cop: "Ref. COP", heat_loss: "Wärmeverlust", deg_days: "Heizgradtage",
    live_cost: "Live Wärmepreis", gas_eq: "Gas-Äq.",
    title_lbl: "Titel", prefix_lbl: "COP Monitor Präfix (z. B. warmtepomp)", cols_lbl: "Spaltenanzahl (2–4)",
    ed_hero: "Live COP & Leistungsbalken anzeigen", ed_day: "Tages-COP Kachel anzeigen", ed_mode: "Heizen / WW Kachel anzeigen",
    ed_month: "Monat / SCOP Kachel anzeigen", ed_kwh: "Wärme / Strom kWh Kachel anzeigen", ed_cost: "Kosten / Ersparnis Kachel anzeigen",
    ed_starts: "Starts / Abtauen Kachel anzeigen", ed_spec: "Spec-Wert Kachel anzeigen",
    ed_loss: "Wärmeverlust (W/K) Kachel anzeigen", ed_live_cost: "Live Wärmepreis Kachel anzeigen",
    ed_c_ent: "Eigene Kachel", ed_c_lbl: "Bezeichnung eigene Kachel",
  },
  fr: {
    default_title: "Pompe à chaleur COP Monitor", sim: "SIMULATION", idle: "Repos", live_cop: "COP Actuel",
    heat: "Chaleur", power: "Élec.", outside: "Extérieur", exergy: "Exergie",
    day_cop: "COP Jour", heating: "Chauffage", dhw: "ECS", month_scop: "Mois / SCOP",
    cumulative: "Cumulé", heat_power: "Chaleur / Élec.", kwh_today: "kWh aujourd'hui",
    cost_saving: "Coût / Économies", saved: "Économisé", starts_defrost: "Dém. / Dégivrage",
    spec_score: "Score Spec", ref_cop: "COP Réf.", heat_loss: "Déperdition", deg_days: "DJU",
    live_cost: "Coût chaleur direct", gas_eq: "Éq. gaz",
    title_lbl: "Titre", prefix_lbl: "Préfixe COP Monitor (ex. warmtepomp)", cols_lbl: "Colonnes (2–4)",
    ed_hero: "Afficher COP Actuel & barres", ed_day: "Afficher tuile COP Jour", ed_mode: "Afficher tuile Chauffage / ECS",
    ed_month: "Afficher tuile Mois / SCOP", ed_kwh: "Afficher tuile kWh", ed_cost: "Afficher tuile Coût / Économies",
    ed_starts: "Afficher tuile Dém. / Dégivrage", ed_spec: "Afficher tuile Score Spec",
    ed_loss: "Afficher tuile Déperdition (W/K)", ed_live_cost: "Afficher tuile Coût direct",
    ed_c_ent: "Tuile personnalisée", ed_c_lbl: "Libellé tuile personnalisée",
  },
  es: {
    default_title: "Bomba de Calor COP Monitor", sim: "SIMULACIÓN", idle: "Reposo", live_cop: "COP Actual",
    heat: "Calor", power: "Eléctrica", outside: "Exterior", exergy: "Exergía",
    day_cop: "COP Día", heating: "Calefacción", dhw: "ACS", month_scop: "Mes / SCOP",
    cumulative: "Acumulado", heat_power: "Calor / Consumo", kwh_today: "kWh hoy",
    cost_saving: "Coste / Ahorro", saved: "Ahorrado", starts_defrost: "Arranques / Desesc.",
    spec_score: "Rend. Spec", ref_cop: "COP Ref.", heat_loss: "Pérdida térm.", deg_days: "Grados-día",
    live_cost: "Coste calor actual", gas_eq: "Eq. gas",
    title_lbl: "Título", prefix_lbl: "Prefijo COP Monitor (ej. warmtepomp)", cols_lbl: "Columnas (2–4)",
    ed_hero: "Mostrar COP Actual y barras", ed_day: "Mostrar tarjeta COP Día", ed_mode: "Mostrar tarjeta Calef. / ACS",
    ed_month: "Mostrar tarjeta Mes / SCOP", ed_kwh: "Mostrar tarjeta kWh", ed_cost: "Mostrar tarjeta Coste / Ahorro",
    ed_starts: "Mostrar tarjeta Arranques", ed_spec: "Mostrar tarjeta Rend. Spec",
    ed_loss: "Mostrar tarjeta Pérdida (W/K)", ed_live_cost: "Mostrar tarjeta Coste actual",
    ed_c_ent: "Tarjeta extra", ed_c_lbl: "Etiqueta tarjeta extra",
  },
  pl: {
    default_title: "Pompa Ciepła COP Monitor", sim: "SYMULACJA", idle: "Spoczynek", live_cop: "COP Teraz",
    heat: "Ciepło", power: "Prąd", outside: "Zewnątrz", exergy: "Egzeria",
    day_cop: "COP Dzień", heating: "Ogrzewanie", dhw: "CWU", month_scop: "Miesiąc / SCOP",
    cumulative: "Łącznie", heat_power: "Ciepło / Prąd", kwh_today: "kWh dziś",
    cost_saving: "Koszt / Oszczędność", saved: "Zaoszczędzono", starts_defrost: "Starty / Defrost",
    spec_score: "Wynik Spec", ref_cop: "COP Ref.", heat_loss: "Strata ciepła", deg_days: "Stopniodni",
    live_cost: "Koszt ciepła teraz", gas_eq: "Ekw. gazu",
    title_lbl: "Tytuł", prefix_lbl: "Prefiks COP Monitor (np. warmtepomp)", cols_lbl: "Liczba kolumn (2–4)",
    ed_hero: "Pokaż COP Teraz i paski mocy", ed_day: "Pokaż kafelek COP Dzień", ed_mode: "Pokaż kafelek Ogrzewanie / CWU",
    ed_month: "Pokaż kafelek Miesiąc / SCOP", ed_kwh: "Pokaż kafelek kWh", ed_cost: "Pokaż kafelek Koszt / Oszczędność",
    ed_starts: "Pokaż kafelek Starty / Defrost", ed_spec: "Pokaż kafelek Wynik Spec",
    ed_loss: "Pokaż kafelek Strata (W/K)", ed_live_cost: "Pokaż kafelek Koszt teraz",
    ed_c_ent: "Własny kafelek", ed_c_lbl: "Etykieta własnego kafelka",
  },
};

const CARD_DEFAULTS = {
  title: "",
  prefix: "warmtepomp",
  columns: 3,
  show_hero: true,
  show_day_cop: true,
  show_mode_cop: true,
  show_month_scop: true,
  show_kwh_today: true,
  show_cost_saving: true,
  show_starts_defrost: true,
  show_spec_score: true,
  show_heat_loss: true,
  show_live_cost: false,
};

class CopMonitorCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("cop-monitor-card-editor");
  }

  static getStubConfig(hass) {
    const entities = Object.keys(hass.states || {});
    const live = entities.find((e) => e.endsWith("_live_cop")) || "sensor.warmtepomp_live_cop";
    const prefix = live.replace(/^sensor\./, "").replace(/_live_cop$/, "");
    return { ...CARD_DEFAULTS, prefix };
  }

  setConfig(config) {
    this._config = { ...CARD_DEFAULTS, ...config };
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" });
    }
  }

  getCardSize() {
    return 5;
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _t(key) {
    const lang = (this._hass?.language || this._hass?.locale?.language || "en").slice(0, 2).toLowerCase();
    return (CARD_I18N[lang] || CARD_I18N.en)[key] || CARD_I18N.en[key] || key;
  }

  _ent(suffix) {
    const p = this._config.prefix;
    return this._hass?.states?.[`sensor.${p}_${suffix}`];
  }

  _val(suffix, fallback = "—") {
    const st = this._ent(suffix);
    if (!st || ["unknown", "unavailable", "None", ""].includes(st.state)) return fallback;
    return st.state;
  }

  _num(suffix, digits = 2) {
    const v = this._val(suffix, null);
    if (v === null) return "—";
    const n = Number(v);
    return Number.isFinite(n) ? n.toFixed(digits) : v;
  }

  _esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  _copColor(copStr) {
    const n = Number(copStr);
    if (!Number.isFinite(n)) return "var(--secondary-text-color)";
    if (n >= 4.0) return "#2ecc71";
    if (n >= 3.0) return "#f1c40f";
    return "#e67e22";
  }

  _render() {
    if (!this._hass || !this.shadowRoot) return;
    const cfg = this._config;
    const cols = Math.max(2, Math.min(4, Number(cfg.columns) || 3));

    const liveSt = this._ent("live_cop");
    const attrs = liveSt?.attributes || {};
    const liveCop = this._num("live_cop", 2);
    const dagCop = this._num("dag_cop", 2);
    const dagCopH2 = this._num("dag_cop_h2_zonder_buh", 2);
    const heatCop = this._num("dag_cop_verwarming", 2);
    const dhwCop = this._num("dag_cop_tapwater", 2);
    const maandCop = this._num("maand_cop", 2);
    const totaalScop = this._num("totaal_scop", 2);

    const elecKwh = this._num("dagelijks_elektrisch_verbruik", 2);
    const thermalKwh = this._num("dagelijkse_warmteopbrengst", 2);
    const buhKwh = this._num("buh_verbruik_vandaag", 2);

    const exergy = this._num("exergy_efficiency", 1) !== "—"
      ? this._num("exergy_efficiency", 1)
      : this._num("exergetisch_rendement", 1);
    const carnot = attrs.carnot_cop ?? "—";

    const starts = this._val("compressorstarts_vandaag", "0");
    const avgRun = this._ent("compressorstarts_vandaag")?.attributes?.avg_run_minutes ?? "—";
    const defrostCycles = this._ent("defrost_verbruik_vandaag")?.attributes?.defrost_cycles ?? 0;
    const costHeat = this._num("kosten_per_kwh_warmte", 3);
    const gasSaving = this._num("besparing_t_o_v_aardgas_vandaag", 2);
    const specScore = this._num("prestatiescore_t_o_v_spec", 1);
    const refCop = this._ent("prestatiescore_t_o_v_spec")?.attributes?.reference_cop ?? "—";
    const heatLoss = this._num("warmteverliescoefficient", 1);
    const degDays = this._num("graaddagen_vandaag", 1);
    const liveCost = this._num("live_kosten_per_kwh_warmte", 3);
    const gasCostEq = this._ent("live_kosten_per_kwh_warmte")?.attributes?.gas_cost_per_kwh_heat ?? "—";

    const elecW = Number(attrs.electric_power_w) || 0;
    const thermalW = Number(attrs.thermal_power_w) || 0;
    const buhW = Number(attrs.buh_power_w) || 0;
    const deltaT = attrs.delta_t_c ?? "—";
    const outsideT = attrs.outside_temp_c ?? "—";
    const mode = attrs.mode || this._t("idle");
    const simulated = Boolean(attrs.last_run_simulated);

    const barMax = Math.max(thermalW, elecW, 1);
    const elecPct = Math.min(100, Math.round((elecW / barMax) * 100));
    const thermalPct = Math.min(100, Math.round((thermalW / barMax) * 100));
    const copColor = this._copColor(liveCop);
    const title = cfg.title || this._t("default_title");

    const tiles = [];
    const addTile = (lbl, val, sub = "") => {
      tiles.push(`<div class="tile"><div class="tile-lbl">${this._esc(lbl)}</div><div class="tile-val">${this._esc(val)}</div>${sub ? `<div class="tile-sub">${this._esc(sub)}</div>` : ""}</div>`);
    };

    if (cfg.show_day_cop !== false) addTile(this._t("day_cop"), dagCop, `H2: ${dagCopH2}`);
    if (cfg.show_mode_cop !== false) addTile(this._t("heating"), heatCop, `${this._t("dhw")}: ${dhwCop}`);
    if (cfg.show_month_scop !== false) addTile(this._t("month_scop"), `${maandCop} / ${totaalScop}`, this._t("cumulative"));
    if (cfg.show_kwh_today !== false) addTile(this._t("heat_power"), `${thermalKwh} / ${elecKwh}`, this._t("kwh_today"));
    if (cfg.show_cost_saving !== false) addTile(this._t("cost_saving"), `€${costHeat}`, `${this._t("saved")}: €${gasSaving}`);
    if (cfg.show_starts_defrost !== false) addTile(this._t("starts_defrost"), `${starts}x / ${defrostCycles}x`, `Run: ${avgRun}m · BUH ${buhKwh} kWh`);
    if (cfg.show_spec_score) addTile(this._t("spec_score"), `${specScore}%`, `${this._t("ref_cop")}: ${refCop}`);
    if (cfg.show_heat_loss) addTile(this._t("heat_loss"), `${heatLoss} W/K`, `${this._t("deg_days")}: ${degDays} Kd`);
    if (cfg.show_live_cost) addTile(this._t("live_cost"), `€${liveCost}`, `${this._t("gas_eq")}: €${gasCostEq}`);

    for (let i = 1; i <= 4; i++) {
      const entId = cfg[`custom_${i}_entity`];
      if (!entId) continue;
      const st = this._hass.states[entId];
      const lbl = cfg[`custom_${i}_label`] || st?.attributes?.friendly_name || entId;
      const raw = st ? st.state : "—";
      const unit = st?.attributes?.unit_of_measurement ? ` ${st.attributes.unit_of_measurement}` : "";
      const val = ["unknown", "unavailable", "None", ""].includes(raw) ? "—" : `${raw}${unit}`;
      addTile(lbl, val);
    }

    this.shadowRoot.innerHTML = `
      <style>
        ha-card { padding: 16px; font-family: var(--paper-font-body1_-_font-family, sans-serif); }
        .header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
        .title { font-size: 16px; font-weight: 600; color: var(--primary-text-color); }
        .badges { display: flex; gap: 6px; align-items: center; }
        .badge { font-size: 11px; font-weight: 600; padding: 3px 8px; border-radius: 999px; background: rgba(var(--rgb-primary-color, 0, 122, 255), 0.14); color: var(--primary-text-color); }
        .badge.sim { background: rgba(243, 156, 18, 0.22); color: #f39c12; }
        .hero { display: grid; grid-template-columns: auto 1fr; gap: 16px; align-items: center; padding: 12px 14px; border-radius: 12px; background: rgba(127, 127, 127, 0.08); margin-bottom: 14px; }
        .cop-big { text-align: center; min-width: 82px; }
        .cop-val { font-size: 30px; font-weight: 700; line-height: 1.1; color: ${copColor}; }
        .cop-lbl { font-size: 11px; color: var(--secondary-text-color); margin-top: 2px; }
        .bars { display: flex; flex-direction: column; gap: 8px; }
        .bar-row { display: flex; flex-direction: column; gap: 3px; }
        .bar-meta { display: flex; justify-content: space-between; font-size: 12px; color: var(--secondary-text-color); }
        .bar-meta strong { color: var(--primary-text-color); }
        .track { height: 7px; border-radius: 999px; background: rgba(127, 127, 127, 0.18); overflow: hidden; }
        .fill-th { height: 100%; width: ${thermalPct}%; background: linear-gradient(90deg, #00b4d8, #2ecc71); border-radius: 999px; }
        .fill-el { height: 100%; width: ${elecPct}%; background: linear-gradient(90deg, #ff9f43, #ee5253); border-radius: 999px; }
        .sub-meta { display: flex; flex-wrap: wrap; gap: 10px; font-size: 11px; color: var(--secondary-text-color); margin-top: 2px; }
        .grid { display: grid; grid-template-columns: repeat(${cols}, 1fr); gap: 8px; }
        @media (max-width: 480px) { .grid { grid-template-columns: repeat(2, 1fr); } }
        .tile { padding: 9px 10px; border-radius: 10px; background: rgba(127, 127, 127, 0.07); min-width: 0; }
        .tile-lbl { font-size: 11px; color: var(--secondary-text-color); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .tile-val { font-size: 15px; font-weight: 600; color: var(--primary-text-color); margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .tile-sub { font-size: 10px; color: var(--secondary-text-color); margin-top: 1px; }
      </style>
      <ha-card>
        <div class="header">
          <div class="title">${this._esc(title)}</div>
          <div class="badges">
            ${simulated ? `<span class="badge sim">${this._esc(this._t("sim"))}</span>` : ""}
            <span class="badge">${this._esc(mode)}</span>
          </div>
        </div>

        ${cfg.show_hero !== false ? `
        <div class="hero">
          <div class="cop-big">
            <div class="cop-val">${this._esc(liveCop)}</div>
            <div class="cop-lbl">${this._esc(this._t("live_cop"))}</div>
          </div>
          <div class="bars">
            <div class="bar-row">
              <div class="bar-meta"><span>${this._t("heat")}</span><strong>${Math.round(thermalW)} W</strong></div>
              <div class="track"><div class="fill-th"></div></div>
            </div>
            <div class="bar-row">
              <div class="bar-meta"><span>${this._t("power")}${buhW > 0 ? ` (BUH ${Math.round(buhW)} W)` : ""}</span><strong>${Math.round(elecW)} W</strong></div>
              <div class="track"><div class="fill-el"></div></div>
            </div>
            <div class="sub-meta">
              <span>ΔT: <b>${this._esc(deltaT)} °C</b></span>
              <span>${this._esc(this._t("outside"))}: <b>${this._esc(outsideT)} °C</b></span>
              <span>${this._esc(this._t("exergy"))}: <b>${this._esc(exergy)}%</b> (Carnot ${this._esc(carnot)})</span>
            </div>
          </div>
        </div>` : ""}

        ${tiles.length ? `<div class="grid">${tiles.join("")}</div>` : ""}
      </ha-card>
    `;
  }
}

if (!customElements.get("cop-monitor-card")) {
  customElements.define("cop-monitor-card", CopMonitorCard);
}

class CopMonitorCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...CARD_DEFAULTS, ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._form) this._form.hass = hass;
    this._render();
  }

  _render() {
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    const lang = (this._hass?.language || this._hass?.locale?.language || "en").slice(0, 2).toLowerCase();
    const tr = CARD_I18N[lang] || CARD_I18N.en;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) => s.label || s.name;
      this._form.addEventListener("value-changed", (ev) => {
        this._config = ev.detail.value;
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config }, bubbles: true, composed: true }));
      });
      this.shadowRoot.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = this._config || {};
    this._form.schema = [
      { name: "title", label: tr.title_lbl, selector: { text: {} } },
      { name: "prefix", label: tr.prefix_lbl, selector: { text: {} } },
      { name: "columns", label: tr.cols_lbl, selector: { number: { min: 2, max: 4, step: 1, mode: "box" } } },
      { name: "show_hero", label: tr.ed_hero, selector: { boolean: {} } },
      { name: "show_day_cop", label: tr.ed_day, selector: { boolean: {} } },
      { name: "show_mode_cop", label: tr.ed_mode, selector: { boolean: {} } },
      { name: "show_month_scop", label: tr.ed_month, selector: { boolean: {} } },
      { name: "show_kwh_today", label: tr.ed_kwh, selector: { boolean: {} } },
      { name: "show_cost_saving", label: tr.ed_cost, selector: { boolean: {} } },
      { name: "show_starts_defrost", label: tr.ed_starts, selector: { boolean: {} } },
      { name: "show_spec_score", label: tr.ed_spec, selector: { boolean: {} } },
      { name: "show_heat_loss", label: tr.ed_loss, selector: { boolean: {} } },
      { name: "show_live_cost", label: tr.ed_live_cost, selector: { boolean: {} } },
      { name: "custom_1_entity", label: `${tr.ed_c_ent} 1`, selector: { entity: {} } },
      { name: "custom_1_label", label: `${tr.ed_c_lbl} 1`, selector: { text: {} } },
      { name: "custom_2_entity", label: `${tr.ed_c_ent} 2`, selector: { entity: {} } },
      { name: "custom_2_label", label: `${tr.ed_c_lbl} 2`, selector: { text: {} } },
      { name: "custom_3_entity", label: `${tr.ed_c_ent} 3`, selector: { entity: {} } },
      { name: "custom_3_label", label: `${tr.ed_c_lbl} 3`, selector: { text: {} } },
      { name: "custom_4_entity", label: `${tr.ed_c_ent} 4`, selector: { entity: {} } },
      { name: "custom_4_label", label: `${tr.ed_c_lbl} 4`, selector: { text: {} } },
    ];
  }
}

if (!customElements.get("cop-monitor-card-editor")) {
  customElements.define("cop-monitor-card-editor", CopMonitorCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "cop-monitor-card")) {
  window.customCards.push({
    type: "cop-monitor-card",
    name: "COP Monitor Card",
    preview: true,
    description: "Customizable KPI card with toggles, column control, and up to 4 custom entity tiles.",
  });
}
