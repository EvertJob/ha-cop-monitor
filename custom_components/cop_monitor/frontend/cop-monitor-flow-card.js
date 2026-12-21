class CopMonitorFlowCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("cop-monitor-flow-card-editor");
  }

  static getStubConfig(hass) {
    const entities = Object.keys(hass.states || {});
    const live = entities.find((e) => e.endsWith("_live_cop")) || "sensor.warmtepomp_live_cop";
    const prefix = live.replace(/^sensor\./, "").replace(/_live_cop$/, "");
    return {
      title: "Warmtepomp Live Schema",
      prefix,
    };
  }

  setConfig(config) {
    this._config = {
      title: "Warmtepomp Live Schema",
      prefix: "warmtepomp",
      ...config,
    };
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" });
    }
  }

  getCardSize() {
    return 6;
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _pick(configKey, candidates) {
    const explicit = this._config?.[configKey];
    if (explicit && this._hass?.states?.[explicit]) return this._hass.states[explicit];
    for (const id of candidates) {
      if (id && this._hass?.states?.[id]) return this._hass.states[id];
    }
    return null;
  }

  _num(st, digits = 1, fallback = "—") {
    if (!st || ["unknown", "unavailable", "None", ""].includes(st.state)) return fallback;
    const n = Number(st.state);
    return Number.isFinite(n) ? n.toFixed(digits) : st.state;
  }

  _str(st, fallback = "—") {
    if (!st || ["unknown", "unavailable", "None", ""].includes(st.state)) return fallback;
    return st.state;
  }

  _render() {
    if (!this._hass || !this.shadowRoot) return;
    const p = this._config.prefix || "warmtepomp";

    const liveCopSt = this._pick("live_cop_entity", [`sensor.${p}_live_cop`, "sensor.warmtepomp_live_cop"]);
    const copAttrs = liveCopSt?.attributes || {};

    const powerSt = this._pick("power_entity", ["sensor.warmtepomp_power"]);
    const buhSt = this._pick("buh_power_entity", ["sensor.kwh_meter_power_2"]);
    const thermalSt = this._pick("thermal_power_entity", ["sensor.heat_yield"]);
    const supplySt = this._pick("supply_temp_entity", [
      "sensor.water_leaving_temperature",
      "sensor.altherma_climatecontrol_leaving_water_temperature",
    ]);
    const supplySetSt = this._pick("supply_setpoint_entity", ["sensor.leaving_water_setpoint"]);
    const returnSt = this._pick("return_temp_entity", ["sensor.water_inlet_temperature"]);
    const flowSt = this._pick("flow_entity", ["sensor.flowpump"]);
    const pumpPctSt = this._pick("pump_level_entity", ["sensor.water_pump_level"]);
    const pressureSt = this._pick("pressure_entity", ["sensor.water_pressure"]);
    const outsideSt = this._pick("outside_temp_entity", [
      "sensor.outdoor_temperature",
      "sensor.altherma_climatecontrol_outdoor_temperature",
    ]);
    const roomSt = this._pick("room_temp_entity", [
      "sensor.altherma_climatecontrol_room_temperature",
      "sensor.roomtemperature",
    ]);
    const roomSetSt = this._pick("room_setpoint_entity", ["sensor.room_temperature_setpoint"]);
    const tankSt = this._pick("tank_temp_entity", [
      "sensor.watertanktemperature",
      "sensor.altherma_domestichotwatertank_tank_temperature",
    ]);
    const tankSetSt = this._pick("tank_setpoint_entity", ["sensor.watertank_setpoint"]);
    const modeSt = this._pick("mode_entity", ["sensor.i_o_mode", "sensor.operation_mode"]);
    const defrostSt = this._pick("defrost_entity", ["sensor.defrost_operation"]);
    const freqSt = this._pick("compressor_freq_entity", ["sensor.inverter_frequency"]);
    const dischSt = this._pick("discharge_temp_entity", ["sensor.dampleidingtemperatuur"]);
    const suctSt = this._pick("suction_temp_entity", ["sensor.suction_pipe_temperature"]);

    const mode = copAttrs.mode || this._str(modeSt, "Rust");
    const modeL = String(mode).toLowerCase();
    const isDefrost =
      (defrostSt && String(defrostSt.state).toLowerCase() === "on") ||
      modeL.includes("defrost");
    const isDhw = !isDefrost && (modeL.includes("dhw") || modeL.includes("water") || modeL.includes("boiler"));
    const isCooling = !isDefrost && modeL.includes("cool");

    const flowVal = Number(flowSt?.state || 0);
    const elecW = copAttrs.electric_power_w ?? Number(powerSt?.state || 0);
    const buhW = copAttrs.buh_power_w ?? Number(buhSt?.state || 0);
    const thermalW = copAttrs.thermal_power_w ?? Number(thermalSt?.state || 0);
    const isRunning = Number(elecW) >= 100 || flowVal > 0.5;

    const supplyVal = this._num(supplySt, 1);
    const returnVal = this._num(returnSt, 1);
    const deltaT =
      copAttrs.delta_t_c !== undefined && copAttrs.delta_t_c !== null
        ? Number(copAttrs.delta_t_c).toFixed(1)
        : supplyVal !== "—" && returnVal !== "—"
          ? (Number(supplyVal) - Number(returnVal)).toFixed(1)
          : "—";

    const liveCop = this._num(liveCopSt, 2);
    const outsideVal = this._num(outsideSt, 1);
    const roomVal = this._num(roomSt, 1);
    const roomSetVal = this._num(roomSetSt, 1);
    const tankVal = this._num(tankSt, 1);
    const tankSetVal = this._num(tankSetSt, 0);
    const supplySetVal = this._num(supplySetSt, 1);
    const flowStr = this._num(flowSt, 1);
    const pumpPct = this._num(pumpPctSt, 0);
    const pressureStr = this._num(pressureSt, 2);
    const freqStr = this._num(freqSt, 0);
    const dischStr = this._num(dischSt, 1);
    const suctStr = this._num(suctSt, 1);

    const flowColor = isDefrost
      ? "#38bdf8"
      : isCooling
        ? "#3b82f6"
        : "#ef4444";
    const returnColor = "#38bdf8";
    const houseActive = isRunning && !isDhw;
    const dhwActive = isRunning && isDhw;

    this.shadowRoot.innerHTML = `
      <style>
        ha-card {
          padding: 14px 16px;
          font-family: var(--paper-font-body1_-_font-family, sans-serif);
          overflow: hidden;
        }
        .header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 10px;
        }
        .title {
          font-size: 16px;
          font-weight: 600;
          color: var(--primary-text-color);
        }
        .pills {
          display: flex;
          gap: 6px;
          align-items: center;
        }
        .pill {
          font-size: 11px;
          font-weight: 600;
          padding: 3px 9px;
          border-radius: 999px;
          background: rgba(127, 127, 127, 0.14);
          color: var(--primary-text-color);
        }
        .pill.cop {
          background: rgba(46, 204, 113, 0.18);
          color: #2ecc71;
        }
        .pill.defrost {
          background: rgba(56, 189, 248, 0.2);
          color: #38bdf8;
        }
        svg {
          width: 100%;
          height: auto;
          display: block;
        }
        .lbl {
          fill: var(--secondary-text-color);
          font-size: 10.5px;
          font-weight: 500;
        }
        .val {
          fill: var(--primary-text-color);
          font-size: 13px;
          font-weight: 700;
        }
        .val-sm {
          fill: var(--primary-text-color);
          font-size: 11.5px;
          font-weight: 600;
        }
        .box {
          fill: rgba(127, 127, 127, 0.08);
          stroke: rgba(127, 127, 127, 0.28);
          stroke-width: 1.2;
          rx: 10;
        }
        .pipe-bg {
          fill: none;
          stroke: rgba(127, 127, 127, 0.22);
          stroke-width: 5;
          stroke-linecap: round;
          stroke-linejoin: round;
        }
        .pipe-flow {
          fill: none;
          stroke-width: 4;
          stroke-linecap: round;
          stroke-linejoin: round;
          stroke-dasharray: 8 8;
          animation: flowAnim 1.1s linear infinite;
        }
        .pipe-static {
          fill: none;
          stroke-width: 4;
          stroke-linecap: round;
          stroke-linejoin: round;
          opacity: 0.35;
        }
        @keyframes flowAnim {
          from { stroke-dashoffset: 32; }
          to { stroke-dashoffset: 0; }
        }
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        .fan-spin {
          transform-origin: 65px 158px;
          animation: spin 2.2s linear infinite;
        }
      </style>
      <ha-card>
        <div class="header">
          <div class="title">${this._config.title}</div>
          <div class="pills">
            ${isDefrost ? `<span class="pill defrost">DEFROST</span>` : ""}
            <span class="pill">${mode}</span>
            <span class="pill cop">COP ${liveCop}</span>
          </div>
        </div>

        <svg viewBox="0 0 640 310" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <linearGradient id="tankGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#ef4444" stop-opacity="0.75"/>
              <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.55"/>
            </linearGradient>
          </defs>

          <!-- PIPES: Outdoor <-> Hydrobox (refrigerant / circuit) -->
          <path d="M 122 145 L 225 145" class="pipe-bg"/>
          <path d="M 122 145 L 225 145" class="${isRunning ? "pipe-flow" : "pipe-static"}" stroke="${flowColor}"/>
          <path d="M 225 190 L 122 190" class="pipe-bg"/>
          <path d="M 225 190 L 122 190" class="${isRunning ? "pipe-flow" : "pipe-static"}" stroke="${returnColor}"/>

          <!-- PIPES: Hydrobox -> 3-way valve -> House (top right) -->
          <path d="M 355 135 L 405 135 L 405 88 L 455 88" class="pipe-bg"/>
          <path d="M 355 135 L 405 135 L 405 88 L 455 88" class="${houseActive ? "pipe-flow" : "pipe-static"}" stroke="${flowColor}"/>

          <!-- PIPES: House Return -> Hydrobox -->
          <path d="M 455 122 L 422 122 L 422 195 L 355 195" class="pipe-bg"/>
          <path d="M 455 122 L 422 122 L 422 195 L 355 195" class="${houseActive ? "pipe-flow" : "pipe-static"}" stroke="${returnColor}"/>

          <!-- PIPES: 3-way valve -> DHW Tank (bottom right) -->
          <path d="M 405 135 L 405 225 L 465 225" class="pipe-bg"/>
          <path d="M 405 135 L 405 225 L 465 225" class="${dhwActive ? "pipe-flow" : "pipe-static"}" stroke="${flowColor}"/>

          <!-- PIPES: DHW Return -> Hydrobox -->
          <path d="M 465 258 L 385 258 L 385 195 L 355 195" class="pipe-bg"/>
          <path d="M 465 258 L 385 258 L 385 195 L 355 195" class="${dhwActive ? "pipe-flow" : "pipe-static"}" stroke="${returnColor}"/>

          <!-- 3-WAY VALVE -->
          <circle cx="405" cy="135" r="10" fill="var(--card-background-color, #1c1c1e)" stroke="var(--primary-text-color)" stroke-width="1.8"/>
          <text x="405" y="138.5" text-anchor="middle" class="val-sm" style="font-size:9px">3W</text>

          <!-- OUTDOOR UNIT -->
          <rect x="14" y="75" width="108" height="170" class="box"/>
          <text x="68" y="95" text-anchor="middle" class="lbl">BUITENUNIT</text>
          <text x="68" y="114" text-anchor="middle" class="val">${outsideVal} °C</text>
          <!-- Fan icon -->
          <circle cx="65" cy="158" r="24" fill="none" stroke="rgba(127,127,127,0.4)" stroke-width="1.5"/>
          <g class="${isRunning ? "fan-spin" : ""}">
            <path d="M65 138 C72 145, 72 153, 65 158 C58 153, 58 145, 65 138 Z" fill="rgba(56,189,248,0.65)"/>
            <path d="M85 158 C78 165, 70 165, 65 158 C70 151, 78 151, 85 158 Z" fill="rgba(56,189,248,0.65)"/>
            <path d="M65 178 C58 171, 58 163, 65 158 C72 163, 72 171, 65 178 Z" fill="rgba(56,189,248,0.65)"/>
            <path d="M45 158 C52 151, 60 151, 65 158 C60 165, 52 165, 45 158 Z" fill="rgba(56,189,248,0.65)"/>
          </g>
          <circle cx="65" cy="158" r="4" fill="var(--primary-text-color)"/>
          <text x="68" y="202" text-anchor="middle" class="val-sm">${Math.round(elecW)} W · ${freqStr} rps</text>
          <text x="68" y="218" text-anchor="middle" class="lbl">Pers: ${dischStr} °C</text>
          <text x="68" y="233" text-anchor="middle" class="lbl">Zuig: ${suctStr} °C</text>

          <!-- HYDROBOX / INDOOR UNIT -->
          <rect x="225" y="68" width="130" height="196" class="box"/>
          <text x="290" y="88" text-anchor="middle" class="lbl">HYDROBOX</text>
          <text x="290" y="106" text-anchor="middle" class="val">${Math.round(thermalW)} W</text>

          <text x="236" y="130" class="lbl">Aanvoer</text>
          <text x="344" y="130" text-anchor="end" class="val-sm" style="fill:${flowColor}">${supplyVal} °C</text>
          <text x="236" y="145" class="lbl">Setpoint</text>
          <text x="344" y="145" text-anchor="end" class="lbl">${supplySetVal} °C</text>

          <text x="236" y="168" class="lbl">Retour</text>
          <text x="344" y="168" text-anchor="end" class="val-sm" style="fill:${returnColor}">${returnVal} °C</text>

          <text x="236" y="188" class="lbl">ΔT</text>
          <text x="344" y="188" text-anchor="end" class="val-sm">${deltaT} °C</text>

          <line x1="236" y1="198" x2="344" y2="198" stroke="rgba(127,127,127,0.22)"/>

          <text x="236" y="215" class="lbl">Flow</text>
          <text x="344" y="215" text-anchor="end" class="val-sm">${flowStr} l/m</text>

          <text x="236" y="232" class="lbl">Pomp / Druk</text>
          <text x="344" y="232" text-anchor="end" class="val-sm">${pumpPct}% · ${pressureStr} b</text>

          <text x="236" y="249" class="lbl">BUH</text>
          <text x="344" y="249" text-anchor="end" class="val-sm">${Math.round(buhW)} W</text>

          <!-- HOUSE / FLOOR HEATING (top right) -->
          <path d="M 455 58 L 540 16 L 625 58" fill="none" stroke="rgba(127,127,127,0.45)" stroke-width="2" stroke-linecap="round"/>
          <rect x="455" y="58" width="170" height="96" class="box"/>
          <text x="540" y="76" text-anchor="middle" class="lbl">WONING / VLOERVERW.</text>
          <text x="540" y="96" text-anchor="middle" class="val">${roomVal} °C</text>
          <text x="540" y="112" text-anchor="middle" class="lbl">Doel: ${roomSetVal} °C</text>
          <!-- Floor heating coil -->
          <path d="M 476 126 H 604 V 135 H 484 V 143 H 598" fill="none" stroke="${houseActive ? flowColor : "rgba(127,127,127,0.35)"}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>

          <!-- DHW TANK (bottom right) -->
          <rect x="465" y="176" width="150" height="118" rx="22" fill="url(#tankGrad)" stroke="rgba(127,127,127,0.38)" stroke-width="1.4"/>
          <text x="540" y="200" text-anchor="middle" class="lbl" style="fill:#fff; opacity:0.9">TAPWATER (DHW)</text>
          <text x="540" y="226" text-anchor="middle" class="val" style="fill:#fff; font-size:18px">${tankVal} °C</text>
          <text x="540" y="246" text-anchor="middle" class="lbl" style="fill:#fff; opacity:0.85">Doel: ${tankSetVal} °C</text>
          <text x="540" y="272" text-anchor="middle" class="lbl" style="fill:#fff; opacity:0.85">${dhwActive ? "● Aan het opwarmen" : "Stand-by"}</text>
        </svg>
      </ha-card>
    `;
  }
}

if (!customElements.get("cop-monitor-flow-card")) {
  customElements.define("cop-monitor-flow-card", CopMonitorFlowCard);
}

class CopMonitorFlowCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { title: "Warmtepomp Live Schema", prefix: "warmtepomp", ...config };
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
      { name: "live_cop_entity", label: "Live COP sensor", selector: { entity: { domain: "sensor" } } },
      { name: "power_entity", label: "Elektrisch vermogen (W)", selector: { entity: { domain: "sensor" } } },
      { name: "buh_power_entity", label: "BUH vermogen (W)", selector: { entity: { domain: "sensor" } } },
      { name: "thermal_power_entity", label: "Thermisch vermogen (W)", selector: { entity: { domain: "sensor" } } },
      { name: "outside_temp_entity", label: "Buitentemperatuur (°C)", selector: { entity: { domain: "sensor" } } },
      { name: "supply_temp_entity", label: "Aanvoertemperatuur (°C)", selector: { entity: { domain: "sensor" } } },
      { name: "supply_setpoint_entity", label: "Aanvoer setpoint (°C)", selector: { entity: { domain: "sensor" } } },
      { name: "return_temp_entity", label: "Retourtemperatuur (°C)", selector: { entity: { domain: "sensor" } } },
      { name: "flow_entity", label: "Waterflow (l/min)", selector: { entity: { domain: "sensor" } } },
      { name: "pump_level_entity", label: "Pompstand (%)", selector: { entity: { domain: "sensor" } } },
      { name: "pressure_entity", label: "Waterdruk (bar)", selector: { entity: { domain: "sensor" } } },
      { name: "room_temp_entity", label: "Kamertemperatuur (°C)", selector: { entity: { domain: "sensor" } } },
      { name: "room_setpoint_entity", label: "Kamer setpoint (°C)", selector: { entity: { domain: "sensor" } } },
      { name: "tank_temp_entity", label: "Tapwater / boilertemperatuur (°C)", selector: { entity: { domain: "sensor" } } },
      { name: "tank_setpoint_entity", label: "Tapwater setpoint (°C)", selector: { entity: { domain: "sensor" } } },
      { name: "mode_entity", label: "Bedrijfsmodus sensor", selector: { entity: { domain: "sensor" } } },
      { name: "defrost_entity", label: "Defrost sensor", selector: { entity: { domain: ["sensor", "binary_sensor"] } } },
      { name: "compressor_freq_entity", label: "Compressor frequentie (rps)", selector: { entity: { domain: "sensor" } } },
      { name: "discharge_temp_entity", label: "Dampleiding / perstemperatuur (°C)", selector: { entity: { domain: "sensor" } } },
      { name: "suction_temp_entity", label: "Zuigleidingtemperatuur (°C)", selector: { entity: { domain: "sensor" } } },
    ];
  }
}

if (!customElements.get("cop-monitor-flow-card-editor")) {
  customElements.define("cop-monitor-flow-card-editor", CopMonitorFlowCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "cop-monitor-flow-card")) {
  window.customCards.push({
    type: "cop-monitor-flow-card",
    name: "COP Monitor Live Schema",
    preview: true,
    description: "Visueel warmtepompschema met live temperaturen, flow, pomp, buitenunit, woning en DHW-boiler.",
  });
}
