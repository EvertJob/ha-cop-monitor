class CopMonitorBannerCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("cop-monitor-banner-card-editor");
  }

  static getStubConfig(hass) {
    const entities = Object.keys(hass.states || {});
    const live = entities.find((e) => e.endsWith("_live_cop")) || "sensor.warmtepomp_live_cop";
    const prefix = live.replace(/^sensor\./, "").replace(/_live_cop$/, "");
    return { prefix };
  }

  setConfig(config) {
    this._config = { prefix: "warmtepomp", ...config };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
  }

  getCardSize() {
    return 3;
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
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
    if (diffMin < 60) return `Ongewijzigd sinds ${diffMin} min`;
    const h = Math.floor(diffMin / 60);
    const m = diffMin % 60;
    return `Ongewijzigd sinds ${h}u ${m}m`;
  }

  _modeLabel(modeClass, isRunning) {
    if (modeClass === "defrost") return "Ontdooien";
    if (!isRunning) return "Stand-by";
    if (modeClass === "heating") return "Verwarmen";
    if (modeClass === "dhw") return "Tapwater";
    if (modeClass === "cooling") return "Koelen";
    return "Actief";
  }

  _render() {
    if (!this._hass || !this.shadowRoot) return;
    const liveSt = this._ent("live_cop");
    const attrs = liveSt?.attributes || {};

    const elecW = Math.round(Number(attrs.electric_power_w || 0));
    const thermalW = Math.round(Number(attrs.thermal_power_w || 0));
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

    this.shadowRoot.innerHTML = `
      <style>
        ha-card {
          padding: 18px 22px;
          font-family: var(--paper-font-body1_-_font-family, sans-serif);
        }
        .wrap {
          display: grid;
          grid-template-columns: 1.5fr 1fr 1fr 1.2fr;
          gap: 16px;
          align-items: stretch;
        }
        @media (max-width: 780px) {
          .wrap { grid-template-columns: 1fr 1fr; }
        }
        .col {
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          gap: 14px;
        }
        .cap {
          font-size: 10.5px;
          letter-spacing: 0.08em;
          text-transform: uppercase;
          color: var(--secondary-text-color);
          font-weight: 600;
        }
        .status-main {
          font-size: 28px;
          font-weight: 700;
          color: var(--primary-text-color);
          line-height: 1.15;
          margin: 4px 0 2px;
        }
        .sub {
          font-size: 12px;
          color: var(--secondary-text-color);
          line-height: 1.4;
        }
        .integral {
          font-size: 12px;
          font-weight: 600;
          color: var(--secondary-text-color);
        }
        .integral span {
          color: #f59e0b;
          font-size: 14px;
          font-weight: 700;
          margin-left: 6px;
        }
        .metric-val {
          font-size: 24px;
          font-weight: 700;
          color: var(--primary-text-color);
          line-height: 1.2;
          margin-top: 2px;
        }
        .metric-val small {
          font-size: 13px;
          font-weight: 500;
          color: var(--secondary-text-color);
          margin-left: 3px;
        }
        .cop-pair {
          display: flex;
          gap: 22px;
          align-items: flex-start;
        }
      </style>
      <ha-card>
        <div class="wrap">
          <div class="col">
            <div>
              <div class="cap">Bedrijfsstatus</div>
              <div class="status-main">${modeLabel}</div>
              <div class="sub">${isRunning ? "Compressor actief" : "In rust"}</div>
              <div class="sub">${since}</div>
            </div>
            <div class="integral">ENERGY INTEGRAL <span>${Math.round(Number(integral) || 0)} °min</span></div>
          </div>

          <div class="col">
            <div>
              <div class="cap">Opname</div>
              <div class="metric-val">${elecW}<small>W</small></div>
              <div class="sub">Elektrisch actueel</div>
            </div>
            <div>
              <div class="cap">Opname vandaag</div>
              <div class="metric-val">${elecKwh}<small>kWh</small></div>
              <div class="sub">Elektrisch</div>
            </div>
          </div>

          <div class="col">
            <div>
              <div class="cap">Afgifte</div>
              <div class="metric-val">${thermalW}<small>W</small></div>
              <div class="sub">Thermisch actueel</div>
            </div>
            <div>
              <div class="cap">Afgifte vandaag</div>
              <div class="metric-val">${thermalKwh}<small>kWh</small></div>
              <div class="sub">Thermisch</div>
            </div>
          </div>

          <div class="col">
            <div>
              <div class="cap">COP Actueel</div>
              <div class="metric-val">${liveCop}</div>
              <div class="sub">Afgifte / opname</div>
            </div>
            <div class="cop-pair">
              <div>
                <div class="cap">COP Vandaag</div>
                <div class="metric-val">${dagCop}</div>
                <div class="sub">Doel ${roomSet} · Buiten ${outsideT}</div>
              </div>
              <div>
                <div class="cap">SCOP</div>
                <div class="metric-val">${scop}</div>
              </div>
            </div>
          </div>
        </div>
      </ha-card>
    `;
  }
}

if (!customElements.get("cop-monitor-banner-card")) {
  customElements.define("cop-monitor-banner-card", CopMonitorBannerCard);
}

class CopMonitorBannerCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { prefix: "warmtepomp", ...config };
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
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config }, bubbles: true, composed: true }));
      });
      this.shadowRoot.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = this._config || {};
    this._form.schema = [
      { name: "prefix", label: "COP Monitor prefix (bijv. warmtepomp)", selector: { text: {} } },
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
    description: "Brede status-banner met bedrijfsstatus, Energy Integral (°min), opname, afgifte en SCOP.",
  });
}
