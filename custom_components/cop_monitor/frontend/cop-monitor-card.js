class CopMonitorCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("cop-monitor-card-editor");
  }

  static getStubConfig(hass) {
    const entities = Object.keys(hass.states || {});
    const live = entities.find((e) => e.endsWith("_live_cop")) || "sensor.warmtepomp_live_cop";
    const prefix = live.replace(/^sensor\./, "").replace(/_live_cop$/, "");
    return {
      title: "Warmtepomp COP Monitor",
      prefix,
    };
  }

  setConfig(config) {
    this._config = {
      title: "Warmtepomp COP Monitor",
      prefix: "warmtepomp",
      ...config,
    };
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

  _ent(suffix) {
    const p = this._config.prefix;
    return this._hass?.states?.[`sensor.${p}_${suffix}`];
  }

  _val(suffix, fallback = "—") {
    const st = this._ent(suffix);
    if (!st || ["unknown", "unavailable", "None", ""].includes(st.state)) {
      return fallback;
    }
    return st.state;
  }

  _num(suffix, digits = 2) {
    const v = this._val(suffix, null);
    if (v === null) return "—";
    const n = Number(v);
    return Number.isFinite(n) ? n.toFixed(digits) : v;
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
    const defrostKwh = this._num("defrost_verbruik_vandaag", 2);
    const defrostCycles = this._ent("defrost_verbruik_vandaag")?.attributes?.defrost_cycles ?? 0;

    const exergy = this._num("exergy_efficiency", 1) !== "—"
      ? this._num("exergy_efficiency", 1)
      : this._num("exergetisch_rendement", 1);
    const carnot = attrs.carnot_cop ?? "—";

    const starts = this._val("compressorstarts_vandaag", "0");
    const avgRun = this._ent("compressorstarts_vandaag")?.attributes?.avg_run_minutes ?? "—";
    const costHeat = this._num("kosten_per_kwh_warmte", 3);
    const gasSaving = this._num("besparing_t_o_v_aardgas_vandaag", 2);

    const elecW = Number(attrs.electric_power_w || 0);
    const thermalW = Number(attrs.thermal_power_w || 0);
    const buhW = Number(attrs.buh_power_w || 0);
    const deltaT = attrs.delta_t_c ?? "—";
    const outsideT = attrs.outside_temp_c ?? "—";
    const mode = attrs.mode || "Rust";
    const simulated = Boolean(attrs.last_run_simulated);

    const barMax = Math.max(thermalW, elecW, 1);
    const elecPct = Math.min(100, Math.round((elecW / barMax) * 100));
    const thermalPct = Math.min(100, Math.round((thermalW / barMax) * 100));
    const copColor = this._copColor(liveCop);

    this.shadowRoot.innerHTML = `
      <style>
        ha-card {
          padding: 16px;
          font-family: var(--paper-font-body1_-_font-family, sans-serif);
        }
        .header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 14px;
        }
        .title {
          font-size: 16px;
          font-weight: 600;
          color: var(--primary-text-color);
        }
        .badges {
          display: flex;
          gap: 6px;
          align-items: center;
        }
        .badge {
          font-size: 11px;
          font-weight: 600;
          padding: 3px 8px;
          border-radius: 999px;
          background: rgba(var(--rgb-primary-color, 0, 122, 255), 0.14);
          color: var(--primary-text-color);
        }
        .badge.sim {
          background: rgba(243, 156, 18, 0.22);
          color: #f39c12;
        }
        .hero {
          display: grid;
          grid-template-columns: auto 1fr;
          gap: 16px;
          align-items: center;
          padding: 12px 14px;
          border-radius: 12px;
          background: rgba(127, 127, 127, 0.08);
          margin-bottom: 14px;
        }
        .cop-big {
          text-align: center;
          min-width: 82px;
        }
        .cop-val {
          font-size: 30px;
          font-weight: 700;
          line-height: 1.1;
          color: ${copColor};
        }
        .cop-lbl {
          font-size: 11px;
          color: var(--secondary-text-color);
          margin-top: 2px;
        }
        .bars {
          display: flex;
          flex-direction: column;
          gap: 8px;
        }
        .bar-row {
          display: flex;
          flex-direction: column;
          gap: 3px;
        }
        .bar-meta {
          display: flex;
          justify-content: space-between;
          font-size: 12px;
          color: var(--secondary-text-color);
        }
        .bar-meta strong {
          color: var(--primary-text-color);
        }
        .track {
          height: 7px;
          border-radius: 999px;
          background: rgba(127, 127, 127, 0.18);
          overflow: hidden;
        }
        .fill-th {
          height: 100%;
          width: ${thermalPct}%;
          background: linear-gradient(90deg, #00b4d8, #2ecc71);
          border-radius: 999px;
        }
        .fill-el {
          height: 100%;
          width: ${elecPct}%;
          background: linear-gradient(90deg, #ff9f43, #ee5253);
          border-radius: 999px;
        }
        .sub-meta {
          display: flex;
          flex-wrap: wrap;
          gap: 10px;
          font-size: 11px;
          color: var(--secondary-text-color);
          margin-top: 2px;
        }
        .grid {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 8px;
          margin-bottom: 10px;
        }
        .tile {
          padding: 9px 10px;
          border-radius: 10px;
          background: rgba(127, 127, 127, 0.07);
        }
        .tile-lbl {
          font-size: 11px;
          color: var(--secondary-text-color);
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .tile-val {
          font-size: 15px;
          font-weight: 600;
          color: var(--primary-text-color);
          margin-top: 2px;
        }
        .tile-sub {
          font-size: 10px;
          color: var(--secondary-text-color);
          margin-top: 1px;
        }
      </style>
      <ha-card>
        <div class="header">
          <div class="title">${this._config.title}</div>
          <div class="badges">
            ${simulated ? `<span class="badge sim">SIMULATIE</span>` : ""}
            <span class="badge">${mode}</span>
          </div>
        </div>

        <div class="hero">
          <div class="cop-big">
            <div class="cop-val">${liveCop}</div>
            <div class="cop-lbl">Live COP</div>
          </div>
          <div class="bars">
            <div class="bar-row">
              <div class="bar-meta"><span>Warmte</span><strong>${Math.round(thermalW)} W</strong></div>
              <div class="track"><div class="fill-th"></div></div>
            </div>
            <div class="bar-row">
              <div class="bar-meta"><span>Stroom${buhW > 0 ? ` (BUH ${Math.round(buhW)} W)` : ""}</span><strong>${Math.round(elecW)} W</strong></div>
              <div class="track"><div class="fill-el"></div></div>
            </div>
            <div class="sub-meta">
              <span>ΔT: <b>${deltaT} °C</b></span>
              <span>Buiten: <b>${outsideT} °C</b></span>
              <span>Exergie: <b>${exergy}%</b> (Carnot ${carnot})</span>
            </div>
          </div>
        </div>

        <div class="grid">
          <div class="tile">
            <div class="tile-lbl">Dag-COP</div>
            <div class="tile-val">${dagCop}</div>
            <div class="tile-sub">H2: ${dagCopH2}</div>
          </div>
          <div class="tile">
            <div class="tile-lbl">Verwarming</div>
            <div class="tile-val">${heatCop}</div>
            <div class="tile-sub">Tapwater: ${dhwCop}</div>
          </div>
          <div class="tile">
            <div class="tile-lbl">Maand / SCOP</div>
            <div class="tile-val">${maandCop} / ${totaalScop}</div>
            <div class="tile-sub">Cumulatief</div>
          </div>
          <div class="tile">
            <div class="tile-lbl">Warmte / Stroom</div>
            <div class="tile-val">${thermalKwh} / ${elecKwh}</div>
            <div class="tile-sub">kWh vandaag</div>
          </div>
          <div class="tile">
            <div class="tile-lbl">Kosten / Besparing</div>
            <div class="tile-val">€${costHeat}</div>
            <div class="tile-sub">Bespaard: €${gasSaving}</div>
          </div>
          <div class="tile">
            <div class="tile-lbl">Starts / Defrost</div>
            <div class="tile-val">${starts}x / ${defrostCycles}x</div>
            <div class="tile-sub">Run: ${avgRun}m · BUH ${buhKwh} kWh</div>
          </div>
        </div>
      </ha-card>
    `;
  }
}

if (!customElements.get("cop-monitor-card")) {
  customElements.define("cop-monitor-card", CopMonitorCard);
}

class CopMonitorCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { title: "Warmtepomp COP Monitor", prefix: "warmtepomp", ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._form) this._form.hass = hass;
  }

  _render() {
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) => s.label || s.name;
      this._form.addEventListener("value-changed", (ev) => {
        this._config = ev.detail.value;
        this.dispatchEvent(
          new CustomEvent("config-changed", {
            detail: { config: this._config },
            bubbles: true,
            composed: true,
          })
        );
      });
      this.shadowRoot.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = this._config || {};
    this._form.schema = [
      { name: "title", label: "Titel", selector: { text: {} } },
      { name: "prefix", label: "COP Monitor prefix (bijv. warmtepomp)", selector: { text: {} } },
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
    description: "Overzichtskaart voor Live COP, SEPEMO H2/H3, dagopbrengst, exergie en besparing.",
  });
}
