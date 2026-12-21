"""Pure calculation and bounded energy-integration engine for COP Monitor v2."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from .const import (
    DEFAULT_FLUID_HEAT_CAPACITY,
    DEFAULT_GAS_PRICE_PER_M3,
    DEFAULT_MAX_COP,
    DEFAULT_MAX_DT_SECONDS,
    DEFAULT_MIN_POWER_W,
    DEFAULT_WATER_TEMP_COMPENSATION,
    GAS_USEFUL_KWH_PER_M3,
    MIN_VALID_COP,
)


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
    # Density (kg/L) Kell approximation around 4..80 °C
    rho = 1.0001 - 0.000045 * t - 0.0000037 * (t * t)
    # Specific heat cp (kJ/(kg·K)) ~4.184 around 20..50 °C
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


@dataclass
class CopCalculator:
    """Stateful COP, SEPEMO H2/H3/H4, defrost, cycling, and energy integrator."""

    min_power_w: float = DEFAULT_MIN_POWER_W
    max_cop: float = DEFAULT_MAX_COP
    fluid_heat_capacity: float = DEFAULT_FLUID_HEAT_CAPACITY
    water_temp_compensation: bool = DEFAULT_WATER_TEMP_COMPENSATION
    max_dt_seconds: int = DEFAULT_MAX_DT_SECONDS
    gas_price_per_m3: float = DEFAULT_GAS_PRICE_PER_M3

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
    last_outside_temp: float | None = None
    last_price_eur_kwh: float | None = None
    last_ts: datetime | None = None
    last_run_simulated: bool = False
    _was_running: bool = False
    _was_defrost: bool = False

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

    current_day: date | None = None
    current_month: tuple[int, int] | None = None

    def rollover_if_needed(self, now: datetime) -> bool:
        """Reset daily/monthly counters when local calendar day or month changes."""
        changed = False
        today = now.date()
        ym = (now.year, now.month)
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
        return_temp_c: float | None = None,
        mode: str | None = None,
        defrost_active: bool = False,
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
        valid_thermal_w = max(0.0, raw_thermal_w) if raw_thermal_w is not None else 0.0

        mode_class = classify_mode(mode, defrost_active=defrost_active)
        is_running = total_elec_w >= self.min_power_w

        # Cycle & defrost counters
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
            avg_aux_w = aux_w
            avg_thermal_w = valid_thermal_w
        elif self.last_ts is not None:
            gap = (now - self.last_ts).total_seconds()
            if 0 < gap <= self.max_dt_seconds:
                dt_seconds = gap
                avg_elec_w = (self.last_elec_w + total_elec_w) / 2.0
                avg_h2_w = (self.last_h2_w + h2_w) / 2.0
                avg_buh_w = (self.last_buh_w + buh_w) / 2.0
                avg_aux_w = (self.last_aux_w + aux_w) / 2.0
                avg_thermal_w = (self.last_thermal_w + valid_thermal_w) / 2.0

        if dt_seconds is not None:
            factor = 3_600_000.0
            delta_elec_kwh = (avg_elec_w * dt_seconds) / factor
            delta_h2_kwh = (avg_h2_w * dt_seconds) / factor
            delta_buh_kwh = (avg_buh_w * dt_seconds) / factor
            delta_aux_kwh = (avg_aux_w * dt_seconds) / factor
            delta_thermal_kwh = (avg_thermal_w * dt_seconds) / factor

            self.daily_elec_kwh += delta_elec_kwh
            self.daily_h2_elec_kwh += delta_h2_kwh
            self.daily_buh_elec_kwh += delta_buh_kwh
            self.daily_aux_elec_kwh += delta_aux_kwh
            self.daily_thermal_kwh += delta_thermal_kwh

            self.monthly_elec_kwh += delta_elec_kwh
            self.monthly_thermal_kwh += delta_thermal_kwh
            self.total_elec_kwh += delta_elec_kwh
            self.total_h2_elec_kwh += delta_h2_kwh
            self.total_thermal_kwh += delta_thermal_kwh

            if price_eur_kwh is not None and price_eur_kwh > 0:
                self.daily_cost_eur += delta_elec_kwh * price_eur_kwh

            if is_running:
                self.daily_active_seconds += dt_seconds

            if is_defrost:
                self.daily_defrost_elec_kwh += delta_elec_kwh
            elif not is_running:
                self.daily_standby_elec_kwh += delta_elec_kwh
            elif mode_class == "heating":
                self.daily_heating_elec_kwh += delta_elec_kwh
                self.daily_heating_thermal_kwh += delta_thermal_kwh
                self.total_heating_elec_kwh += delta_elec_kwh
                self.total_heating_thermal_kwh += delta_thermal_kwh
            elif mode_class == "dhw":
                self.daily_dhw_elec_kwh += delta_elec_kwh
                self.daily_dhw_thermal_kwh += delta_thermal_kwh
                self.total_dhw_elec_kwh += delta_elec_kwh
                self.total_dhw_thermal_kwh += delta_thermal_kwh

        # Live COP & Carnot / Exergy efficiency
        if (
            not is_defrost
            and is_running
            and raw_thermal_w is not None
            and raw_thermal_w > 0
        ):
            raw_cop = raw_thermal_w / total_elec_w
            if MIN_VALID_COP <= raw_cop <= self.max_cop:
                self.live_cop = round(raw_cop, 2)
            else:
                self.live_cop = None
        else:
            self.live_cop = None

        if (
            self.live_cop is not None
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

        self.last_elec_w = round(total_elec_w, 1)
        self.last_h2_w = round(h2_w, 1)
        self.last_buh_w = round(buh_w, 1)
        self.last_aux_w = round(aux_w, 1)
        self.last_thermal_w = round(valid_thermal_w, 1)
        self.last_delta_t = delta_t
        self.last_effective_cap = eff_cap
        self.last_mode = "Defrost" if is_defrost else mode
        self.last_outside_temp = outside_temp_c
        self.last_price_eur_kwh = price_eur_kwh
        self.last_ts = now
        self.last_run_simulated = simulated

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
