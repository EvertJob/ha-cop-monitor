"""Phase 0/1 Central Write Layer, Shadow Mode & Heating Curve Autotuner foundation."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from .const import (
    AUTOTUNER_MIN_CLEAN_HOURS,
    AUTOTUNER_STEP_C,
    CLEAN_HOUR_MAX_OUTSIDE_SPREAD_C,
    CLEAN_HOUR_MAX_SOLAR_W_M2,
    DEFAULT_CONTROL_MODE,
    DEFAULT_CURVE_T1_OUT,
    DEFAULT_CURVE_T1_SUP,
    DEFAULT_CURVE_T2_OUT,
    DEFAULT_CURVE_T2_SUP,
    DEFAULT_EV_MIN_SURPLUS_W,
    DEFAULT_EV_PHASE_MODE,
    DEFAULT_PV_PRIORITY,
    EV_DHW_LOCKOUT_SECONDS,
    MAX_AUTOTUNER_OFFSET_C,
    MAX_EFFECTIVE_OFFSET_C,
    MIN_AUTOTUNER_OFFSET_C,
    MIN_EFFECTIVE_OFFSET_C,
)

RELOAD_RESTORE_GRACE_SECONDS = 60.0


def clamp(val: float, low: float, high: float) -> float:
    """Clamp val between low and high."""
    return max(low, min(high, val))


def clamp_effective_offset(
    base_autotuner_offset: float,
    price_optimizer_offset: float,
) -> tuple[float, float]:
    """Clamp autotuner offset (±3.0 °C) and combined effective offset (±3.5 °C)."""
    base = round(clamp(base_autotuner_offset, MIN_AUTOTUNER_OFFSET_C, MAX_AUTOTUNER_OFFSET_C), 2)
    eff = round(clamp(base + price_optimizer_offset, MIN_EFFECTIVE_OFFSET_C, MAX_EFFECTIVE_OFFSET_C), 2)
    return base, eff


def compute_heating_curve_target(
    t_outside: float | None,
    t1_out: float = DEFAULT_CURVE_T1_OUT,
    t1_sup: float = DEFAULT_CURVE_T1_SUP,
    t2_out: float = DEFAULT_CURVE_T2_OUT,
    t2_sup: float = DEFAULT_CURVE_T2_SUP,
) -> float | None:
    """Calculate the Daikin 2-point weather-compensated supply target (°C)."""
    if t_outside is None:
        return None
    if t2_out <= t1_out:
        return round(t1_sup, 1)
    if t_outside <= t1_out:
        return round(t1_sup, 1)
    if t_outside >= t2_out:
        return round(t2_sup, 1)
    ratio = (t_outside - t1_out) / (t2_out - t1_out)
    return round(t1_sup + ratio * (t2_sup - t1_sup), 1)


@dataclass
class SmartControlController:
    """Pure-Python Phase 0/1 Shadow Mode & Central Write Layer state machine."""

    control_mode: str = DEFAULT_CONTROL_MODE
    ev_phase_mode: str = DEFAULT_EV_PHASE_MODE
    ev_min_surplus_w: float = DEFAULT_EV_MIN_SURPLUS_W
    pv_priority: str = DEFAULT_PV_PRIORITY
    curve_t1_out: float = DEFAULT_CURVE_T1_OUT
    curve_t1_sup: float = DEFAULT_CURVE_T1_SUP
    curve_t2_out: float = DEFAULT_CURVE_T2_OUT
    curve_t2_sup: float = DEFAULT_CURVE_T2_SUP

    base_autotuner_offset: float = 0.0
    price_optimizer_offset: float = 0.0
    effective_offset: float = 0.0
    optimizer_state: str = "SHADOW_IDLE"
    autotuner_status: str = "collecting"
    pv_surplus_w: float = 0.0
    heat_price_per_kwh: float | None = None

    # Active-control baseline tracking (restored when leaving Active Control or unloading)
    baseline_offset: float | None = None
    has_written_active: bool = False
    written_entity_id: str | None = None
    last_written_device_offset: float | None = None
    _last_restored_baseline: float | None = None
    _last_restored_entity_id: str | None = None
    _last_restored_ts: float | None = None

    clean_hours_today: int = 0
    _outside_window: list[float] = field(default_factory=list)
    _room_errors_today: list[float] = field(default_factory=list)
    _last_clean_hour_key: str | None = None
    _last_autotuner_date: str | None = None
    _last_mode_change: datetime | None = None
    _last_ev_dhw_switch: datetime | None = None
    _last_solar_w_m2: float | None = None
    _last_outside_spread_c: float = 0.0

    def update_config(self, cfg: dict[str, Any]) -> None:
        """Apply updated user options."""
        self.control_mode = str(cfg.get("control_mode", DEFAULT_CONTROL_MODE))
        self.ev_phase_mode = str(cfg.get("ev_phase_mode", DEFAULT_EV_PHASE_MODE))
        self.ev_min_surplus_w = float(cfg.get("ev_min_surplus_w", DEFAULT_EV_MIN_SURPLUS_W))
        self.pv_priority = str(cfg.get("pv_priority", DEFAULT_PV_PRIORITY))
        self.curve_t1_out = float(cfg.get("curve_t1_out", DEFAULT_CURVE_T1_OUT))
        self.curve_t1_sup = float(cfg.get("curve_t1_sup", DEFAULT_CURVE_T1_SUP))
        self.curve_t2_out = float(cfg.get("curve_t2_out", DEFAULT_CURVE_T2_OUT))
        self.curve_t2_sup = float(cfg.get("curve_t2_sup", DEFAULT_CURVE_T2_SUP))
        self.base_autotuner_offset, self.effective_offset = clamp_effective_offset(
            self.base_autotuner_offset,
            self.price_optimizer_offset,
        )

    @property
    def target_device_offset(self) -> float | None:
        """Absolute device offset (baseline + effective adjustment) when baseline is known."""
        if self.baseline_offset is None:
            return None
        return round(self.baseline_offset + self.effective_offset, 2)

    def _capture_baseline(
        self,
        *,
        now: datetime,
        current_device_offset: float | None,
        entity_id: str | None,
    ) -> float | None:
        """Read and store the user's current device offset before any active write."""
        if self.baseline_offset is not None:
            return self.baseline_offset
        if current_device_offset is None:
            return None
        # If an entry reload happened seconds after restoring the baseline on a slow
        # cloud entity whose state still reflects our previous write, keep the original baseline.
        if (
            self._last_restored_baseline is not None
            and self._last_restored_ts is not None
            and entity_id is not None
            and entity_id == self._last_restored_entity_id
            and self.last_written_device_offset is not None
            and abs(now.timestamp() - self._last_restored_ts) <= RELOAD_RESTORE_GRACE_SECONDS
            and round(current_device_offset, 2) == round(self.last_written_device_offset, 2)
        ):
            self.baseline_offset = round(self._last_restored_baseline, 2)
        else:
            self.baseline_offset = round(current_device_offset, 2)
        return self.baseline_offset

    def record_active_write(self, entity_id: str, value: float) -> None:
        """Record that an active write was successfully sent to the device."""
        self.has_written_active = True
        self.written_entity_id = entity_id
        self.last_written_device_offset = round(value, 2)

    def mark_baseline_restored(self, now: datetime) -> None:
        """Clear active-write tracking after the baseline has been restored."""
        self._last_restored_baseline = self.baseline_offset
        self._last_restored_entity_id = self.written_entity_id
        self._last_restored_ts = now.timestamp()
        self.has_written_active = False
        self.baseline_offset = None
        self.written_entity_id = None

    def evaluate_step(
        self,
        *,
        now: datetime,
        outside_temp_c: float | None,
        room_temp_c: float | None,
        room_setpoint_c: float | None,
        solar_w_m2: float | None,
        grid_export_w: float | None,
        pv_power_w: float | None,
        elec_price: float | None,
        cop_hat: float | None,
        energy_integral: float | None,
        is_defrost: bool,
        is_dhw: bool,
        is_holiday: bool,
        is_short_cycling: bool,
        current_device_offset: float | None = None,
        device_offset_entity_id: str | None = None,
    ) -> float | None:
        """Run one Shadow/Active evaluation step.

        Returns the absolute target value to write to the offset number entity
        only in active mode when a baseline has been read and a write is needed.
        """
        self._last_solar_w_m2 = solar_w_m2

        # 1. Modular PV surplus (0 W when no PV/export sensor is configured)
        export_val = max(0.0, grid_export_w) if grid_export_w is not None else 0.0
        pv_val = max(0.0, pv_power_w) if pv_power_w is not None else 0.0
        self.pv_surplus_w = round(export_val if export_val > 0 else 0.0, 1)

        # 2. COP-weighted heat price (EUR/kWh_th)
        if elec_price is not None and cop_hat is not None and cop_hat >= 0.5:
            self.heat_price_per_kwh = round(elec_price / cop_hat, 4)
        else:
            self.heat_price_per_kwh = None

        # 3. Hardware safety precedence (defrost / holiday restore user baseline, never 0.0)
        if is_defrost or is_holiday:
            self.price_optimizer_offset = 0.0
            self.optimizer_state = "SAFETY_DEFROST" if is_defrost else "HOLIDAY"
            self.base_autotuner_offset, self.effective_offset = clamp_effective_offset(
                self.base_autotuner_offset, 0.0
            )
            if self.control_mode == "active" and self.has_written_active and self.baseline_offset is not None:
                return self.baseline_offset
            return None

        # 4. Clean-hour filter for RFC-002 Autotuner (sampled per hour)
        day_str = now.strftime("%Y-%m-%d")
        hour_key = now.strftime("%Y-%m-%d-%H")
        if self._last_autotuner_date is None and now.hour >= 3:
            self._last_autotuner_date = day_str

        if outside_temp_c is not None:
            self._outside_window.append(outside_temp_c)
            if len(self._outside_window) > 12:
                self._outside_window = self._outside_window[-12:]
            self._last_outside_spread_c = round(
                max(self._outside_window) - min(self._outside_window), 2
            )

        is_clean = (
            not is_defrost
            and not is_dhw
            and not is_holiday
            and self.price_optimizer_offset == 0.0
            and (solar_w_m2 is None or solar_w_m2 < CLEAN_HOUR_MAX_SOLAR_W_M2)
            and self._last_outside_spread_c < CLEAN_HOUR_MAX_OUTSIDE_SPREAD_C
            and room_temp_c is not None
            and room_setpoint_c is not None
        )
        if is_clean and self._last_clean_hour_key != hour_key:
            self._last_clean_hour_key = hour_key
            self.clean_hours_today += 1
            self._room_errors_today.append(room_temp_c - room_setpoint_c)

        # 5. Daily Autotuner evaluation (max 1x per 24h at/after 03:00)
        if now.hour >= 3 and self._last_autotuner_date != day_str:
            self._last_autotuner_date = day_str
            if self.clean_hours_today >= AUTOTUNER_MIN_CLEAN_HOURS and self._room_errors_today:
                avg_err = sum(self._room_errors_today) / len(self._room_errors_today)
                ei = energy_integral if energy_integral is not None else 0.0
                if avg_err > 0.3 or is_short_cycling or ei > 60.0:
                    self.base_autotuner_offset -= AUTOTUNER_STEP_C
                    self.autotuner_status = "tuned_down"
                elif avg_err < -0.3 and ei < -60.0:
                    self.base_autotuner_offset += AUTOTUNER_STEP_C
                    self.autotuner_status = "tuned_up"
                else:
                    self.autotuner_status = "stable"
            else:
                self.autotuner_status = "insufficient_clean_hours"
            self.clean_hours_today = 0
            self._room_errors_today.clear()

        # 6. PV surplus priority preview (anti-hunting lockout respected)
        can_switch_pv = (
            self._last_ev_dhw_switch is None
            or (now - self._last_ev_dhw_switch) >= timedelta(seconds=EV_DHW_LOCKOUT_SECONDS)
        )
        if self.pv_surplus_w >= 1800.0 and can_switch_pv:
            if self.pv_priority == "ev_first" and self.pv_surplus_w >= self.ev_min_surplus_w:
                self.optimizer_state = "SHADOW_EV_SURPLUS" if self.control_mode == "shadow" else "EV_SURPLUS"
            else:
                self.optimizer_state = "SHADOW_DHW_PV" if self.control_mode == "shadow" else "DHW_PV"
        elif pv_val == 0.0 and self.pv_surplus_w == 0.0:
            self.optimizer_state = "SHADOW_IDLE" if self.control_mode == "shadow" else "NOMINAL"

        # 7. Central Write Layer clamp (relative to captured user baseline)
        self.base_autotuner_offset, self.effective_offset = clamp_effective_offset(
            self.base_autotuner_offset,
            self.price_optimizer_offset,
        )
        if self.control_mode != "active":
            return None

        baseline = self._capture_baseline(
            now=now,
            current_device_offset=current_device_offset,
            entity_id=device_offset_entity_id,
        )
        if baseline is None:
            self.optimizer_state = "ACTIVE_WAIT_BASELINE"
            return None

        target = round(baseline + self.effective_offset, 2)
        if not self.has_written_active and target == baseline:
            return None
        return target

    def curve_target_for(self, t_outside: float | None) -> float | None:
        """Return the 2-point curve target (°C) at t_outside."""
        return compute_heating_curve_target(
            t_outside,
            t1_out=self.curve_t1_out,
            t1_sup=self.curve_t1_sup,
            t2_out=self.curve_t2_out,
            t2_sup=self.curve_t2_sup,
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize controller state for Store persistence."""
        return {
            "base_autotuner_offset": self.base_autotuner_offset,
            "price_optimizer_offset": self.price_optimizer_offset,
            "effective_offset": self.effective_offset,
            "optimizer_state": self.optimizer_state,
            "autotuner_status": self.autotuner_status,
            "clean_hours_today": self.clean_hours_today,
            "last_clean_hour_key": self._last_clean_hour_key,
            "last_autotuner_date": self._last_autotuner_date,
            "baseline_offset": self.baseline_offset,
            "has_written_active": self.has_written_active,
            "written_entity_id": self.written_entity_id,
            "last_written_device_offset": self.last_written_device_offset,
            "last_restored_baseline": self._last_restored_baseline,
            "last_restored_entity_id": self._last_restored_entity_id,
            "last_restored_ts": self._last_restored_ts,
        }

    def load_dict(self, data: dict[str, Any]) -> None:
        """Restore persisted controller state."""
        if not data:
            return
        self.base_autotuner_offset = float(data.get("base_autotuner_offset", 0.0))
        self.price_optimizer_offset = float(data.get("price_optimizer_offset", 0.0))
        self.base_autotuner_offset, self.effective_offset = clamp_effective_offset(
            self.base_autotuner_offset,
            self.price_optimizer_offset,
        )
        self.optimizer_state = str(data.get("optimizer_state", "SHADOW_IDLE"))
        self.autotuner_status = str(data.get("autotuner_status", "collecting"))
        self.clean_hours_today = int(data.get("clean_hours_today", 0))
        self._last_clean_hour_key = data.get("last_clean_hour_key")
        self._last_autotuner_date = data.get("last_autotuner_date")
        b_off = data.get("baseline_offset")
        self.baseline_offset = float(b_off) if b_off is not None else None
        self.has_written_active = bool(data.get("has_written_active", False))
        self.written_entity_id = data.get("written_entity_id")
        lw = data.get("last_written_device_offset")
        self.last_written_device_offset = float(lw) if lw is not None else None
        rb = data.get("last_restored_baseline")
        self._last_restored_baseline = float(rb) if rb is not None else None
        self._last_restored_entity_id = data.get("last_restored_entity_id")
        rts = data.get("last_restored_ts")
        self._last_restored_ts = float(rts) if rts is not None else None
