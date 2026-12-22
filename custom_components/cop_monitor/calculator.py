"""Pure calculation, degree-minutes, season tracking, and energy engine for COP Monitor v3."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any

from .const import (
    DEFAULT_FLUID_HEAT_CAPACITY,
    DEFAULT_GAS_PRICE_PER_M3,
    DEFAULT_MAX_COP,
    DEFAULT_MAX_DT_SECONDS,
    DEFAULT_MIN_POWER_W,
    DEFAULT_REFERENCE_MODEL,
    DEFAULT_WATER_TEMP_COMPENSATION,
    GAS_USEFUL_KWH_PER_M3,
    MAX_RECENT_SAMPLES,
    MIN_SAMPLE_INTERVAL_SEC,
    MIN_VALID_COP,
)
from .specs import get_spec_curve, interpolate_spec


def safe_float(value: Any) -> float | None:
    """Convert a state or value to float safely, returning None if invalid."""
    if value is None or value in ("unknown", "unavailable", "", "None"):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def normalize_power_w(value: Any, unit: str | None) -> float | None:
    """Normalize a power reading (W or kW) to Watts."""
    num = safe_float(value)
    if num is None:
        return None
    if unit and unit.strip().lower() == "kw":
        return num * 1000.0
    return num


def normalize_flow_l_min(value: Any, unit: str | None) -> float | None:
    """Normalize a volume flow reading (L/min or m3/h) to L/min."""
    num = safe_float(value)
    if num is None:
        return None
    if unit and unit.strip().lower() in ("m³/h", "m3/h"):
        return (num * 1000.0) / 60.0
    return num


def classify_mode(mode_str: str | None, defrost_active: bool = False) -> str:
    """Classify a heat pump mode string into heating, dhw, defrost, cooling, idle, or other."""
    if defrost_active:
        return "defrost"
    if not mode_str:
        return "other"
    m = mode_str.strip().lower()
    if "defrost" in m or "ontdooi" in m:
        return "defrost"
    if any(k in m for k in ("dhw", "water", "boiler", "tapwater")):
        return "dhw"
    if any(k in m for k in ("heating", "space", "verwarm")):
        return "heating"
    if "cool" in m or "koel" in m:
        return "cooling"
    if m in ("off", "uit", "idle", "standby", "fan only"):
        return "idle"
    return "other"


def water_heat_capacity_wh_per_l_k(avg_temp_c: float) -> float:
    """Return temperature-compensated rho*cp in Wh/(L·K) for pure water (0..90 °C)."""
    t = max(0.0, min(90.0, avg_temp_c))
    rho = 1.0001 - 0.000045 * t - 0.0000037 * (t * t)
    cp_kj = 4.217 - 0.0022 * t + 0.000028 * (t * t)
    return (rho * cp_kj) / 3.6


def compute_thermal_power_w(
    thermal_power_w: float | None,
    flow_l_min: float | None,
    supply_temp_c: float | None,
    return_temp_c: float | None,
    fluid_heat_capacity: float = DEFAULT_FLUID_HEAT_CAPACITY,
    water_temp_compensation: bool = DEFAULT_WATER_TEMP_COMPENSATION,
) -> tuple[float | None, float | None, float]:
    """Compute thermal power in W, delta-T in K/C, and effective heat capacity factor."""
    delta_t: float | None = None
    effective_cap = fluid_heat_capacity
    if supply_temp_c is not None and return_temp_c is not None:
        delta_t = round(supply_temp_c - return_temp_c, 2)
        if water_temp_compensation:
            effective_cap = round(
                water_heat_capacity_wh_per_l_k((supply_temp_c + return_temp_c) / 2.0),
                4,
            )

    if thermal_power_w is not None:
        return thermal_power_w, delta_t, effective_cap

    if (
        flow_l_min is not None
        and supply_temp_c is not None
        and return_temp_c is not None
    ):
        raw_dt = supply_temp_c - return_temp_c
        q_w = flow_l_min * 60.0 * effective_cap * raw_dt
        return q_w, round(raw_dt, 2), effective_cap

    return None, delta_t, effective_cap


def compute_heating_season_progress(now: datetime) -> tuple[str, float]:
    """Return (season_label, pct_elapsed) for Oct 1 -> Apr 30."""
    d = now.date()
    if d.month >= 10:
        start = date(d.year, 10, 1)
        end = date(d.year + 1, 4, 30)
    elif d.month <= 4:
        start = date(d.year - 1, 10, 1)
        end = date(d.year, 4, 30)
    else:
        return f"{d.year}-{d.year + 1}", 100.0

    total_days = max(1, (end - start).days)
    elapsed = max(0, min(total_days, (d - start).days))
    return f"1 okt {start.year} – 30 apr {end.year}", round((elapsed / total_days) * 100.0, 1)


@dataclass
class CopCalculator:
    """Stateful COP, SEPEMO H2/H3/H4, Energy Integral, season & curve engine."""

    min_power_w: float = DEFAULT_MIN_POWER_W
    max_cop: float = DEFAULT_MAX_COP
    fluid_heat_capacity: float = DEFAULT_FLUID_HEAT_CAPACITY
    water_temp_compensation: bool = DEFAULT_WATER_TEMP_COMPENSATION
    max_dt_seconds: int = DEFAULT_MAX_DT_SECONDS
    gas_price_per_m3: float = DEFAULT_GAS_PRICE_PER_M3
    reference_model: str = DEFAULT_REFERENCE_MODEL

    live_cop: float | None = None
    carnot_cop: float | None = None
    exergy_efficiency_pct: float | None = None

    last_elec_w: float = 0.0
    last_h2_w: float = 0.0
    last_buh_w: float = 0.0
    last_aux_w: float = 0.0
    last_thermal_w: float = 0.0
    last_delta_t: float | None = None
    last_effective_cap: float = DEFAULT_FLUID_HEAT_CAPACITY
    last_mode: str | None = None
    last_mode_class: str = "idle"
    last_outside_temp: float | None = None
    last_room_temp: float | None = None
    last_room_setpoint: float | None = None
    last_supply_setpoint: float | None = None
    last_price_eur_kwh: float | None = None
    last_ts: datetime | None = None
    status_since: datetime | None = None
    last_run_simulated: bool = False
    _was_running: bool = False
    _was_defrost: bool = False

    # Energy Integral (degree-minutes)
    energy_integral_deg_min: float = 0.0

    # Daily counters
    daily_elec_kwh: float = 0.0
    daily_h2_elec_kwh: float = 0.0
    daily_buh_elec_kwh: float = 0.0
    daily_aux_elec_kwh: float = 0.0
    daily_thermal_kwh: float = 0.0
    daily_cost_eur: float = 0.0
    daily_heating_elec_kwh: float = 0.0
    daily_heating_thermal_kwh: float = 0.0
    daily_dhw_elec_kwh: float = 0.0
    daily_dhw_thermal_kwh: float = 0.0
    daily_standby_elec_kwh: float = 0.0
    daily_defrost_elec_kwh: float = 0.0
    daily_defrost_cycles: int = 0
    daily_compressor_starts: int = 0
    daily_active_seconds: float = 0.0
    daily_defrost_seconds: float = 0.0
    daily_outside_temp_sum: float = 0.0
    daily_outside_temp_seconds: float = 0.0

    # Monthly & total counters
    monthly_elec_kwh: float = 0.0
    monthly_thermal_kwh: float = 0.0
    total_elec_kwh: float = 0.0
    total_h2_elec_kwh: float = 0.0
    total_thermal_kwh: float = 0.0
    total_heating_elec_kwh: float = 0.0
    total_heating_thermal_kwh: float = 0.0
    total_dhw_elec_kwh: float = 0.0
    total_dhw_thermal_kwh: float = 0.0

    # Cooling (SEER)
    total_cooling_elec_kwh: float = 0.0
    total_cooling_thermal_kwh: float = 0.0

    # Heating season counters (Oct 1 -> Apr 30)
    season_label: str = ""
    season_heating_thermal_kwh: float = 0.0
    season_heating_elec_kwh: float = 0.0
    season_buh_kwh: float = 0.0
    season_active_seconds: float = 0.0
    season_heat_loss_num: float = 0.0
    season_heat_loss_den: float = 0.0

    # Curve analytics (persisted in Store)
    temp_bins: dict[str, dict[str, float | int]] = field(default_factory=dict)
    recent_samples: list[dict[str, float | int]] = field(default_factory=list)
    _last_sample_store_ts: datetime | None = None

    current_day: date | None = None
    current_month: tuple[int, int] | None = None

    def rollover_if_needed(self, now: datetime) -> bool:
        """Reset daily/monthly/season counters when calendar periods change."""
        changed = False
        today = now.date()
        ym = (now.year, now.month)
        s_label, _ = compute_heating_season_progress(now)

        if self.current_day is None:
            self.current_day = today
        elif today != self.current_day:
            self.reset_daily()
            self.current_day = today
            changed = True

        if self.current_month is None:
            self.current_month = ym
        elif ym != self.current_month:
            self.monthly_elec_kwh = 0.0
            self.monthly_thermal_kwh = 0.0
            self.current_month = ym
            changed = True

        if not self.season_label:
            self.season_label = s_label
        elif s_label != self.season_label and now.month == 10:
            self.season_heating_thermal_kwh = 0.0
            self.season_heating_elec_kwh = 0.0
            self.season_buh_kwh = 0.0
            self.season_active_seconds = 0.0
            self.season_heat_loss_num = 0.0
            self.season_heat_loss_den = 0.0
            self.temp_bins.clear()
            self.recent_samples.clear()
            self.season_label = s_label
            changed = True

        return changed

    def process_sample(
        self,
        *,
        now: datetime,
        power_w: float | None,
        buh_power_w: float | None = 0.0,
        aux_pump_power_w: float | None = 0.0,
        thermal_power_w: float | None = None,
        flow_l_min: float | None = None,
        supply_temp_c: float | None = None,
        supply_setpoint_c: float | None = None,
        return_temp_c: float | None = None,
        room_temp_c: float | None = None,
        room_setpoint_c: float | None = None,
        mode: str | None = None,
        defrost_active: bool = False,
        silent_active: bool = False,
        outside_temp_c: float | None = None,
        price_eur_kwh: float | None = None,
        override_dt_seconds: float | None = None,
        simulated: bool = False,
    ) -> None:
        """Process a real or simulated measurement sample."""
        self.rollover_if_needed(now)

        h2_w = max(0.0, power_w) if power_w is not None else 0.0
        buh_w = max(0.0, buh_power_w) if buh_power_w is not None else 0.0
        aux_w = max(0.0, aux_pump_power_w) if aux_pump_power_w is not None else 0.0
        total_elec_w = h2_w + buh_w + aux_w

        raw_thermal_w, delta_t, eff_cap = compute_thermal_power_w(
            thermal_power_w=thermal_power_w,
            flow_l_min=flow_l_min,
            supply_temp_c=supply_temp_c,
            return_temp_c=return_temp_c,
            fluid_heat_capacity=self.fluid_heat_capacity,
            water_temp_compensation=self.water_temp_compensation,
        )

        mode_class = classify_mode(mode, defrost_active=defrost_active)
        is_cooling = mode_class == "cooling"
        if is_cooling and raw_thermal_w is not None and raw_thermal_w < 0:
            valid_thermal_w = abs(raw_thermal_w)
        else:
            valid_thermal_w = max(0.0, raw_thermal_w) if raw_thermal_w is not None else 0.0

        is_running = total_elec_w >= self.min_power_w

        # Track status duration
        if (
            self.status_since is None
            or mode_class != self.last_mode_class
            or is_running != self._was_running
        ):
            self.status_since = now

        if is_running and not self._was_running:
            self.daily_compressor_starts += 1
        self._was_running = is_running

        is_defrost = mode_class == "defrost"
        if is_defrost and not self._was_defrost:
            self.daily_defrost_cycles += 1
        self._was_defrost = is_defrost

        # Bounded energy integration
        dt_seconds: float | None = None
        if override_dt_seconds is not None and override_dt_seconds > 0:
            dt_seconds = float(override_dt_seconds)
            avg_elec_w = total_elec_w
            avg_h2_w = h2_w
            avg_buh_w = buh_w
            avg_thermal_w = valid_thermal_w
        elif self.last_ts is not None:
            gap = (now - self.last_ts).total_seconds()
            if 0 < gap <= self.max_dt_seconds:
                dt_seconds = gap
                avg_elec_w = (self.last_elec_w + total_elec_w) / 2.0
                avg_h2_w = (self.last_h2_w + h2_w) / 2.0
                avg_buh_w = (self.last_buh_w + buh_w) / 2.0
                avg_thermal_w = (self.last_thermal_w + valid_thermal_w) / 2.0

        if dt_seconds is not None:
            factor = 3_600_000.0
            delta_elec_kwh = (avg_elec_w * dt_seconds) / factor
            delta_h2_kwh = (avg_h2_w * dt_seconds) / factor
            delta_buh_kwh = (avg_buh_w * dt_seconds) / factor
            delta_thermal_kwh = (avg_thermal_w * dt_seconds) / factor

            self.daily_elec_kwh += delta_elec_kwh
            self.daily_h2_elec_kwh += delta_h2_kwh
            self.daily_buh_elec_kwh += delta_buh_kwh
            if not is_cooling:
                self.daily_thermal_kwh += delta_thermal_kwh
                self.monthly_thermal_kwh += delta_thermal_kwh
                self.total_thermal_kwh += delta_thermal_kwh

            self.monthly_elec_kwh += delta_elec_kwh
            self.total_elec_kwh += delta_elec_kwh
            self.total_h2_elec_kwh += delta_h2_kwh

            if price_eur_kwh is not None and price_eur_kwh > 0:
                self.daily_cost_eur += delta_elec_kwh * price_eur_kwh

            if is_running:
                self.daily_active_seconds += dt_seconds

            if outside_temp_c is not None:
                self.daily_outside_temp_sum += outside_temp_c * dt_seconds
                self.daily_outside_temp_seconds += dt_seconds

            # Energy Integral (°min) during active heating
            if (
                is_running
                and mode_class == "heating"
                and supply_temp_c is not None
                and supply_setpoint_c is not None
            ):
                self.energy_integral_deg_min = max(
                    -300.0,
                    min(
                        300.0,
                        self.energy_integral_deg_min
                        + (supply_temp_c - supply_setpoint_c) * (dt_seconds / 60.0),
                    ),
                )
            elif not is_running and mode_class in ("idle", "other"):
                self.energy_integral_deg_min = 0.0

            if is_defrost:
                self.daily_defrost_elec_kwh += delta_elec_kwh
                self.daily_defrost_seconds += dt_seconds
            elif not is_running:
                self.daily_standby_elec_kwh += delta_elec_kwh
            elif is_cooling:
                self.total_cooling_elec_kwh += delta_elec_kwh
                self.total_cooling_thermal_kwh += delta_thermal_kwh
            elif mode_class == "heating":
                self.daily_heating_elec_kwh += delta_elec_kwh
                self.daily_heating_thermal_kwh += delta_thermal_kwh
                self.total_heating_elec_kwh += delta_elec_kwh
                self.total_heating_thermal_kwh += delta_thermal_kwh
                # Season heating
                self.season_heating_thermal_kwh += delta_thermal_kwh
                self.season_heating_elec_kwh += delta_h2_kwh
                self.season_buh_kwh += delta_buh_kwh
                self.season_active_seconds += dt_seconds
                if (
                    not simulated
                    and is_running
                    and valid_thermal_w > 0
                    and room_temp_c is not None
                    and outside_temp_c is not None
                    and (room_temp_c - outside_temp_c) >= 3.0
                ):
                    self.season_heat_loss_num += valid_thermal_w * dt_seconds
                    self.season_heat_loss_den += (room_temp_c - outside_temp_c) * dt_seconds
            elif mode_class == "dhw":
                self.daily_dhw_elec_kwh += delta_elec_kwh
                self.daily_dhw_thermal_kwh += delta_thermal_kwh
                self.total_dhw_elec_kwh += delta_elec_kwh
                self.total_dhw_thermal_kwh += delta_thermal_kwh

        # Live COP & Carnot / Exergy
        if (
            not is_defrost
            and is_running
            and valid_thermal_w > 0
            and total_elec_w > 0
        ):
            raw_cop = valid_thermal_w / total_elec_w
            self.live_cop = (
                round(raw_cop, 2) if MIN_VALID_COP <= raw_cop <= self.max_cop else None
            )
        else:
            self.live_cop = None

        if (
            self.live_cop is not None
            and not is_cooling
            and supply_temp_c is not None
            and outside_temp_c is not None
            and supply_temp_c > outside_temp_c
        ):
            t_supply_k = supply_temp_c + 273.15
            t_outside_k = outside_temp_c + 273.15
            c_cop = t_supply_k / (t_supply_k - t_outside_k)
            self.carnot_cop = round(c_cop, 2)
            self.exergy_efficiency_pct = round((self.live_cop / c_cop) * 100.0, 1)
        else:
            self.carnot_cop = None
            self.exergy_efficiency_pct = None

        # Record curve sample & outside-temp bin (heating only, non-simulated or explicit)
        if (
            not simulated
            and not is_defrost
            and is_running
            and mode_class == "heating"
            and self.live_cop is not None
            and outside_temp_c is not None
            and (
                self._last_sample_store_ts is None
                or (now - self._last_sample_store_ts).total_seconds()
                >= MIN_SAMPLE_INTERVAL_SEC
            )
        ):
            self._record_curve_point(
                now=now,
                outside_temp_c=outside_temp_c,
                cop=self.live_cop,
                thermal_kw=valid_thermal_w / 1000.0,
                total_kw=total_elec_w / 1000.0,
                room_temp_c=room_temp_c,
                silent_active=silent_active,
            )

        self.last_elec_w = round(total_elec_w, 1)
        self.last_h2_w = round(h2_w, 1)
        self.last_buh_w = round(buh_w, 1)
        self.last_aux_w = round(aux_w, 1)
        self.last_thermal_w = round(valid_thermal_w, 1)
        self.last_delta_t = delta_t
        self.last_effective_cap = eff_cap
        self.last_mode = "Defrost" if is_defrost else mode
        self.last_mode_class = mode_class
        self.last_outside_temp = outside_temp_c
        self.last_room_temp = room_temp_c
        self.last_room_setpoint = room_setpoint_c
        self.last_supply_setpoint = supply_setpoint_c
        self.last_price_eur_kwh = price_eur_kwh
        self.last_ts = now
        self.last_run_simulated = simulated

    def _record_curve_point(
        self,
        *,
        now: datetime,
        outside_temp_c: float,
        cop: float,
        thermal_kw: float,
        total_kw: float,
        room_temp_c: float | None,
        silent_active: bool,
    ) -> None:
        """Store a downsampled point and update its 1 °C temperature bin."""
        bin_key = str(int(round(outside_temp_c)))
        b = self.temp_bins.setdefault(
            bin_key,
            {
                "count": 0,
                "sum_cop": 0.0,
                "sum_th_kw": 0.0,
                "sum_tot_kw": 0.0,
                "sum_room": 0.0,
                "room_cnt": 0,
                "silent_cnt": 0,
            },
        )
        b["count"] = int(b["count"]) + 1
        b["sum_cop"] = float(b["sum_cop"]) + cop
        b["sum_th_kw"] = float(b["sum_th_kw"]) + thermal_kw
        b["sum_tot_kw"] = float(b["sum_tot_kw"]) + total_kw
        if room_temp_c is not None:
            b["sum_room"] = float(b["sum_room"]) + room_temp_c
            b["room_cnt"] = int(b["room_cnt"]) + 1
        if silent_active:
            b["silent_cnt"] = int(b["silent_cnt"]) + 1

        pt: dict[str, float | int] = {
            "t": int(now.timestamp()),
            "o": round(outside_temp_c, 1),
            "c": round(cop, 2),
            "th": round(thermal_kw, 2),
            "tot": round(total_kw, 2),
            "s": 1 if silent_active else 0,
        }
        if room_temp_c is not None:
            pt["r"] = round(room_temp_c, 1)

        self.recent_samples.append(pt)
        if len(self.recent_samples) > MAX_RECENT_SAMPLES:
            self.recent_samples = self.recent_samples[-MAX_RECENT_SAMPLES:]
        self._last_sample_store_ts = now

    def get_curve_payload(self) -> dict[str, Any]:
        """Build analytics payload (bins, samples, linear regression, bivalence, season)."""
        bins_out: list[dict[str, Any]] = []
        reg_x: list[float] = []
        reg_th: list[float] = []
        reg_cop: list[float] = []

        for k in sorted(self.temp_bins, key=lambda x: int(x)):
            b = self.temp_bins[k]
            cnt = int(b.get("count", 0))
            if cnt <= 0:
                continue
            temp_c = float(k)
            avg_cop = round(float(b["sum_cop"]) / cnt, 2)
            avg_th = round(float(b["sum_th_kw"]) / cnt, 2)
            avg_tot = round(float(b["sum_tot_kw"]) / cnt, 2)
            r_cnt = int(b.get("room_cnt", 0))
            avg_room = round(float(b["sum_room"]) / r_cnt, 1) if r_cnt > 0 else None
            silent_pct = round((int(b.get("silent_cnt", 0)) / cnt) * 100)
            bins_out.append(
                {
                    "temp": temp_c,
                    "count": cnt,
                    "cop": avg_cop,
                    "thermal_kw": avg_th,
                    "total_kw": avg_tot,
                    "room_temp": avg_room,
                    "silent_pct": silent_pct,
                }
            )
            reg_x.append(temp_c)
            reg_th.append(avg_th)
            reg_cop.append(avg_cop)

        # Linear regression for heat demand (kW) & COP vs outside temp
        heat_loss_m10: float | None = None
        th_slope: float | None = None
        th_intercept: float | None = None
        bivalence_temp: float | None = None

        if len(reg_x) >= 3:
            n = len(reg_x)
            mx = sum(reg_x) / n
            my = sum(reg_th) / n
            denom = sum((x - mx) ** 2 for x in reg_x)
            if denom > 0:
                th_slope = sum((x - mx) * (y - my) for x, y in zip(reg_x, reg_th)) / denom
                th_intercept = my - th_slope * mx
                heat_loss_m10 = round(max(0.0, th_slope * (-10.0) + th_intercept), 2)

                # Estimate bivalence point vs reference spec max_kw
                for t_probe in range(-15, 15):
                    _, ref_max = interpolate_spec(self.reference_model, float(t_probe))
                    if ref_max is not None:
                        demand = th_slope * t_probe + th_intercept
                        if demand <= ref_max:
                            bivalence_temp = float(t_probe)
                            break

        s_label, s_pct = compute_heating_season_progress(
            self.last_ts or datetime.now()
        )
        return {
            "reference_model": self.reference_model,
            "reference_curve": get_spec_curve(self.reference_model),
            "bins": bins_out,
            "samples": self.recent_samples,
            "regression": {
                "thermal_slope": round(th_slope, 4) if th_slope is not None else None,
                "thermal_intercept": round(th_intercept, 3) if th_intercept is not None else None,
                "heat_loss_minus10_kw": heat_loss_m10,
                "bivalence_temp_c": bivalence_temp,
            },
            "season": {
                "label": s_label,
                "pct_elapsed": s_pct,
                "scop_h2": self.season_scop_h2,
                "scop_h3": self.season_scop_h3,
                "net_heat_kwh": round(self.season_heating_thermal_kwh, 1),
                "elec_kwh": round(self.season_heating_elec_kwh, 1),
                "buh_kwh": round(self.season_buh_kwh, 1),
                "active_hours": round(self.season_active_seconds / 3600.0, 1),
            },
        }

    def export_store_data(self) -> dict[str, Any]:
        """Serialize persistent season & curve data for HA Store."""
        return {
            "season_label": self.season_label,
            "season_heating_thermal_kwh": self.season_heating_thermal_kwh,
            "season_heating_elec_kwh": self.season_heating_elec_kwh,
            "season_buh_kwh": self.season_buh_kwh,
            "season_active_seconds": self.season_active_seconds,
            "season_heat_loss_num": self.season_heat_loss_num,
            "season_heat_loss_den": self.season_heat_loss_den,
            "temp_bins": self.temp_bins,
            "recent_samples": self.recent_samples,
        }

    def load_store_data(self, data: dict[str, Any] | None) -> None:
        """Restore season & curve data from HA Store."""
        if not data:
            return
        self.season_label = str(data.get("season_label") or "")
        self.season_heating_thermal_kwh = float(data.get("season_heating_thermal_kwh", 0.0))
        self.season_heating_elec_kwh = float(data.get("season_heating_elec_kwh", 0.0))
        self.season_buh_kwh = float(data.get("season_buh_kwh", 0.0))
        self.season_active_seconds = float(data.get("season_active_seconds", 0.0))
        self.season_heat_loss_num = float(data.get("season_heat_loss_num", 0.0))
        self.season_heat_loss_den = float(data.get("season_heat_loss_den", 0.0))
        if isinstance(data.get("temp_bins"), dict):
            self.temp_bins = data["temp_bins"]
        if isinstance(data.get("recent_samples"), list):
            self.recent_samples = data["recent_samples"][-MAX_RECENT_SAMPLES:]

    def reset_daily(self) -> None:
        """Reset only daily counters."""
        self.daily_elec_kwh = 0.0
        self.daily_h2_elec_kwh = 0.0
        self.daily_buh_elec_kwh = 0.0
        self.daily_aux_elec_kwh = 0.0
        self.daily_thermal_kwh = 0.0
        self.daily_cost_eur = 0.0
        self.daily_heating_elec_kwh = 0.0
        self.daily_heating_thermal_kwh = 0.0
        self.daily_dhw_elec_kwh = 0.0
        self.daily_dhw_thermal_kwh = 0.0
        self.daily_standby_elec_kwh = 0.0
        self.daily_defrost_elec_kwh = 0.0
        self.daily_defrost_cycles = 0
        self.daily_compressor_starts = 0
        self.daily_active_seconds = 0.0
        self.daily_defrost_seconds = 0.0
        self.daily_outside_temp_sum = 0.0
        self.daily_outside_temp_seconds = 0.0
        self.last_run_simulated = False

    def reset_all(self) -> None:
        """Reset all daily, monthly, and total SCOP counters."""
        self.reset_daily()
        self.monthly_elec_kwh = 0.0
        self.monthly_thermal_kwh = 0.0
        self.total_elec_kwh = 0.0
        self.total_h2_elec_kwh = 0.0
        self.total_thermal_kwh = 0.0
        self.total_heating_elec_kwh = 0.0
        self.total_heating_thermal_kwh = 0.0
        self.total_dhw_elec_kwh = 0.0
        self.total_dhw_thermal_kwh = 0.0
        self.total_cooling_elec_kwh = 0.0
        self.total_cooling_thermal_kwh = 0.0
        self.energy_integral_deg_min = 0.0
        self.live_cop = None
        self.carnot_cop = None
        self.exergy_efficiency_pct = None
        self.last_ts = None
        self.last_run_simulated = False

    @staticmethod
    def _ratio(num: float, den: float) -> float | None:
        if den <= 0:
            return None
        return round(num / den, 2)

    @property
    def daily_cop(self) -> float | None:
        return self._ratio(self.daily_thermal_kwh, self.daily_elec_kwh)

    @property
    def daily_cop_h2(self) -> float | None:
        return self._ratio(self.daily_thermal_kwh, self.daily_h2_elec_kwh)

    @property
    def monthly_cop(self) -> float | None:
        return self._ratio(self.monthly_thermal_kwh, self.monthly_elec_kwh)

    @property
    def total_scop(self) -> float | None:
        return self._ratio(self.total_thermal_kwh, self.total_elec_kwh)

    @property
    def season_scop_h2(self) -> float | None:
        return self._ratio(self.season_heating_thermal_kwh, self.season_heating_elec_kwh)

    @property
    def season_scop_h3(self) -> float | None:
        return self._ratio(
            self.season_heating_thermal_kwh,
            self.season_heating_elec_kwh + self.season_buh_kwh,
        )

    @property
    def total_seer(self) -> float | None:
        return self._ratio(self.total_cooling_thermal_kwh, self.total_cooling_elec_kwh)

    @property
    def daily_heating_cop(self) -> float | None:
        return self._ratio(self.daily_heating_thermal_kwh, self.daily_heating_elec_kwh)

    @property
    def daily_dhw_cop(self) -> float | None:
        return self._ratio(self.daily_dhw_thermal_kwh, self.daily_dhw_elec_kwh)

    @property
    def avg_run_minutes(self) -> float | None:
        if self.daily_compressor_starts <= 0:
            return None
        return round((self.daily_active_seconds / 60.0) / self.daily_compressor_starts, 1)

    @property
    def cost_per_kwh_heat(self) -> float | None:
        if self.daily_thermal_kwh <= 0 or self.daily_cost_eur <= 0:
            return None
        return round(self.daily_cost_eur / self.daily_thermal_kwh, 4)

    @property
    def daily_gas_saving_eur(self) -> float | None:
        if self.daily_thermal_kwh <= 0 or self.daily_cost_eur <= 0 or self.gas_price_per_m3 <= 0:
            return None
        gas_equiv_eur = (self.daily_thermal_kwh / GAS_USEFUL_KWH_PER_M3) * self.gas_price_per_m3
        return round(gas_equiv_eur - self.daily_cost_eur, 2)

    @property
    def heat_loss_w_per_k(self) -> float | None:
        """Estimated building heat loss coefficient in W/K."""
        if self.season_heat_loss_den <= 0:
            return None
        return round(self.season_heat_loss_num / self.season_heat_loss_den, 1)

    @property
    def avg_outside_temp_today(self) -> float | None:
        """Time-weighted average outside temperature today."""
        if self.daily_outside_temp_seconds <= 0:
            return None
        return round(self.daily_outside_temp_sum / self.daily_outside_temp_seconds, 1)

    @property
    def heating_degree_days_today(self) -> float | None:
        """Heating degree days today relative to 18 °C base."""
        avg_out = self.avg_outside_temp_today
        if avg_out is None:
            return None
        return round(max(0.0, 18.0 - avg_out), 2)

    @property
    def kwh_per_degree_day_today(self) -> float | None:
        """Heating electricity consumption per heating degree day today."""
        hdd = self.heating_degree_days_today
        if hdd is None or hdd < 0.5 or self.daily_heating_elec_kwh <= 0:
            return None
        return round(self.daily_heating_elec_kwh / hdd, 3)

    @property
    def defrost_loss_pct(self) -> float:
        """Percentage of active runtime spent in defrost today."""
        if self.daily_active_seconds <= 0:
            return 0.0
        return round((self.daily_defrost_seconds / self.daily_active_seconds) * 100.0, 1)

    @property
    def defrost_elec_pct(self) -> float:
        """Percentage of daily electricity spent on defrost today."""
        if self.daily_elec_kwh <= 0:
            return 0.0
        return round((self.daily_defrost_elec_kwh / self.daily_elec_kwh) * 100.0, 1)

    @property
    def dhw_elec_share_pct(self) -> float | None:
        """Percentage of active electricity spent on DHW today."""
        total = self.daily_heating_elec_kwh + self.daily_dhw_elec_kwh
        if total <= 0:
            return None
        return round((self.daily_dhw_elec_kwh / total) * 100.0, 1)

    @property
    def dhw_thermal_share_pct(self) -> float | None:
        """Percentage of thermal energy spent on DHW today."""
        if self.daily_thermal_kwh <= 0:
            return None
        return round((self.daily_dhw_thermal_kwh / self.daily_thermal_kwh) * 100.0, 1)

    @property
    def spec_reference_cop(self) -> float | None:
        """Factory reference COP at the current outside temperature."""
        if self.last_outside_temp is None:
            return None
        ref_cop, _ = interpolate_spec(self.reference_model, self.last_outside_temp)
        return round(ref_cop, 2) if ref_cop is not None else None

    @property
    def spec_performance_pct(self) -> float | None:
        """Live COP as a percentage of the factory reference COP."""
        if self.live_cop is None:
            return None
        ref_cop = self.spec_reference_cop
        if ref_cop is None or ref_cop <= 0:
            return None
        return round((self.live_cop / ref_cop) * 100.0, 1)

    @property
    def live_cost_per_kwh_heat(self) -> float | None:
        """Instantaneous cost per kWh of heat (electricity_price / live_cop)."""
        if (
            self.last_price_eur_kwh is None
            or self.live_cop is None
            or self.live_cop <= 0
        ):
            return None
        return round(self.last_price_eur_kwh / self.live_cop, 4)

    @property
    def gas_cost_per_kwh_heat(self) -> float | None:
        """Reference gas boiler cost per kWh of useful heat."""
        if self.gas_price_per_m3 <= 0:
            return None
        return round(self.gas_price_per_m3 / GAS_USEFUL_KWH_PER_M3, 4)

    @property
    def is_short_cycling(self) -> bool:
        """True when compressor starts frequently with short average runtime (< 18 min)."""
        return (
            self.daily_compressor_starts >= 4
            and self.avg_run_minutes is not None
            and self.avg_run_minutes < 18.0
        )

    @property
    def is_frequent_defrost(self) -> bool:
        """True when defrost cycles happen frequently or take >= 12% of runtime."""
        if self.daily_defrost_cycles < 3:
            return False
        if self.defrost_loss_pct >= 12.0:
            return True
        return (
            self.daily_active_seconds > 0
            and (self.daily_active_seconds / 60.0) / self.daily_defrost_cycles < 50.0
        )
