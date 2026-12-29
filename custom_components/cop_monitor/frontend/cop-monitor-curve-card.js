const CURVE_I18N = {
  nl: {
    default_title: "Warmtevraag versus buitentemperatuur",
    samples: "meetpunten", bins: "temperatuurbins", heat_loss: "Warmteverlies -10 °C", bivalence: "Bivalentiepunt",
    zoom_full: "Volledig (-10°..20°)", zoom_active: "Zoom actief bereik", season: "Stookseizoen",
    leg_cop: "COP", leg_th: "Warmtevraag (kW)", leg_el: "Elektrisch (kW)", leg_room: "Binnentemp (°C)", leg_ref: "Fabrieksref. (W35)", leg_pts: "Meetpunten",
    tip_out: "°C buiten", tip_ref: "Fabrieksref.", tip_th: "Warmtevraag", tip_el: "Elektrisch", tip_room: "Binnentemp",
    silent_hdr: "Stille modus per buitentemperatuur (-8° t/m +18°):", off: "uit",
    scop_h2: "SCOP · Verwarming (H2 zonder BUH)", scop_h3: "systeem incl. COP1/BUH (H3)", active_hrs: "actieve verwarmingsuren",
    pct_elapsed: "% van het stookseizoen verstreken", net_heat: "Netto warmte", elec_heat: "Stroom verwarming", buh_heat: "COP1 bijverwarming (BUH)",
    cmp_hdr: "Periode & Vergelijking met vorig jaar", p_season: "Stookseizoen", p_30d: "30 dagen", p_month: "Deze maand", p_year: "Dit jaar", p_custom: "Aangepast",
    from: "Van", to: "t/m", no_prev: " (geen data van vorig jaar voor deze periode)", avg_cop: "Gem. COP", elec_use: "Stroomverbruik", heat_out: "Warmteopbrengst",
    kwh_hdd: "kWh / Graaddag", last_yr: "Vorig jaar", out_avg: "Buiten gem", no_hist: "Geen historische statistieken gevonden voor deze periode.",
    title_lbl: "Titel", prefix_lbl: "COP Monitor prefix (bijv. warmtepomp)",
    ed_leg: "Toon legenda-knoppen", ed_sil: "Toon stille-modus-balk", ed_seas: "Toon stookseizoen SCOP",
    ed_cmp: "Toon periode- & jaarvergelijking", ed_zoom: "Start ingezoomd op actief bereik", ed_per: "Standaard vergelijkingsperiode",
  },
  en: {
    default_title: "Heat demand vs. outside temperature",
    samples: "samples", bins: "temp bins", heat_loss: "Heat loss -10 °C", bivalence: "Bivalence point",
    zoom_full: "Full (-10°..20°)", zoom_active: "Zoom active range", season: "Heating season",
    leg_cop: "COP", leg_th: "Heat demand (kW)", leg_el: "Electric (kW)", leg_room: "Room temp (°C)", leg_ref: "Factory ref. (W35)", leg_pts: "Samples",
    tip_out: "°C outside", tip_ref: "Factory ref.", tip_th: "Heat demand", tip_el: "Electric", tip_room: "Room temp",
    silent_hdr: "Silent mode by outside temperature (-8° to +18°):", off: "off",
    scop_h2: "SCOP · Heating (H2 excl. BUH)", scop_h3: "system incl. COP1/BUH (H3)", active_hrs: "active heating hours",
    pct_elapsed: "% of heating season elapsed", net_heat: "Net heat", elec_heat: "Heating electricity", buh_heat: "COP1 backup heater (BUH)",
    cmp_hdr: "Period & Year-over-Year Comparison", p_season: "Season", p_30d: "30 days", p_month: "This month", p_year: "This year", p_custom: "Custom",
    from: "From", to: "to", no_prev: " (no last-year data for this period)", avg_cop: "Avg. COP", elec_use: "Electricity", heat_out: "Heat output",
    kwh_hdd: "kWh / Degree-day", last_yr: "Last year", out_avg: "Outside avg", no_hist: "No historical statistics found for this period.",
    title_lbl: "Title", prefix_lbl: "COP Monitor prefix (e.g. warmtepomp)",
    ed_leg: "Show legend buttons", ed_sil: "Show silent-mode bar", ed_seas: "Show heating season SCOP",
    ed_cmp: "Show period & YoY comparison", ed_zoom: "Start zoomed to active range", ed_per: "Default comparison period",
  },
  de: {
    default_title: "Wärmebedarf vs. Außentemperatur",
    samples: "Messpunkte", bins: "Temperaturbins", heat_loss: "Wärmeverlust -10 °C", bivalence: "Bivalenzpunkt",
    zoom_full: "Voll (-10°..20°)", zoom_active: "Aktivbereich zoomen", season: "Heizsaison",
    leg_cop: "COP", leg_th: "Wärmebedarf (kW)", leg_el: "Elektrisch (kW)", leg_room: "Raumtemp. (°C)", leg_ref: "Werksref. (W35)", leg_pts: "Messpunkte",
    tip_out: "°C außen", tip_ref: "Werksref.", tip_th: "Wärmebedarf", tip_el: "Elektrisch", tip_room: "Raumtemp.",
    silent_hdr: "Flüsterbetrieb nach Außentemperatur (-8° bis +18°):", off: "aus",
    scop_h2: "SCOP · Heizen (H2 ohne BUH)", scop_h3: "System inkl. COP1/BUH (H3)", active_hrs: "aktive Heizstunden",
    pct_elapsed: "% der Heizsaison vergangen", net_heat: "Netto-Wärme", elec_heat: "Strom Heizen", buh_heat: "COP1 Heizstab (BUH)",
    cmp_hdr: "Zeitraum & Vorjahresvergleich", p_season: "Heizsaison", p_30d: "30 Tage", p_month: "Dieser Monat", p_year: "Dieses Jahr", p_custom: "Benutzerdef.",
    from: "Von", to: "bis", no_prev: " (keine Vorjahresdaten für diesen Zeitraum)", avg_cop: "Ø COP", elec_use: "Stromverbrauch", heat_out: "Wärmeertrag",
    kwh_hdd: "kWh / Heizgradtag", last_yr: "Vorjahr", out_avg: "Außen Ø", no_hist: "Keine historischen Statistiken für diesen Zeitraum gefunden.",
    title_lbl: "Titel", prefix_lbl: "COP Monitor Präfix (z. B. warmtepomp)",
    ed_leg: "Legenden-Schaltflächen anzeigen", ed_sil: "Flüsterbetrieb-Leiste anzeigen", ed_seas: "Heizsaison-SCOP anzeigen",
    ed_cmp: "Zeitraum- & Vorjahresvergleich anzeigen", ed_zoom: "Auf Aktivbereich gezoomt starten", ed_per: "Standard-Vergleichszeitraum",
  },
  fr: {
    default_title: "Besoin de chaleur vs température extérieure",
    samples: "mesures", bins: "tranches temp.", heat_loss: "Déperdition -10 °C", bivalence: "Point de bivalence",
    zoom_full: "Complet (-10°..20°)", zoom_active: "Zoom plage active", season: "Saison de chauffe",
    leg_cop: "COP", leg_th: "Chaleur (kW)", leg_el: "Électrique (kW)", leg_room: "Temp. int. (°C)", leg_ref: "Réf. usine (W35)", leg_pts: "Mesures",
    tip_out: "°C ext.", tip_ref: "Réf. usine", tip_th: "Chaleur", tip_el: "Électrique", tip_room: "Temp. int.",
    silent_hdr: "Mode silencieux par temp. extérieure (-8° à +18°) :", off: "arrêt",
    scop_h2: "SCOP · Chauffage (H2 hors BUH)", scop_h3: "système incl. COP1/BUH (H3)", active_hrs: "heures actives",
    pct_elapsed: "% de la saison écoulée", net_heat: "Chaleur nette", elec_heat: "Élec. chauffage", buh_heat: "Appoint COP1 (BUH)",
    cmp_hdr: "Période & Comparaison annuelle", p_season: "Saison", p_30d: "30 jours", p_month: "Ce mois", p_year: "Cette année", p_custom: "Personnalisé",
    from: "Du", to: "au", no_prev: " (pas de données N-1 pour cette période)", avg_cop: "COP moy.", elec_use: "Électricité", heat_out: "Chaleur produite",
    kwh_hdd: "kWh / DJU", last_yr: "An dernier", out_avg: "Ext. moy.", no_hist: "Aucune statistique historique trouvée pour cette période.",
    title_lbl: "Titre", prefix_lbl: "Préfixe COP Monitor (ex. warmtepomp)",
    ed_leg: "Afficher boutons de légende", ed_sil: "Afficher barre mode silencieux", ed_seas: "Afficher SCOP saison",
    ed_cmp: "Afficher comparaison annuelle", ed_zoom: "Démarrer zoomé sur plage active", ed_per: "Période par défaut",
  },
  es: {
    default_title: "Demanda térmica vs. temperatura exterior",
    samples: "muestras", bins: "intervalos temp.", heat_loss: "Pérdida -10 °C", bivalence: "Punto bivalencia",
    zoom_full: "Completo (-10°..20°)", zoom_active: "Zoom rango activo", season: "Temporada",
    leg_cop: "COP", leg_th: "Demanda (kW)", leg_el: "Eléctrica (kW)", leg_room: "Temp. int. (°C)", leg_ref: "Ref. fábrica (W35)", leg_pts: "Muestras",
    tip_out: "°C ext.", tip_ref: "Ref. fábrica", tip_th: "Demanda", tip_el: "Eléctrica", tip_room: "Temp. int.",
    silent_hdr: "Modo silencioso por temp. exterior (-8° a +18°):", off: "no",
    scop_h2: "SCOP · Calefacción (H2 sin BUH)", scop_h3: "sistema incl. COP1/BUH (H3)", active_hrs: "horas activas",
    pct_elapsed: "% de temporada transcurrida", net_heat: "Calor neto", elec_heat: "Consumo calef.", buh_heat: "Apoyo COP1 (BUH)",
    cmp_hdr: "Periodo y Comparación anual", p_season: "Temporada", p_30d: "30 días", p_month: "Este mes", p_year: "Este año", p_custom: "Personalizado",
    from: "Desde", to: "hasta", no_prev: " (sin datos del año anterior)", avg_cop: "COP med.", elec_use: "Consumo eléc.", heat_out: "Calor generado",
    kwh_hdd: "kWh / Grado-día", last_yr: "Año ant.", out_avg: "Ext. med.", no_hist: "No se encontraron estadísticas históricas para este periodo.",
    title_lbl: "Título", prefix_lbl: "Prefijo COP Monitor (ej. warmtepomp)",
    ed_leg: "Mostrar botones de leyenda", ed_sil: "Mostrar barra modo silencio", ed_seas: "Mostrar SCOP temporada",
    ed_cmp: "Mostrar comparación anual", ed_zoom: "Iniciar con zoom activo", ed_per: "Periodo predeterminado",
  },
  pl: {
    default_title: "Zapotrzebowanie na ciepło vs temp. zewnętrzna",
    samples: "próbek", bins: "przedziały temp.", heat_loss: "Strata ciepła -10 °C", bivalence: "Punkt biwalentny",
    zoom_full: "Pełny (-10°..20°)", zoom_active: "Powiększ zakres", season: "Sezon grzewczy",
    leg_cop: "COP", leg_th: "Ciepło (kW)", leg_el: "Prąd (kW)", leg_room: "Temp. wew. (°C)", leg_ref: "Ref. prod. (W35)", leg_pts: "Próbki",
    tip_out: "°C zew.", tip_ref: "Ref. prod.", tip_th: "Ciepło", tip_el: "Prąd", tip_room: "Temp. wew.",
    silent_hdr: "Tryb cichy wg temp. zewnętrznej (-8° do +18°):", off: "wył.",
    scop_h2: "SCOP · Ogrzewanie (H2 bez BUH)", scop_h3: "system z COP1/BUH (H3)", active_hrs: "godzin pracy",
    pct_elapsed: "% sezonu grzewczego", net_heat: "Ciepło netto", elec_heat: "Prąd ogrzewania", buh_heat: "Grzałka COP1 (BUH)",
    cmp_hdr: "Okres i Porównanie rok do roku", p_season: "Sezon", p_30d: "30 dni", p_month: "Ten miesiąc", p_year: "Ten rok", p_custom: "Własny",
    from: "Od", to: "do", no_prev: " (brak danych z ubiegłego roku)", avg_cop: "Śr. COP", elec_use: "Zużycie prądu", heat_out: "Uzysk ciepła",
    kwh_hdd: "kWh / Stopniodzień", last_yr: "Ub. rok", out_avg: "Śr. zew.", no_hist: "Brak danych historycznych dla tego okresu.",
    title_lbl: "Tytuł", prefix_lbl: "Prefiks COP Monitor (np. warmtepomp)",
    ed_leg: "Pokaż przyciski legendy", ed_sil: "Pokaż pasek trybu cichego", ed_seas: "Pokaż SCOP sezonu",
    ed_cmp: "Pokaż porównanie okresów", ed_zoom: "Uruchom z powiększeniem zakresu", ed_per: "Domyślny okres",
  },
};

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
      title: "",
      prefix: "warmtepomp",
      show_legend: true,
      show_silent_bar: true,
      show_season_box: true,
      show_period_compare: true,
      default_zoom: false,
      default_period: "season",
      ...config,
    };
    this._visible = {
      cop: true,
      thermal: true,
      electric: true,
      room: true,
      ref: true,
      scatter: true,
    };
    this._zoomActive = Boolean(this._config.default_zoom);
    this._hoverIdx = null;
    this._period = this._config.default_period || "season";
    this._customStart = "";
    this._customEnd = "";
    this._periodData = null;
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
    await this._fetchPeriodStats(entryId, false);
    this._renderedOnce = true;
    this._render();
  }

  async _fetchPeriodStats(entryId, renderAfter = true) {
    if (!this._hass) return;
    if (!entryId) {
      const liveSt = this._hass.states?.[`sensor.${this._config.prefix}_live_cop`];
      entryId = liveSt?.attributes?.entry_id;
    }
    try {
      const msg = { type: "cop_monitor/get_period_stats", period: this._period };
      if (entryId) msg.entry_id = entryId;
      if (this._period === "custom" && this._customStart && this._customEnd) {
        msg.start_date = this._customStart;
        msg.end_date = this._customEnd;
      }
      this._periodData = await this._hass.callWS(msg);
    } catch (_e) {
      this._periodData = null;
    }
    if (renderAfter) this._render();
  }

  _t(key) {
    const lang = (this._hass?.language || this._hass?.locale?.language || "en").slice(0, 2).toLowerCase();
    return (CURVE_I18N[lang] || CURVE_I18N.en)[key] || CURVE_I18N.en[key] || key;
  }

  _niceStep(maxVal, ticks = 5) {
    if (maxVal <= 0) return 1;
    const rough = maxVal / ticks;
    const mag = Math.pow(10, Math.floor(Math.log10(rough)));
    const norm = rough / mag;
    let nice = 1;
    if (norm <= 1) nice = 1;
    else if (norm <= 2) nice = 2;
    else if (norm <= 2.5) nice = 2.5;
    else if (norm <= 5) nice = 5;
    else nice = 10;
    return nice * mag;
  }

  _calcRanges(bins, samples, refCurve) {
    const v = this._visible;

    // X-axis range
    let minT = -10;
    let maxT = 20;
    if (this._zoomActive && bins.length >= 2) {
      const temps = bins.map((b) => b.temp);
      minT = Math.floor(Math.min(...temps)) - 1;
      maxT = Math.ceil(Math.max(...temps)) + 1;
      if (maxT - minT < 4) {
        minT -= 2;
        maxT += 2;
      }
    }

    // Left Y-axis range (always starts at 0 so low kW values never clamp)
    const leftVals = [];
    if (v.cop) bins.forEach((b) => { if (b.cop != null) leftVals.push(b.cop); });
    if (v.thermal) bins.forEach((b) => { if (b.thermal_kw != null) leftVals.push(b.thermal_kw); });
    if (v.electric) bins.forEach((b) => { if (b.total_kw != null) leftVals.push(b.total_kw); });
    if (v.ref) refCurve.forEach((r) => { if (r.cop != null) leftVals.push(r.cop); });
    if (v.scatter) {
      samples.forEach((s) => {
        if (v.cop && s.c != null) leftVals.push(s.c);
        if (v.thermal && s.th != null) leftVals.push(s.th);
      });
    }

    const rawMaxLeft = leftVals.length ? Math.max(...leftVals) : 8.0;
    const leftStep = this._niceStep(Math.max(1.5, rawMaxLeft * 1.08), 5);
    const leftTicks = [];
    const maxLeft = Math.max(leftStep * 5, Math.ceil((rawMaxLeft * 1.05) / leftStep) * leftStep);
    for (let y = 0; y <= maxLeft + 1e-6; y += leftStep) {
      leftTicks.push(Number(y.toFixed(2)));
    }

    // Right Y-axis range (room temperature)
    const roomVals = bins.filter((b) => b.room_temp != null).map((b) => b.room_temp);
    let minRight = 18;
    let maxRight = 23;
    if (roomVals.length) {
      minRight = Math.floor(Math.min(...roomVals) - 0.5);
      maxRight = Math.ceil(Math.max(...roomVals) + 0.5);
      if (maxRight - minRight < 3) maxRight = minRight + 3;
    }
    const rightTicks = [];
    const rStep = maxRight - minRight > 7 ? 2 : 1;
    for (let y = minRight; y <= maxRight; y += rStep) {
      rightTicks.push(y);
    }

    return {
      minT,
      maxT,
      minLeft: 0,
      maxLeft: leftTicks[leftTicks.length - 1],
      leftTicks,
      minRight,
      maxRight: rightTicks[rightTicks.length - 1],
      rightTicks,
    };
  }

  _x(temp, r) {
    const clamped = Math.max(r.minT, Math.min(r.maxT, temp));
    return 46 + ((clamped - r.minT) / Math.max(1, r.maxT - r.minT)) * 540;
  }

  _yLeft(val, r) {
    const clamped = Math.max(r.minLeft, Math.min(r.maxLeft, val));
    return 230 - ((clamped - r.minLeft) / Math.max(0.1, r.maxLeft - r.minLeft)) * 205;
  }

  _yRight(temp, r) {
    const clamped = Math.max(r.minRight, Math.min(r.maxRight, temp));
    return 230 - ((clamped - r.minRight) / Math.max(1, r.maxRight - r.minRight)) * 205;
  }

  _interpolateRef(refCurve, temp) {
    if (!refCurve.length) return null;
    const pts = [...refCurve].sort((a, b) => a.temp - b.temp);
    if (temp <= pts[0].temp) return pts[0].cop;
    if (temp >= pts[pts.length - 1].temp) return pts[pts.length - 1].cop;
    for (let i = 0; i < pts.length - 1; i++) {
      if (pts[i].temp <= temp && temp <= pts[i + 1].temp) {
        const ratio = (temp - pts[i].temp) / Math.max(0.1, pts[i + 1].temp - pts[i].temp);
        return Number((pts[i].cop + ratio * (pts[i + 1].cop - pts[i].cop)).toFixed(2));
      }
    }
    return null;
  }

  _updateHoverUI() {
    const svg = this.shadowRoot?.querySelector("svg.chart");
    const tip = this.shadowRoot?.querySelector(".tooltip");
    const cross = this.shadowRoot?.querySelector(".crosshair");
    const markers = this.shadowRoot?.querySelector(".hover-markers");
    if (!svg || !tip || !cross || !markers || !this._ranges) return;

    const bins = this._sortedBins || [];
    if (this._hoverIdx == null || !bins[this._hoverIdx]) {
      tip.style.display = "none";
      cross.setAttribute("visibility", "hidden");
      markers.innerHTML = "";
      return;
    }

    const b = bins[this._hoverIdx];
    const r = this._ranges;
    const v = this._visible;
    const cx = this._x(b.temp, r);

    cross.setAttribute("x1", cx.toFixed(1));
    cross.setAttribute("x2", cx.toFixed(1));
    cross.setAttribute("visibility", "visible");

    const dots = [];
    if (v.cop && b.cop != null) {
      dots.push(`<circle cx="${cx.toFixed(1)}" cy="${this._yLeft(b.cop, r).toFixed(1)}" r="4.5" fill="#3b82f6" stroke="#fff" stroke-width="1.5"/>`);
    }
    if (v.thermal && b.thermal_kw != null) {
      dots.push(`<circle cx="${cx.toFixed(1)}" cy="${this._yLeft(b.thermal_kw, r).toFixed(1)}" r="4.5" fill="#e67e22" stroke="#fff" stroke-width="1.5"/>`);
    }
    if (v.electric && b.total_kw != null) {
      dots.push(`<circle cx="${cx.toFixed(1)}" cy="${this._yLeft(b.total_kw, r).toFixed(1)}" r="4.5" fill="#8b5cf6" stroke="#fff" stroke-width="1.5"/>`);
    }
    if (v.room && b.room_temp != null) {
      dots.push(`<circle cx="${cx.toFixed(1)}" cy="${this._yRight(b.room_temp, r).toFixed(1)}" r="4.5" fill="#eab308" stroke="#fff" stroke-width="1.5"/>`);
    }
    markers.innerHTML = dots.join("");

    const refVal = this._interpolateRef((this._data && this._data.reference_curve) || [], b.temp);
    const rows = [
      `<div class="tip-head">${this._esc(b.temp)} ${this._t("tip_out")} <span>(${this._esc(b.count)}×)</span></div>`,
    ];
    if (v.cop && b.cop != null) rows.push(`<div><i style="background:#3b82f6"></i>COP: <b>${b.cop.toFixed(2)}</b></div>`);
    if (v.ref && refVal != null) rows.push(`<div><i style="background:#60a5fa"></i>${this._t("tip_ref")}: <b>${refVal.toFixed(2)}</b></div>`);
    if (v.thermal && b.thermal_kw != null) rows.push(`<div><i style="background:#e67e22"></i>${this._t("tip_th")}: <b>${b.thermal_kw.toFixed(2)} kW</b></div>`);
    if (v.electric && b.total_kw != null) rows.push(`<div><i style="background:#8b5cf6"></i>${this._t("tip_el")}: <b>${b.total_kw.toFixed(2)} kW</b></div>`);
    if (v.room && b.room_temp != null) rows.push(`<div><i style="background:#eab308"></i>${this._t("tip_room")}: <b>${b.room_temp.toFixed(1)} °C</b></div>`);

    tip.innerHTML = rows.join("");
    tip.style.display = "block";

    const pctX = (cx / 640) * 100;
    if (pctX > 62) {
      tip.style.left = "auto";
      tip.style.right = `${Math.max(4, 100 - pctX + 3)}%`;
    } else {
      tip.style.right = "auto";
      tip.style.left = `${Math.min(70, pctX + 3)}%`;
    }
  }

  _bindEvents() {
    this.shadowRoot.querySelectorAll(".leg-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.series;
        if (!key) return;
        this._visible[key] = !this._visible[key];
        this._render();
      });
    });

    const zoomBtn = this.shadowRoot.querySelector(".zoom-btn");
    if (zoomBtn) {
      zoomBtn.addEventListener("click", () => {
        this._zoomActive = !this._zoomActive;
        this._hoverIdx = null;
        this._render();
      });
    }

    this.shadowRoot.querySelectorAll(".p-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const p = btn.dataset.period;
        if (!p) return;
        this._period = p;
        if (p === "custom" && (!this._customStart || !this._customEnd)) {
          const now = new Date();
          const past = new Date(now.getTime() - 29 * 86400000);
          this._customEnd = now.toISOString().slice(0, 10);
          this._customStart = past.toISOString().slice(0, 10);
          this._render();
        }
        this._fetchPeriodStats();
      });
    });

    const startInput = this.shadowRoot.querySelector(".p-start");
    const endInput = this.shadowRoot.querySelector(".p-end");
    if (startInput && endInput) {
      const onDate = () => {
        this._customStart = startInput.value;
        this._customEnd = endInput.value;
        if (this._customStart && this._customEnd) this._fetchPeriodStats();
      };
      startInput.addEventListener("change", onDate);
      endInput.addEventListener("change", onDate);
    }

    const svg = this.shadowRoot.querySelector("svg.chart");
    if (svg) {
      const handleMove = (clientX) => {
        const bins = this._sortedBins || [];
        if (!bins.length || !this._ranges) return;
        const rect = svg.getBoundingClientRect();
        const svgX = ((clientX - rect.left) / Math.max(1, rect.width)) * 640;
        let bestIdx = 0;
        let bestDist = Infinity;
        bins.forEach((b, idx) => {
          const dist = Math.abs(this._x(b.temp, this._ranges) - svgX);
          if (dist < bestDist) {
            bestDist = dist;
            bestIdx = idx;
          }
        });
        if (bestDist <= 42) {
          if (this._hoverIdx !== bestIdx) {
            this._hoverIdx = bestIdx;
            this._updateHoverUI();
          }
        } else if (this._hoverIdx != null) {
          this._hoverIdx = null;
          this._updateHoverUI();
        }
      };

      svg.addEventListener("mousemove", (e) => handleMove(e.clientX));
      svg.addEventListener("touchstart", (e) => {
        if (e.touches && e.touches[0]) handleMove(e.touches[0].clientX);
      }, { passive: true });
      svg.addEventListener("mouseleave", () => {
        this._hoverIdx = null;
        this._updateHoverUI();
      });
    }
  }

  _esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  _render() {
    if (!this.shadowRoot) return;
    const d = this._data || {};
    const bins = [...(d.bins || [])].sort((a, b) => a.temp - b.temp);
    this._sortedBins = bins;
    const samples = d.samples || [];
    const refCurve = d.reference_curve || [];
    const reg = d.regression || {};
    const season = d.season || {};
    const v = this._visible;

    const r = this._calcRanges(bins, samples, refCurve);
    this._ranges = r;

    const inX = (t) => t >= r.minT && t <= r.maxT;
    const copPts = v.cop
      ? bins.filter((b) => inX(b.temp)).map((b) => `${this._x(b.temp, r).toFixed(1)},${this._yLeft(b.cop, r).toFixed(1)}`).join(" ")
      : "";
    const thPts = v.thermal
      ? bins.filter((b) => inX(b.temp)).map((b) => `${this._x(b.temp, r).toFixed(1)},${this._yLeft(b.thermal_kw, r).toFixed(1)}`).join(" ")
      : "";
    const totPts = v.electric
      ? bins.filter((b) => inX(b.temp)).map((b) => `${this._x(b.temp, r).toFixed(1)},${this._yLeft(b.total_kw, r).toFixed(1)}`).join(" ")
      : "";
    const roomPts = v.room
      ? bins
          .filter((b) => b.room_temp != null && inX(b.temp))
          .map((b) => `${this._x(b.temp, r).toFixed(1)},${this._yRight(b.room_temp, r).toFixed(1)}`)
          .join(" ")
      : "";
    const refPts = v.ref
      ? refCurve
          .filter((pt) => inX(pt.temp))
          .map((pt) => `${this._x(pt.temp, r).toFixed(1)},${this._yLeft(pt.cop, r).toFixed(1)}`)
          .join(" ")
      : "";

    let regLine = "";
    if (v.thermal && reg.thermal_slope != null && reg.thermal_intercept != null) {
      const t1 = r.minT;
      const t2 = Math.min(18, r.maxT);
      const y1 = this._yLeft(Math.max(0, reg.thermal_slope * t1 + reg.thermal_intercept), r);
      const y2 = this._yLeft(Math.max(0, reg.thermal_slope * t2 + reg.thermal_intercept), r);
      regLine = `<line x1="${this._x(t1, r).toFixed(1)}" y1="${y1.toFixed(1)}" x2="${this._x(t2, r).toFixed(1)}" y2="${y2.toFixed(1)}" stroke="#e67e22" stroke-width="1.8" stroke-dasharray="4 4"/>`;
    }

    const scatter = v.scatter
      ? samples
          .filter((s) => inX(s.o))
          .map((s) => {
            const cx = this._x(s.o, r).toFixed(1);
            const parts = [];
            if (v.cop && s.c != null) {
              parts.push(`<circle cx="${cx}" cy="${this._yLeft(s.c, r).toFixed(1)}" r="2.5" fill="rgba(59,130,246,0.34)"/>`);
            }
            if (v.thermal && s.th != null) {
              parts.push(`<circle cx="${cx}" cy="${this._yLeft(s.th, r).toFixed(1)}" r="2.5" fill="rgba(16,185,129,0.40)"/>`);
            }
            return parts.join("");
          })
          .join("")
      : "";

    const xTicks = [];
    const xStep = r.maxT - r.minT <= 14 ? 2 : 5;
    const xStart = Math.ceil(r.minT / xStep) * xStep;
    for (let t = xStart; t <= r.maxT; t += xStep) {
      xTicks.push(t);
    }

    const binMap = Object.fromEntries(bins.map((b) => [Math.round(b.temp), b]));
    const silentCells = [];
    for (let t = -8; t <= 18; t += 2) {
      const b = binMap[t] || binMap[t + 1];
      const lbl = !b ? "—" : b.silent_pct > 25 ? `${this._esc(b.silent_pct)}%` : this._t("off");
      const cls = b && b.silent_pct > 25 ? "on" : "";
      silentCells.push(`<span class="scell ${cls}">${lbl}</span>`);
    }

    const scopH2 = season.scop_h2 != null ? Number(season.scop_h2).toFixed(2) : "—";
    const scopH3 = season.scop_h3 != null ? Number(season.scop_h3).toFixed(2) : "—";

    const leg = (key, color, label) =>
      `<button type="button" class="leg-btn ${v[key] ? "active" : "off"}" data-series="${key}"><i class="dot" style="background:${color}"></i>${label}</button>`;

    this.shadowRoot.innerHTML = `
      <style>
        ha-card { padding: 16px 18px; font-family: var(--paper-font-body1_-_font-family, sans-serif); }
        .top { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 8px; flex-wrap: wrap; }
        .title { font-size: 16px; font-weight: 700; color: var(--primary-text-color); }
        .sub { font-size: 11.5px; color: var(--secondary-text-color); margin-top: 2px; }
        .top-right { display: flex; gap: 6px; align-items: center; }
        .badge { font-size: 11px; padding: 3px 9px; border-radius: 8px; border: 1px solid rgba(127,127,127,0.3); color: var(--secondary-text-color); }
        .zoom-btn { font-size: 11px; padding: 3px 9px; border-radius: 8px; border: 1px solid rgba(127,127,127,0.32); background: transparent; color: var(--primary-text-color); cursor: pointer; }
        .zoom-btn:hover { background: rgba(127,127,127,0.12); }
        .legend { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; }
        .leg-btn { display: inline-flex; align-items: center; gap: 5px; font-size: 11.5px; color: var(--primary-text-color); background: rgba(127,127,127,0.08); border: 1px solid rgba(127,127,127,0.2); border-radius: 999px; padding: 3px 10px; cursor: pointer; transition: opacity 0.15s, background 0.15s; }
        .leg-btn:hover { background: rgba(127,127,127,0.16); }
        .leg-btn.off { opacity: 0.42; text-decoration: line-through; }
        .dot { display: inline-block; width: 10px; height: 3px; border-radius: 2px; }
        .chart-wrap { position: relative; }
        svg.chart { width: 100%; height: auto; display: block; cursor: crosshair; }
        .tooltip { display: none; position: absolute; top: 12px; z-index: 4; pointer-events: none; min-width: 155px; padding: 8px 10px; border-radius: 10px; background: var(--card-background-color, rgba(24,24,27,0.92)); border: 1px solid rgba(127,127,127,0.28); box-shadow: 0 6px 20px rgba(0,0,0,0.22); font-size: 11.5px; color: var(--primary-text-color); line-height: 1.5; backdrop-filter: blur(8px); }
        .tip-head { font-weight: 700; margin-bottom: 3px; border-bottom: 1px solid rgba(127,127,127,0.2); padding-bottom: 2px; }
        .tip-head span { font-weight: 400; color: var(--secondary-text-color); }
        .tooltip i { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; vertical-align: middle; }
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
        .prog-fill { height: 100%; width: ${Math.max(0, Math.min(100, Number(season.pct_elapsed) || 0))}%; background: #2ecc71; }
        .kpis { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 12px; }
        .kpi-v { font-size: 17px; font-weight: 700; color: var(--primary-text-color); }
        .kpi-l { font-size: 11px; color: var(--secondary-text-color); }
        .cmp-box { border-top: 1px solid rgba(127,127,127,0.2); margin-top: 14px; padding-top: 12px; }
        .cmp-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
        .p-tabs { display: flex; gap: 5px; flex-wrap: wrap; }
        .p-btn { font-size: 11px; padding: 3px 9px; border-radius: 999px; border: 1px solid rgba(127,127,127,0.25); background: transparent; color: var(--secondary-text-color); cursor: pointer; }
        .p-btn.active { background: var(--primary-color, #3b82f6); color: #fff; border-color: transparent; font-weight: 600; }
        .p-dates { display: flex; gap: 6px; align-items: center; margin-bottom: 8px; font-size: 11.5px; color: var(--secondary-text-color); flex-wrap: wrap; }
        .p-dates input { font-size: 11.5px; padding: 3px 6px; border-radius: 6px; border: 1px solid rgba(127,127,127,0.3); background: transparent; color: var(--primary-text-color); }
        .cmp-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
        @media (max-width: 560px) { .cmp-grid { grid-template-columns: repeat(2, 1fr); } }
        .cmp-card { padding: 8px 10px; border-radius: 10px; background: rgba(127,127,127,0.08); }
        .cmp-val { font-size: 15px; font-weight: 700; color: var(--primary-text-color); }
        .cmp-yoy { font-size: 10.5px; color: var(--secondary-text-color); margin-top: 2px; }
        .pos { color: #2ecc71; font-weight: 600; }
        .neg { color: #ef4444; font-weight: 600; }
      </style>
      <ha-card>
        <div class="top">
          <div>
            <div class="title">${this._esc(this._config.title || this._t("default_title"))}</div>
            <div class="sub">${samples.length} ${this._t("samples")} · ${bins.length} ${this._t("bins")}${reg.heat_loss_minus10_kw != null ? ` · ${this._t("heat_loss")}: ${this._esc(reg.heat_loss_minus10_kw)} kW` : ""}${reg.bivalence_temp_c != null ? ` · ${this._t("bivalence")}: ${this._esc(reg.bivalence_temp_c)} °C` : ""}</div>
          </div>
          <div class="top-right">
            <button type="button" class="zoom-btn">${this._zoomActive ? this._t("zoom_full") : this._t("zoom_active")}</button>
            <span class="badge">${this._esc(season.label || this._t("season"))}</span>
          </div>
        </div>

        ${this._config.show_legend !== false ? `
        <div class="legend">
          ${leg("cop", "#3b82f6", this._t("leg_cop"))}
          ${leg("thermal", "#e67e22", this._t("leg_th"))}
          ${leg("electric", "#8b5cf6", this._t("leg_el"))}
          ${leg("room", "#eab308", this._t("leg_room"))}
          ${leg("ref", "#60a5fa", this._t("leg_ref"))}
          ${leg("scatter", "#10b981", this._t("leg_pts"))}
        </div>` : ""}

        <div class="chart-wrap">
          <div class="tooltip"></div>
          <svg class="chart" viewBox="0 0 640 258" xmlns="http://www.w3.org/2000/svg">
            ${r.leftTicks
              .map(
                (val) =>
                  `<line x1="46" y1="${this._yLeft(val, r)}" x2="586" y2="${this._yLeft(val, r)}" class="grid"/><text x="38" y="${this._yLeft(val, r) + 3}" text-anchor="end" class="ax">${val.toFixed(1)}</text>`
              )
              .join("")}
            ${v.room ? r.rightTicks
              .map(
                (val) =>
                  `<text x="594" y="${this._yRight(val, r) + 3}" class="ax" style="fill:#eab308">${val}°</text>`
              )
              .join("") : ""}
            ${xTicks
              .map(
                (t) =>
                  `<line x1="${this._x(t, r)}" y1="25" x2="${this._x(t, r)}" y2="230" class="grid"/><text x="${this._x(t, r)}" y="246" text-anchor="middle" class="ax">${t}°</text>`
              )
              .join("")}

            ${scatter}
            ${refPts ? `<polyline fill="none" stroke="#60a5fa" stroke-width="1.5" stroke-dasharray="3 3" points="${refPts}"/>` : ""}
            ${regLine}
            ${copPts ? `<polyline fill="none" stroke="#3b82f6" stroke-width="2.4" points="${copPts}"/>` : ""}
            ${thPts ? `<polyline fill="none" stroke="#e67e22" stroke-width="2.2" points="${thPts}"/>` : ""}
            ${totPts ? `<polyline fill="none" stroke="#8b5cf6" stroke-width="1.8" points="${totPts}"/>` : ""}
            ${roomPts ? `<polyline fill="none" stroke="#eab308" stroke-width="2" points="${roomPts}"/>` : ""}
            <line class="crosshair" x1="0" y1="25" x2="0" y2="230" stroke="var(--primary-text-color)" stroke-opacity="0.45" stroke-width="1" stroke-dasharray="3 3" visibility="hidden"/>
            <g class="hover-markers"></g>
          </svg>
        </div>

        ${this._config.show_silent_bar !== false ? `
        <div class="sub" style="margin-left:42px; margin-bottom:2px">${this._t("silent_hdr")}</div>
        <div class="silent-bar">${silentCells.join("")}</div>` : ""}

        ${this._config.show_season_box !== false ? `
        <div class="season-box">
          <div class="season-top">
            <div>
              <div class="sub">${this._t("scop_h2")}</div>
              <div class="scop-big">${this._esc(scopH2)}</div>
              <div class="scop-h3">${this._esc(scopH3)} <span class="sub">${this._t("scop_h3")}</span></div>
              <div class="sub">${this._esc(season.active_hours ?? 0)} ${this._t("active_hrs")}</div>
            </div>
            <div>
              <div class="sub">${this._esc(season.pct_elapsed ?? 0)}${this._t("pct_elapsed")}</div>
              <div class="prog-track"><div class="prog-fill"></div></div>
            </div>
          </div>
          <div class="kpis">
            <div><div class="kpi-v">${this._esc(season.net_heat_kwh ?? 0)} kWh</div><div class="kpi-l">${this._t("net_heat")}</div></div>
            <div><div class="kpi-v">${this._esc(season.elec_kwh ?? 0)} kWh</div><div class="kpi-l">${this._t("elec_heat")}</div></div>
            <div><div class="kpi-v" style="color:#a78bfa">${this._esc(season.buh_kwh ?? 0)} kWh</div><div class="kpi-l">${this._t("buh_heat")}</div></div>
          </div>
        </div>` : ""}

        ${this._config.show_period_compare !== false ? this._renderCompareSection() : ""}
      </ha-card>
    `;

    this._bindEvents();
    this._updateHoverUI();
  }

  _renderCompareSection() {
    const pBtn = (id, lbl) =>
      `<button type="button" class="p-btn ${this._period === id ? "active" : ""}" data-period="${id}">${lbl}</button>`;

    const pd = this._periodData || {};
    const cur = pd.current || {};
    const prev = pd.previous || {};
    const diff = pd.diff || {};

    const fmtDelta = (val, unit = "%", goodWhenPositive = true) => {
      if (val == null) return "";
      const sign = val > 0 ? "+" : "";
      const cls = val === 0 ? "" : (val > 0) === goodWhenPositive ? "pos" : "neg";
      return `<span class="${cls}">${sign}${this._esc(val)}${this._esc(unit)}</span>`;
    };

    const customDates = this._period === "custom"
      ? `<div class="p-dates">${this._t("from")} <input type="date" class="p-start" value="${this._esc(this._customStart)}"/> ${this._t("to")} <input type="date" class="p-end" value="${this._esc(this._customEnd)}"/></div>`
      : "";

    return `
      <div class="cmp-box">
        <div class="cmp-head">
          <div class="sub" style="font-weight:600">${this._t("cmp_hdr")}</div>
          <div class="p-tabs">
            ${pBtn("season", this._t("p_season"))}
            ${pBtn("30d", this._t("p_30d"))}
            ${pBtn("month", this._t("p_month"))}
            ${pBtn("year", this._t("p_year"))}
            ${pBtn("custom", this._t("p_custom"))}
          </div>
        </div>
        ${customDates}
        ${
          cur.has_data
            ? `<div class="sub" style="margin-bottom:6px">${this._esc(cur.label)}${prev.has_data ? ` vs. ${this._esc(prev.label)}` : this._t("no_prev")}</div>
               <div class="cmp-grid">
                 <div class="cmp-card">
                   <div class="kpi-l">${this._t("avg_cop")}</div>
                   <div class="cmp-val">${cur.cop != null ? cur.cop.toFixed(2) : "—"}</div>
                   <div class="cmp-yoy">${prev.has_data && prev.cop != null ? `${this._t("last_yr")}: ${prev.cop.toFixed(2)} (${fmtDelta(diff.cop_diff, "", true)})` : "—"}</div>
                 </div>
                 <div class="cmp-card">
                   <div class="kpi-l">${this._t("elec_use")}</div>
                   <div class="cmp-val">${this._esc(cur.elec_kwh)} kWh</div>
                   <div class="cmp-yoy">${prev.has_data ? `${this._t("last_yr")}: ${this._esc(prev.elec_kwh)} kWh (${fmtDelta(diff.elec_pct, "%", false)})` : "—"}</div>
                 </div>
                 <div class="cmp-card">
                   <div class="kpi-l">${this._t("heat_out")}</div>
                   <div class="cmp-val">${this._esc(cur.thermal_kwh)} kWh</div>
                   <div class="cmp-yoy">${prev.has_data ? `${this._t("last_yr")}: ${this._esc(prev.thermal_kwh)} kWh (${fmtDelta(diff.thermal_pct, "%", true)})` : "—"}</div>
                 </div>
                 <div class="cmp-card">
                   <div class="kpi-l">${this._t("kwh_hdd")}</div>
                   <div class="cmp-val">${cur.kwh_per_hdd != null ? cur.kwh_per_hdd.toFixed(3) : "—"}</div>
                   <div class="cmp-yoy">${prev.has_data && prev.kwh_per_hdd != null ? `${this._t("last_yr")}: ${prev.kwh_per_hdd.toFixed(3)} (${fmtDelta(diff.kwh_per_hdd_pct, "%", false)})` : `${this._t("out_avg")}: ${this._esc(cur.avg_outside_temp_c ?? "—")} °C`}</div>
                 </div>
               </div>`
            : `<div class="sub">${this._t("no_hist")}</div>`
        }
      </div>
    `;
  }
}

if (!customElements.get("cop-monitor-curve-card")) {
  customElements.define("cop-monitor-curve-card", CopMonitorCurveCard);
}

class CopMonitorCurveCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = {
      title: "", prefix: "warmtepomp",
      show_legend: true, show_silent_bar: true, show_season_box: true, show_period_compare: true,
      default_zoom: false, default_period: "season",
      ...config,
    };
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
    const tr = CURVE_I18N[lang] || CURVE_I18N.en;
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
      { name: "show_legend", label: tr.ed_leg, selector: { boolean: {} } },
      { name: "show_silent_bar", label: tr.ed_sil, selector: { boolean: {} } },
      { name: "show_season_box", label: tr.ed_seas, selector: { boolean: {} } },
      { name: "show_period_compare", label: tr.ed_cmp, selector: { boolean: {} } },
      { name: "default_zoom", label: tr.ed_zoom, selector: { boolean: {} } },
      {
        name: "default_period",
        label: tr.ed_per,
        selector: {
          select: {
            options: [
              { value: "season", label: tr.p_season },
              { value: "30d", label: tr.p_30d },
              { value: "month", label: tr.p_month },
              { value: "year", label: tr.p_year },
            ],
          },
        },
      },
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
    description: "Interactieve scatter- en trendgrafiek (COP, warmtevraag, binnentemp, Daikin-referentie) + stookseizoen-SCOP.",
  });
}