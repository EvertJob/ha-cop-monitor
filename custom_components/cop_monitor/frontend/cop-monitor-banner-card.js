const BANNER_I18N = {
  nl: {
    status: "Bedrijfsstatus", active: "Compressor actief", idle: "In rust",
    defrost: "Ontdooien", standby: "Stand-by", heating: "Verwarmen", dhw: "Tapwater", cooling: "Koelen", running: "Actief",
    unchanged: "Ongewijzigd sinds", hour_short: "u",
    power_in: "Opname", elec_live: "Elektrisch actueel", in_today: "Opname vandaag", elec: "Elektrisch",
    power_out: "Afgifte", therm_live: "Thermisch actueel", out_today: "Afgifte vandaag", therm: "Thermisch",
    cop_live: "COP Actueel", out_over_in: "Afgifte / opname", cop_today: "COP Vandaag",
    goal: "Doel", outside: "Buiten", scop: "SCOP", prefix_lbl: "COP Monitor prefix (bijv. warmtepomp)",
    ed_ei: "Toon Energy Integral (°min)", ed_in: "Toon Opname (W & kWh)", ed_out: "Toon Afgifte (W & kWh)", ed_cop: "Toon COP & SCOP",
    ed_ex_ent: "Extra vakje", ed_ex_lbl: "Label extra vakje",
  },
  en: {
    status: "Operating status", active: "Compressor active", idle: "Idle",
    defrost: "Defrost", standby: "Standby", heating: "Heating", dhw: "DHW", cooling: "Cooling", running: "Active",
    unchanged: "Unchanged for", hour_short: "h",
    power_in: "Input", elec_live: "Live electric", in_today: "Input today", elec: "Electric",
    power_out: "Output", therm_live: "Live thermal", out_today: "Output today", therm: "Thermal",
    cop_live: "Live COP", out_over_in: "Output / input", cop_today: "Today COP",
    goal: "Target", outside: "Outside", scop: "SCOP", prefix_lbl: "COP Monitor prefix (e.g. warmtepomp)",
    ed_ei: "Show Energy Integral (°min)", ed_in: "Show Input (W & kWh)", ed_out: "Show Output (W & kWh)", ed_cop: "Show COP & SCOP",
    ed_ex_ent: "Extra metric", ed_ex_lbl: "Extra metric label",
  },
  de: {
    status: "Betriebsstatus", active: "Kompressor aktiv", idle: "Ruhezustand",
    defrost: "Abtauen", standby: "Stand-by", heating: "Heizen", dhw: "Warmwasser", cooling: "Kühlen", running: "Aktiv",
    unchanged: "Unverändert seit", hour_short: "Std",
    power_in: "Aufnahme", elec_live: "Elektrisch aktuell", in_today: "Aufnahme heute", elec: "Elektrisch",
    power_out: "Abgabe", therm_live: "Thermisch aktuell", out_today: "Abgabe heute", therm: "Thermisch",
    cop_live: "COP Aktuell", out_over_in: "Abgabe / Aufnahme", cop_today: "COP Heute",
    goal: "Ziel", outside: "Außen", scop: "SCOP", prefix_lbl: "COP Monitor Präfix (z. B. warmtepomp)",
    ed_ei: "Energy Integral anzeigen", ed_in: "Aufnahme anzeigen", ed_out: "Abgabe anzeigen", ed_cop: "COP & SCOP anzeigen",
    ed_ex_ent: "Zusatzfeld", ed_ex_lbl: "Bezeichnung Zusatzfeld",
  },
  fr: {
    status: "État de fonctionnement", active: "Compresseur actif", idle: "En veille",
    defrost: "Dégivrage", standby: "Veille", heating: "Chauffage", dhw: "ECS", cooling: "Refroidissement", running: "Actif",
    unchanged: "Inchangé depuis", hour_short: "h",
    power_in: "Consommation", elec_live: "Électrique actuel", in_today: "Conso. aujourd'hui", elec: "Électrique",
    power_out: "Production", therm_live: "Thermique actuel", out_today: "Prod. aujourd'hui", therm: "Thermique",
    cop_live: "COP Actuel", out_over_in: "Production / conso.", cop_today: "COP Aujourd'hui",
    goal: "Cible", outside: "Extérieur", scop: "SCOP", prefix_lbl: "Préfixe COP Monitor (ex. warmtepomp)",
    ed_ei: "Afficher Energy Integral", ed_in: "Afficher Consommation", ed_out: "Afficher Production", ed_cop: "Afficher COP & SCOP",
    ed_ex_ent: "Champ supplémentaire", ed_ex_lbl: "Libellé champ supplémentaire",
  },
  es: {
    status: "Estado operativo", active: "Compresor activo", idle: "En reposo",
    defrost: "Desescarche", standby: "Stand-by", heating: "Calefacción", dhw: "ACS", cooling: "Refrigeración", running: "Activo",
    unchanged: "Sin cambios desde", hour_short: "h",
    power_in: "Consumo", elec_live: "Eléctrico actual", in_today: "Consumo hoy", elec: "Eléctrico",
    power_out: "Producción", therm_live: "Térmico actual", out_today: "Producción hoy", therm: "Térmico",
    cop_live: "COP Actual", out_over_in: "Producción / consumo", cop_today: "COP Hoy",
    goal: "Objetivo", outside: "Exterior", scop: "SCOP", prefix_lbl: "Prefijo COP Monitor (ej. warmtepomp)",
    ed_ei: "Mostrar Energy Integral", ed_in: "Mostrar Consumo", ed_out: "Mostrar Producción", ed_cop: "Mostrar COP & SCOP",
    ed_ex_ent: "Campo extra", ed_ex_lbl: "Etiqueta campo extra",
  },
  pl: {
    status: "Stan pracy", active: "Sprężarka aktywna", idle: "Spoczynek",
    defrost: "Odszranianie", standby: "Czuwanie", heating: "Ogrzewanie", dhw: "CWU", cooling: "Chłodzenie", running: "Aktywna",
    unchanged: "Bez zmian od", hour_short: "godz.",
    power_in: "Pobór", elec_live: "Elektryczna teraz", in_today: "Pobór dziś", elec: "Elektryczna",
    power_out: "Oddawanie", therm_live: "Cieplna teraz", out_today: "Oddawanie dziś", therm: "Cieplna",
    cop_live: "COP Teraz", out_over_in: "Ciepło / prąd", cop_today: "COP Dziś",
    goal: "Cel", outside: "Zewnątrz", scop: "SCOP", prefix_lbl: "Prefiks COP Monitor (np. warmtepomp)",
    ed_ei: "Pokaż Energy Integral", ed_in: "Pokaż Pobór", ed_out: "Pokaż Oddawanie", ed_cop: "Pokaż COP & SCOP",
    ed_ex_ent: "Dodatkowe pole", ed_ex_lbl: "Etykieta dodatkowego pola",
  },
};

const BANNER_DEFAULTS = {
  prefix: "warmtepomp",
  show_integral: true,
  show_power_in: true,
  show_power_out: true,
  show_cop_scop: true,
};

class CopMonitorBannerCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("cop-monitor-banner-card-editor");
  }

  static getStubConfig(hass) {
    const entities = Object.keys(hass.states || {});
    const live = entities.find((e) => e.endsWith("_live_cop")) || "sensor.warmtepomp_live_cop";
    const prefix = live.replace(/^sensor\./, "").replace(/_live_cop$/, "");
    return { ...BANNER_DEFAULTS, prefix };
  }

  setConfig(config) {
    this._config = { ...BANNER_DEFAULTS, ...config };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
  }

  getCardSize() {
    return 3;
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _t(key) {
    const lang = (this._hass?.language || this._hass?.locale?.language || "en").slice(0, 2).toLowerCase();
    return (BANNER_I18N[lang] || BANNER_I18N.en)[key] || BANNER_I18N.en[key] || key;
  }

  _ent(suffix) {
    return this._hass?.states?.[`sensor.${this._config.prefix}_${suffix}`];
  }

  _num(suffix, digits = 1, fallback = "—") {
    const st = this._ent(suffix);
    if (!st || ["unknown", "unavailable", "None", ""].includes(st.state)) return fallback;
    const n = Number(st.state);
    return Number.isFinite(n) ? n.toFixed(digits) : st.state;
  }

  _sinceText(iso) {
    if (!iso) return "";
    const diffMin = Math.max(0, Math.round((Date.now() - new Date(iso).getTime()) / 60000));
    if (diffMin < 60) return `${this._t("unchanged")} ${diffMin} min`;
    const h = Math.floor(diffMin / 60);
    const m = diffMin % 60;
    return `${this._t("unchanged")} ${h}${this._t("hour_short")} ${m}m`;
  }

  _modeLabel(modeClass, isRunning) {
    if (modeClass === "defrost") return this._t("defrost");
    if (!isRunning) return this._t("standby");
    if (modeClass === "heating") return this._t("heating");
    if (modeClass === "dhw") return this._t("dhw");
    if (modeClass === "cooling") return this._t("cooling");
    return this._t("running");
  }

  _esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  _render() {
    if (!this._hass || !this.shadowRoot) return;
    const cfg = this._config;
    const liveSt = this._ent("live_cop");
    const attrs = liveSt?.attributes || {};

    const elecW = Math.round(Number(attrs.electric_power_w) || 0);
    const thermalW = Math.round(Number(attrs.thermal_power_w) || 0);
    const isRunning = elecW >= 100 || thermalW > 0;
    const modeLabel = this._modeLabel(attrs.mode_class || "idle", isRunning);
    const since = this._sinceText(attrs.status_since);

    const elecKwh = this._num("dagelijks_elektrisch_verbruik", 1, "0.0");
    const thermalKwh = this._num("dagelijkse_warmteopbrengst", 1, "0.0");
    const liveCop = this._num("live_cop", 1, "—");
    const dagCop = this._num("dag_cop", 1, "—");
    const scop = this._num("totaal_scop", 2, "—");

    const integral = attrs.energy_integral_deg_min ?? this._num("energy_integral", 0, "0");
    const roomSet = attrs.room_setpoint_c != null ? `${Number(attrs.room_setpoint_c).toFixed(0)}°` : "—";
    const outsideT = attrs.outside_temp_c != null ? `${Number(attrs.outside_temp_c).toFixed(0)}°` : "—";

    const cols = [];
    cols.push(`
      <div class="col">
        <div>
          <div class="cap">${this._t("status")}</div>
          <div class="status-main">${this._esc(modeLabel)}</div>
          <div class="sub">${this._esc(isRunning ? this._t("active") : this._t("idle"))}</div>
          <div class="sub">${this._esc(since)}</div>
        </div>
        ${cfg.show_integral !== false ? `<div class="integral">ENERGY INTEGRAL <span>${Math.round(Number(integral) || 0)} °min</span></div>` : ""}
      </div>`);

    if (cfg.show_power_in !== false) {
      cols.push(`
        <div class="col">
          <div><div class="cap">${this._t("power_in")}</div><div class="metric-val">${elecW}<small>W</small></div><div class="sub">${this._t("elec_live")}</div></div>
          <div><div class="cap">${this._t("in_today")}</div><div class="metric-val">${this._esc(elecKwh)}<small>kWh</small></div><div class="sub">${this._t("elec")}</div></div>
        </div>`);
    }
    if (cfg.show_power_out !== false) {
      cols.push(`
        <div class="col">
          <div><div class="cap">${this._t("power_out")}</div><div class="metric-val">${thermalW}<small>W</small></div><div class="sub">${this._t("therm_live")}</div></div>
          <div><div class="cap">${this._t("out_today")}</div><div class="metric-val">${this._esc(thermalKwh)}<small>kWh</small></div><div class="sub">${this._t("therm")}</div></div>
        </div>`);
    }
    if (cfg.show_cop_scop !== false) {
      cols.push(`
        <div class="col">
          <div><div class="cap">${this._t("cop_live")}</div><div class="metric-val">${this._esc(liveCop)}</div><div class="sub">${this._t("out_over_in")}</div></div>
          <div class="cop-pair">
            <div><div class="cap">${this._t("cop_today")}</div><div class="metric-val">${this._esc(dagCop)}</div><div class="sub">${this._t("goal")} ${this._esc(roomSet)} · ${this._t("outside")} ${this._esc(outsideT)}</div></div>
            <div><div class="cap">${this._t("scop")}</div><div class="metric-val">${this._esc(scop)}</div></div>
          </div>
        </div>`);
    }

    const extraBlocks = [];
    for (let i = 1; i <= 2; i++) {
      const entId = cfg[`extra_${i}_entity`];
      if (!entId) continue;
      const st = this._hass.states[entId];
      const lbl = this._esc(cfg[`extra_${i}_label`] || st?.attributes?.friendly_name || entId);
      const raw = st ? st.state : "—";
      const unit = this._esc(st?.attributes?.unit_of_measurement || "");
      const val = this._esc(["unknown", "unavailable", "None", ""].includes(raw) ? "—" : raw);
      extraBlocks.push(`<div><div class="cap">${lbl}</div><div class="metric-val">${val}${unit ? `<small>${unit}</small>` : ""}</div></div>`);
    }
    if (extraBlocks.length) {
      cols.push(`<div class="col">${extraBlocks.join("")}</div>`);
    }

    this.shadowRoot.innerHTML = `
      <style>
        ha-card { padding: 18px 22px; font-family: var(--paper-font-body1_-_font-family, sans-serif); }
        .wrap { display: grid; grid-template-columns: repeat(${cols.length}, minmax(0, 1fr)); gap: 16px; align-items: stretch; }
        @media (max-width: 780px) { .wrap { grid-template-columns: 1fr 1fr; } }
        .col { display: flex; flex-direction: column; justify-content: space-between; gap: 14px; }
        .cap { font-size: 10.5px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--secondary-text-color); font-weight: 600; }
        .status-main { font-size: 28px; font-weight: 700; color: var(--primary-text-color); line-height: 1.15; margin: 4px 0 2px; }
        .sub { font-size: 12px; color: var(--secondary-text-color); line-height: 1.4; }
        .integral { font-size: 12px; font-weight: 600; color: var(--secondary-text-color); }
        .integral span { color: #f59e0b; font-size: 14px; font-weight: 700; margin-left: 6px; }
        .metric-val { font-size: 24px; font-weight: 700; color: var(--primary-text-color); line-height: 1.2; margin-top: 2px; }
        .metric-val small { font-size: 13px; font-weight: 500; color: var(--secondary-text-color); margin-left: 3px; }
        .cop-pair { display: flex; gap: 22px; align-items: flex-start; }
      </style>
      <ha-card><div class="wrap">${cols.join("")}</div></ha-card>
    `;
  }
}

if (!customElements.get("cop-monitor-banner-card")) {
  customElements.define("cop-monitor-banner-card", CopMonitorBannerCard);
}

class CopMonitorBannerCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...BANNER_DEFAULTS, ...config };
    this._render();
  }
  set hass(hass) {
    this._hass = hass;
    if (this._form) this._form.hass = hass;
    this._render();
  }
  _esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  _render() {
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    const lang = (this._hass?.language || this._hass?.locale?.language || "en").slice(0, 2).toLowerCase();
    const tr = BANNER_I18N[lang] || BANNER_I18N.en;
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
      { name: "prefix", label: tr.prefix_lbl, selector: { text: {} } },
      { name: "show_integral", label: tr.ed_ei, selector: { boolean: {} } },
      { name: "show_power_in", label: tr.ed_in, selector: { boolean: {} } },
      { name: "show_power_out", label: tr.ed_out, selector: { boolean: {} } },
      { name: "show_cop_scop", label: tr.ed_cop, selector: { boolean: {} } },
      { name: "extra_1_entity", label: `${tr.ed_ex_ent} 1`, selector: { entity: {} } },
      { name: "extra_1_label", label: `${tr.ed_ex_lbl} 1`, selector: { text: {} } },
      { name: "extra_2_entity", label: `${tr.ed_ex_ent} 2`, selector: { entity: {} } },
      { name: "extra_2_label", label: `${tr.ed_ex_lbl} 2`, selector: { text: {} } },
    ];
  }
}
if (!customElements.get("cop-monitor-banner-card-editor")) {
  customElements.define("cop-monitor-banner-card-editor", CopMonitorBannerCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "cop-monitor-banner-card")) {
  window.customCards.push({
    type: "cop-monitor-banner-card",
    name: "COP Monitor Status Banner",
    preview: true,
    description: "Customizable status banner with section toggles and extra entity slots.",
  });
}
