class CopMonitorCurveCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("cop-monitor-curve-card-editor");
  }

  static getStubConfig(hass) {
    const entities = Object.keys(hass.states || {});
    const live = entities.find((e) => e.endsWith("_live_cop")) || "sensor.warmtepomp_live_cop";
    const prefix = live.replace(/^sensor\./, "").replace(/_live_cop$/, "");
    return {
      title: "Warmtevraag versus buitentemperatuur",
      prefix,
    };
  }

  setConfig(config) {
    this._config = {
      title: "Warmtevraag versus buitentemperatuur",
      prefix: "warmtepomp",
      ...config,
    };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
  }

  getCardSize() {
    return 8;
  }

  set hass(hass) {
    this._hass = hass;
    const now = Date.now();
    if (!this._lastFetch || now - this._lastFetch > 30000) {
      this._lastFetch = now;
      this._fetchCurve();
    } else if (!this._renderedOnce) {
      this._render();
    }
  }

  async _fetchCurve() {
    if (!this._hass) return;
    const liveSt = this._hass.states?.[`sensor.${this._config.prefix}_live_cop`];
    const entryId = liveSt?.attributes?.entry_id;
    try {
      const msg = { type: "cop_monitor/get_curve_data" };
      if (entryId) msg.entry_id = entryId;
      this._data = await this._hass.callWS(msg);
    } catch (_e) {
      this._data = null;
    }
    this._renderedOnce = true;
    this._render();
  }

  _x(temp) {
    const minT = -10, maxT = 20;
    const clamped = Math.max(minT, Math.min(maxT, temp));
    return 46 + ((clamped - minT) / (maxT - minT)) * 540;
  }

  _yLeft(val) {
    const minY = 1.0, maxY = 8.5;
    const clamped = Math.max(minY, Math.min(maxY, val));
    return 230 - ((clamped - minY) / (maxY - minY)) * 205;
  }

  _yRight(temp) {
    const minY = 18.0, maxY = 23.0;
    const clamped = Math.max(minY, Math.min(maxY, temp));
    return 230 - ((clamped - minY) / (maxY - minY)) * 205;
  }

  _render() {
    if (!this.shadowRoot) return;
    const d = this._data || {};
    const bins = d.bins || [];
    const samples = d.samples || [];
    const refCurve = d.reference_curve || [];
    const reg = d.regression || {};
    const season = d.season || {};

    const copPts = bins.map((b) => `${this._x(b.temp).toFixed(1)},${this._yLeft(b.cop).toFixed(1)}`).join(" ");
    const thPts = bins.map((b) => `${this._x(b.temp).toFixed(1)},${this._yLeft(b.thermal_kw).toFixed(1)}`).join(" ");
    const totPts = bins.map((b) => `${this._x(b.temp).toFixed(1)},${this._yLeft(b.total_kw).toFixed(1)}`).join(" ");
    const roomPts = bins
      .filter((b) => b.room_temp != null)
      .map((b) => `${this._x(b.temp).toFixed(1)},${this._yRight(b.room_temp).toFixed(1)}`)
      .join(" ");
    const refPts = refCurve
      .map((r) => `${this._x(r.temp).toFixed(1)},${this._yLeft(r.cop).toFixed(1)}`)
      .join(" ");

    let regLine = "";
    if (reg.thermal_slope != null && reg.thermal_intercept != null) {
      const y1 = this._yLeft(reg.thermal_slope * -10 + reg.thermal_intercept);
      const y2 = this._yLeft(reg.thermal_slope * 18 + reg.thermal_intercept);
      regLine = `<line x1="${this._x(-10).toFixed(1)}" y1="${y1.toFixed(1)}" x2="${this._x(18).toFixed(1)}" y2="${y2.toFixed(1)}" stroke="#e67e22" stroke-width="1.8" stroke-dasharray="4 4"/>`;
    }

    const scatter = samples
      .map((s) => {
        const cx = this._x(s.o).toFixed(1);
        const cyCop = this._yLeft(s.c).toFixed(1);
        const cyTh = this._yLeft(s.th).toFixed(1);
        return `<circle cx="${cx}" cy="${cyCop}" r="2.6" fill="rgba(59,130,246,0.35)"/><circle cx="${cx}" cy="${cyTh}" r="2.6" fill="rgba(16,185,129,0.42)"/>`;
      })
      .join("");

    const binMap = Object.fromEntries(bins.map((b) => [Math.round(b.temp), b]));
    const silentCells = [];
    for (let t = -8; t <= 18; t += 2) {
      const b = binMap[t] || binMap[t + 1];
      const lbl = !b ? "—" : b.silent_pct > 25 ? `${b.silent_pct}%` : "uit";
      const cls = b && b.silent_pct > 25 ? "on" : "";
      silentCells.push(`<span class="scell ${cls}">${lbl}</span>`);
    }

    const scopH2 = season.scop_h2 != null ? Number(season.scop_h2).toFixed(2) : "—";
    const scopH3 = season.scop_h3 != null ? Number(season.scop_h3).toFixed(2) : "—";

    this.shadowRoot.innerHTML = `
      <style>
        ha-card { padding: 16px 18px; font-family: var(--paper-font-body1_-_font-family, sans-serif); }
        .top { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 8px; }
        .title { font-size: 16px; font-weight: 700; color: var(--primary-text-color); }
        .sub { font-size: 11.5px; color: var(--secondary-text-color); margin-top: 2px; }
        .badge { font-size: 11px; padding: 3px 9px; border-radius: 8px; border: 1px solid rgba(127,127,127,0.3); color: var(--secondary-text-color); }
        .legend { display: flex; flex-wrap: wrap; gap: 14px; font-size: 11.5px; color: var(--secondary-text-color); margin-bottom: 8px; }
        .dot { display: inline-block; width: 12px; height: 3px; border-radius: 2px; vertical-align: middle; margin-right: 5px; }
        svg { width: 100%; height: auto; display: block; }
        .ax { fill: var(--secondary-text-color); font-size: 10px; }
        .grid { stroke: rgba(127,127,127,0.16); stroke-width: 1; }
        .silent-bar { display: flex; gap: 3px; margin: 6px 28px 14px 42px; align-items: center; }
        .scell { flex: 1; text-align: center; font-size: 10px; padding: 3px 2px; border-radius: 4px; background: rgba(127,127,127,0.1); color: var(--secondary-text-color); }
        .scell.on { background: rgba(139,92,246,0.22); color: #a78bfa; font-weight: 600; }
        .season-box { border-top: 1px solid rgba(127,127,127,0.2); padding-top: 12px; }
        .season-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; flex-wrap: wrap; }
        .scop-big { font-size: 28px; font-weight: 700; color: #2ecc71; line-height: 1.1; }
        .scop-h3 { font-size: 14px; font-weight: 700; color: #a78bfa; margin-top: 2px; }
        .prog-track { width: 180px; height: 6px; border-radius: 999px; background: rgba(127,127,127,0.2); overflow: hidden; margin-top: 5px; }
        .prog-fill { height: 100%; width: ${season.pct_elapsed || 0}%; background: #2ecc71; }
        .kpis { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 12px; }
        .kpi-v { font-size: 17px; font-weight: 700; color: var(--primary-text-color); }
        .kpi-l { font-size: 11px; color: var(--secondary-text-color); }
      </style>
      <ha-card>
        <div class="top">
          <div>
            <div class="title">${this._config.title}</div>
            <div class="sub">${samples.length} meetpunten · ${bins.length} temperatuurbins${reg.heat_loss_minus10_kw != null ? ` · Warmteverlies -10 °C: ${reg.heat_loss_minus10_kw} kW` : ""}${reg.bivalence_temp_c != null ? ` · Bivalentiepunt: ${reg.bivalence_temp_c} °C` : ""}</div>
          </div>
          <span class="badge">${season.label || "Stookseizoen"}</span>
        </div>

        <div class="legend">
          <span><i class="dot" style="background:#3b82f6"></i>COP</span>
          <span><i class="dot" style="background:#e67e22"></i>Warmtevraag (kW)</span>
          <span><i class="dot" style="background:#8b5cf6"></i>Elektrisch (kW)</span>
          <span><i class="dot" style="background:#eab308"></i>Binnentemp (°C)</span>
          <span><i class="dot" style="background:#60a5fa"></i>Fabrieksref. (W35)</span>
        </div>

        <svg viewBox="0 0 640 258" xmlns="http://www.w3.org/2000/svg">
          ${[1.0, 2.5, 4.0, 5.5, 7.0, 8.5]
            .map(
              (v) =>
                `<line x1="46" y1="${this._yLeft(v)}" x2="586" y2="${this._yLeft(v)}" class="grid"/><text x="38" y="${this._yLeft(v) + 3}" text-anchor="end" class="ax">${v.toFixed(1)}</text>`
            )
            .join("")}
          ${[18, 19, 20, 21, 22, 23]
            .map(
              (v) =>
                `<text x="594" y="${this._yRight(v) + 3}" class="ax" style="fill:#eab308">${v}°</text>`
            )
            .join("")}
          ${[-10, -5, 0, 5, 10, 15, 20]
            .map(
              (t) =>
                `<line x1="${this._x(t)}" y1="25" x2="${this._x(t)}" y2="230" class="grid"/><text x="${this._x(t)}" y="246" text-anchor="middle" class="ax">${t}°</text>`
            )
            .join("")}

          ${scatter}
          ${refPts ? `<polyline fill="none" stroke="#60a5fa" stroke-width="1.5" stroke-dasharray="3 3" points="${refPts}"/>` : ""}
          ${regLine}
          ${copPts ? `<polyline fill="none" stroke="#3b82f6" stroke-width="2.4" points="${copPts}"/>` : ""}
          ${thPts ? `<polyline fill="none" stroke="#e67e22" stroke-width="2.2" points="${thPts}"/>` : ""}
          ${totPts ? `<polyline fill="none" stroke="#8b5cf6" stroke-width="1.8" points="${totPts}"/>` : ""}
          ${roomPts ? `<polyline fill="none" stroke="#eab308" stroke-width="2" points="${roomPts}"/>` : ""}
        </svg>

        <div class="sub" style="margin-left:42px; margin-bottom:2px">Stille modus per buitentemperatuur (-8° t/m +18°):</div>
        <div class="silent-bar">${silentCells.join("")}</div>

        <div class="season-box">
          <div class="season-top">
            <div>
              <div class="sub">SCOP · Verwarming (H2 zonder BUH)</div>
              <div class="scop-big">${scopH2}</div>
              <div class="scop-h3">${scopH3} <span class="sub">systeem incl. COP1/BUH (H3)</span></div>
              <div class="sub">${season.active_hours ?? 0} actieve verwarmingsuren</div>
            </div>
            <div>
              <div class="sub">${season.pct_elapsed ?? 0}% van het stookseizoen verstreken</div>
              <div class="prog-track"><div class="prog-fill"></div></div>
            </div>
          </div>
          <div class="kpis">
            <div><div class="kpi-v">${season.net_heat_kwh ?? 0} kWh</div><div class="kpi-l">Netto warmte</div></div>
            <div><div class="kpi-v">${season.elec_kwh ?? 0} kWh</div><div class="kpi-l">Stroom verwarming</div></div>
            <div><div class="kpi-v" style="color:#a78bfa">${season.buh_kwh ?? 0} kWh</div><div class="kpi-l">COP1 bijverwarming (BUH)</div></div>
          </div>
        </div>
      </ha-card>
    `;
  }
}

if (!customElements.get("cop-monitor-curve-card")) {
  customElements.define("cop-monitor-curve-card", CopMonitorCurveCard);
}

class CopMonitorCurveCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { title: "Warmtevraag versus buitentemperatuur", prefix: "warmtepomp", ...config };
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
      { name: "title", label: "Titel", selector: { text: {} } },
      { name: "prefix", label: "COP Monitor prefix (bijv. warmtepomp)", selector: { text: {} } },
    ];
  }
}
if (!customElements.get("cop-monitor-curve-card-editor")) {
  customElements.define("cop-monitor-curve-card-editor", CopMonitorCurveCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "cop-monitor-curve-card")) {
  window.customCards.push({
    type: "cop-monitor-curve-card",
    name: "COP Monitor Stooklijn & Seizoen",
    preview: true,
    description: "Scatter- en trendgrafiek (COP, warmtevraag, binnentemp, Daikin-referentie) + stookseizoen-SCOP.",
  });
}
