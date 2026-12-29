"""COP Monitor v3 integration setup, WebSocket API, Store, and coordinator."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import logging
from pathlib import Path
from typing import Any, Callable

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import (
    Event,
    HomeAssistant,
    ServiceCall,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import (
    config_validation as cv,
    device_registry as dr,
    entity_registry as er,
)
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .calculator import (
    CopCalculator,
    compute_thermal_power_w,
    normalize_flow_l_min,
    normalize_power_w,
    safe_float,
)
from .controller import SmartControlController
from .const import (
    ATTR_BUH_POWER_W,
    ATTR_DAYS,
    ATTR_DEVICE_ID,
    ATTR_DURATION_SECONDS,
    ATTR_ENTRY_ID,
    ATTR_FLOW_L_MIN,
    ATTR_IMPORT_STATISTICS,
    ATTR_MODE,
    ATTR_POWER_W,
    ATTR_RETURN_TEMP_C,
    ATTR_SUPPLY_TEMP_C,
    ATTR_THERMAL_POWER_W,
    CARD_VERSION,
    CONF_AUX_PUMP_POWER_ENTITY,
    CONF_BUH_POWER_ENTITY,
    CONF_CONTROL_MODE,
    CONF_CURVE_T1_OUT,
    CONF_CURVE_T1_SUP,
    CONF_CURVE_T2_OUT,
    CONF_CURVE_T2_SUP,
    CONF_DAIKIN_OFFSET_ENTITY,
    CONF_DEFROST_ENTITY,
    CONF_EV_MIN_SURPLUS_W,
    CONF_EV_PHASE_MODE,
    CONF_EV_POWER_ENTITY,
    CONF_EV_STATUS_ENTITY,
    CONF_FLOW_ENTITY,
    CONF_FLUID_HEAT_CAPACITY,
    CONF_GAS_PRICE_PER_M3,
    CONF_GRID_EXPORT_ENTITY,
    CONF_GRID_POWER_ENTITY,
    CONF_HOLIDAY_ENTITY,
    CONF_MAX_COP,
    CONF_MAX_DT_SECONDS,
    CONF_MIN_POWER_W,
    CONF_MODE_ENTITY,
    CONF_NAME,
    CONF_OUTSIDE_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_PRICE_ENTITY,
    CONF_PV_POWER_ENTITY,
    CONF_PV_PRIORITY,
    CONF_REFERENCE_MODEL,
    CONF_RETURN_TEMP_ENTITY,
    CONF_ROOM_SETPOINT_ENTITY,
    CONF_ROOM_TEMP_ENTITY,
    CONF_SILENT_MODE_ENTITY,
    CONF_SOLAR_RADIATION_ENTITY,
    CONF_SUPPLY_SETPOINT_ENTITY,
    CONF_SUPPLY_TEMP_ENTITY,
    CONF_THERMAL_POWER_ENTITY,
    CONF_WATER_TEMP_COMPENSATION,
    CONF_WEATHER_ENTITY,
    DEFAULT_FLUID_HEAT_CAPACITY,
    DEFAULT_GAS_PRICE_PER_M3,
    DEFAULT_MAX_COP,
    DEFAULT_MAX_DT_SECONDS,
    DEFAULT_MIN_POWER_W,
    DEFAULT_NAME,
    DEFAULT_REFERENCE_MODEL,
    DEFAULT_WATER_TEMP_COMPENSATION,
    DOMAIN,
    MIN_VALID_COP,
    PLATFORMS,
    SERVICE_BACKFILL_HISTORY,
    SERVICE_EXPORT_REPORT,
    SERVICE_SIMULATE_SAMPLE,
)

_LOGGER = logging.getLogger(__name__)

SIMULATE_SAMPLE_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTRY_ID): cv.string,
        vol.Optional(ATTR_DEVICE_ID): cv.string,
        vol.Required(ATTR_POWER_W): vol.All(vol.Coerce(float), vol.Range(min=0, max=25000)),
        vol.Optional(ATTR_BUH_POWER_W, default=0.0): vol.All(
            vol.Coerce(float), vol.Range(min=0, max=15000)
        ),
        vol.Optional(ATTR_THERMAL_POWER_W): vol.All(
            vol.Coerce(float), vol.Range(min=0, max=50000)
        ),
        vol.Optional(ATTR_FLOW_L_MIN): vol.All(
            vol.Coerce(float), vol.Range(min=0, max=100)
        ),
        vol.Optional(ATTR_SUPPLY_TEMP_C): vol.All(
            vol.Coerce(float), vol.Range(min=-10, max=85)
        ),
        vol.Optional(ATTR_RETURN_TEMP_C): vol.All(
            vol.Coerce(float), vol.Range(min=-10, max=85)
        ),
        vol.Optional(ATTR_DURATION_SECONDS, default=300): vol.All(
            vol.Coerce(int), vol.Range(min=10, max=3600)
        ),
        vol.Optional(ATTR_MODE): cv.string,
    }
)

BACKFILL_HISTORY_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTRY_ID): cv.string,
        vol.Optional(ATTR_DEVICE_ID): cv.string,
        vol.Optional(ATTR_DAYS, default=730): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=3650)
        ),
        vol.Optional(ATTR_IMPORT_STATISTICS, default=True): cv.boolean,
        vol.Optional("fallback_power_entity"): cv.entity_id,
        vol.Optional("room_temp_entity"): cv.entity_id,
    }
)

EXPORT_REPORT_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTRY_ID): cv.string,
        vol.Optional(ATTR_DEVICE_ID): cv.string,
        vol.Optional("format", default="markdown"): vol.In(["markdown", "csv"]),
    }
)


class CopMonitorCoordinator:
    """Event-driven coordinator for a single heat pump COP Monitor entry."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the coordinator, Store, and calculator."""
        self.hass = hass
        self.entry = entry
        cfg = {**entry.data, **entry.options}

        self.name: str = (cfg.get(CONF_NAME) or DEFAULT_NAME).strip()
        self.power_entity: str = cfg[CONF_POWER_ENTITY]
        self.buh_power_entity: str | None = cfg.get(CONF_BUH_POWER_ENTITY) or None
        self.aux_pump_power_entity: str | None = cfg.get(CONF_AUX_PUMP_POWER_ENTITY) or None
        self.thermal_power_entity: str | None = cfg.get(CONF_THERMAL_POWER_ENTITY) or None
        self.flow_entity: str | None = cfg.get(CONF_FLOW_ENTITY) or None
        self.supply_temp_entity: str | None = cfg.get(CONF_SUPPLY_TEMP_ENTITY) or None
        self.supply_setpoint_entity: str | None = cfg.get(CONF_SUPPLY_SETPOINT_ENTITY) or None
        self.return_temp_entity: str | None = cfg.get(CONF_RETURN_TEMP_ENTITY) or None
        self.room_temp_entity: str | None = cfg.get(CONF_ROOM_TEMP_ENTITY) or None
        self.room_setpoint_entity: str | None = cfg.get(CONF_ROOM_SETPOINT_ENTITY) or None
        self.mode_entity: str | None = cfg.get(CONF_MODE_ENTITY) or None
        self.defrost_entity: str | None = cfg.get(CONF_DEFROST_ENTITY) or None
        self.silent_mode_entity: str | None = cfg.get(CONF_SILENT_MODE_ENTITY) or None
        self.outside_temp_entity: str | None = cfg.get(CONF_OUTSIDE_TEMP_ENTITY) or None
        self.price_entity: str | None = cfg.get(CONF_PRICE_ENTITY) or None
        self.daikin_offset_entity: str | None = cfg.get(CONF_DAIKIN_OFFSET_ENTITY) or None
        self.solar_radiation_entity: str | None = cfg.get(CONF_SOLAR_RADIATION_ENTITY) or None
        self.grid_power_entity: str | None = cfg.get(CONF_GRID_POWER_ENTITY) or None
        self.grid_export_entity: str | None = cfg.get(CONF_GRID_EXPORT_ENTITY) or None
        self.pv_power_entity: str | None = cfg.get(CONF_PV_POWER_ENTITY) or None
        self.ev_power_entity: str | None = cfg.get(CONF_EV_POWER_ENTITY) or None
        self.ev_status_entity: str | None = cfg.get(CONF_EV_STATUS_ENTITY) or None
        self.weather_entity: str | None = cfg.get(CONF_WEATHER_ENTITY) or None
        self.holiday_entity: str | None = cfg.get(CONF_HOLIDAY_ENTITY) or None

        self.controller = SmartControlController()
        self.controller.update_config(cfg)
        self._last_written_offset: float | None = None

        self.calculator = CopCalculator(
            min_power_w=float(cfg.get(CONF_MIN_POWER_W, DEFAULT_MIN_POWER_W)),
            max_cop=float(cfg.get(CONF_MAX_COP, DEFAULT_MAX_COP)),
            fluid_heat_capacity=float(
                cfg.get(CONF_FLUID_HEAT_CAPACITY, DEFAULT_FLUID_HEAT_CAPACITY)
            ),
            water_temp_compensation=bool(
                cfg.get(CONF_WATER_TEMP_COMPENSATION, DEFAULT_WATER_TEMP_COMPENSATION)
            ),
            max_dt_seconds=int(cfg.get(CONF_MAX_DT_SECONDS, DEFAULT_MAX_DT_SECONDS)),
            gas_price_per_m3=float(
                cfg.get(CONF_GAS_PRICE_PER_M3, DEFAULT_GAS_PRICE_PER_M3)
            ),
            reference_model=str(cfg.get(CONF_REFERENCE_MODEL, DEFAULT_REFERENCE_MODEL)),
        )

        self._store: Store[dict[str, Any]] = Store(
            hass, 1, f"{DOMAIN}_{entry.entry_id}"
        )
        self._listeners: list[Callable[[], None]] = []
        self._unsub_state_listener: Callable[[], None] | None = None
        self._unsub_midnight_listener: Callable[[], None] | None = None
        self._unsub_save_listener: Callable[[], None] | None = None

    @property
    def device_info(self) -> DeviceInfo:
        """Return device metadata for this heat pump unit."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.entry.entry_id)},
            name=self.name,
            manufacturer="COP Monitor",
            model="Warmtepomp COP & SCOP",
        )

    @callback
    def add_listener(self, update_callback: Callable[[], None]) -> Callable[[], None]:
        """Register an entity callback and return an unsubscribe function."""
        self._listeners.append(update_callback)

        @callback
        def _remove() -> None:
            if update_callback in self._listeners:
                self._listeners.remove(update_callback)

        return _remove

    @callback
    def _notify_listeners(self) -> None:
        """Notify all entities of updated values."""
        for listener in list(self._listeners):
            listener()

    def _read_power(self, entity_id: str | None) -> float | None:
        if not entity_id:
            return None
        st = self.hass.states.get(entity_id)
        if st is None:
            return None
        return normalize_power_w(st.state, st.attributes.get("unit_of_measurement"))

    def _read_flow(self, entity_id: str | None) -> float | None:
        if not entity_id:
            return None
        st = self.hass.states.get(entity_id)
        if st is None:
            return None
        return normalize_flow_l_min(
            st.state, st.attributes.get("unit_of_measurement")
        )

    def _read_float(self, entity_id: str | None) -> float | None:
        if not entity_id:
            return None
        st = self.hass.states.get(entity_id)
        if st is None:
            return None
        return safe_float(st.state)

    def _read_str(self, entity_id: str | None) -> str | None:
        if not entity_id:
            return None
        st = self.hass.states.get(entity_id)
        if st is None or st.state in ("unknown", "unavailable", ""):
            return None
        return st.state

    def _read_bool(self, entity_id: str | None) -> bool:
        if not entity_id:
            return False
        st = self.hass.states.get(entity_id)
        if st is None or st.state in ("unknown", "unavailable", ""):
            return False
        return st.state.strip().lower() in ("on", "true", "1", "yes", "aan")

    def _tracked_entities(self) -> list[str]:
        """Return all non-empty configured entity IDs to watch."""
        candidates = [
            self.power_entity,
            self.buh_power_entity,
            self.aux_pump_power_entity,
            self.thermal_power_entity,
            self.flow_entity,
            self.supply_temp_entity,
            self.supply_setpoint_entity,
            self.return_temp_entity,
            self.room_temp_entity,
            self.room_setpoint_entity,
            self.mode_entity,
            self.defrost_entity,
            self.silent_mode_entity,
            self.outside_temp_entity,
            self.price_entity,
            self.solar_radiation_entity,
            self.grid_power_entity,
            self.grid_export_entity,
            self.pv_power_entity,
            self.ev_power_entity,
            self.ev_status_entity,
            self.holiday_entity,
            self.daikin_offset_entity,
        ]
        return [eid for eid in candidates if eid]

    def _clamp_to_number_entity_bounds(self, entity_id: str, value: float) -> float:
        """Clamp target value to the target number entity's min/max bounds if available."""
        st = self.hass.states.get(entity_id)
        if st is None:
            return value
        min_v = safe_float(st.attributes.get("min"))
        max_v = safe_float(st.attributes.get("max"))
        if min_v is not None and value < min_v:
            value = min_v
        if max_v is not None and value > max_v:
            value = max_v
        return round(value, 2)

    async def _async_write_daikin_offset(self, target_offset: float) -> None:
        """Central Write Layer: only this coordinator writes to the Daikin offset entity."""
        if not self.daikin_offset_entity:
            return
        clamped = self._clamp_to_number_entity_bounds(self.daikin_offset_entity, target_offset)
        if self._last_written_offset == clamped:
            return
        current = self._read_float(self.daikin_offset_entity)
        if current is not None and round(current, 2) == clamped and self.controller.has_written_active:
            self._last_written_offset = clamped
            return
        try:
            await self.hass.services.async_call(
                "number",
                "set_value",
                {"entity_id": self.daikin_offset_entity, "value": clamped},
                blocking=True,
            )
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Failed to write Daikin offset %s: %s", clamped, err)
            return
        self._last_written_offset = clamped
        self.controller.record_active_write(self.daikin_offset_entity, clamped)
        await self._store.async_save(self._export_store())

    async def async_restore_baseline(self) -> bool:
        """Restore the stored user baseline offset if Active Control previously modified it."""
        if not self.controller.has_written_active or self.controller.baseline_offset is None:
            return False
        entity_id = self.controller.written_entity_id or self.daikin_offset_entity
        if not entity_id:
            return False
        baseline = self._clamp_to_number_entity_bounds(entity_id, self.controller.baseline_offset)
        try:
            await self.hass.services.async_call(
                "number",
                "set_value",
                {"entity_id": entity_id, "value": baseline},
                blocking=True,
            )
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Failed to restore Daikin baseline offset %s on %s: %s", baseline, entity_id, err)
            return False
        self._last_written_offset = None
        self.controller.mark_baseline_restored(dt_util.now())
        await self._store.async_save(self._export_store())
        return True

    @callback
    def _process_current_states(self, now: datetime) -> None:
        """Read all configured entities and feed a real sample to the calculator."""
        outside_c = self._read_float(self.outside_temp_entity)
        room_c = self._read_float(self.room_temp_entity)
        room_set_c = self._read_float(self.room_setpoint_entity)
        price_val = self._read_float(self.price_entity)
        defrost_on = self._read_bool(self.defrost_entity)
        mode_str = self._read_str(self.mode_entity)

        self.calculator.process_sample(
            now=now,
            power_w=self._read_power(self.power_entity),
            buh_power_w=self._read_power(self.buh_power_entity) or 0.0,
            aux_pump_power_w=self._read_power(self.aux_pump_power_entity) or 0.0,
            thermal_power_w=self._read_power(self.thermal_power_entity),
            flow_l_min=self._read_flow(self.flow_entity),
            supply_temp_c=self._read_float(self.supply_temp_entity),
            supply_setpoint_c=self._read_float(self.supply_setpoint_entity),
            return_temp_c=self._read_float(self.return_temp_entity),
            room_temp_c=room_c,
            room_setpoint_c=room_set_c,
            mode=mode_str,
            defrost_active=defrost_on,
            silent_active=self._read_bool(self.silent_mode_entity),
            outside_temp_c=outside_c,
            price_eur_kwh=price_val,
            simulated=False,
        )

        is_dhw = bool(mode_str and any(k in mode_str.lower() for k in ("dhw", "water", "boiler")))
        current_dev_offset = self._read_float(self.daikin_offset_entity)
        target_offset = self.controller.evaluate_step(
            now=now,
            outside_temp_c=outside_c,
            room_temp_c=room_c,
            room_setpoint_c=room_set_c,
            solar_w_m2=self._read_float(self.solar_radiation_entity),
            grid_export_w=self._read_power(self.grid_export_entity),
            pv_power_w=self._read_power(self.pv_power_entity),
            elec_price=price_val,
            cop_hat=self.calculator.live_cop or self.calculator.spec_reference_cop,
            energy_integral=self.calculator.energy_integral_deg_min,
            is_defrost=defrost_on,
            is_dhw=is_dhw,
            is_holiday=self._read_bool(self.holiday_entity),
            is_short_cycling=self.calculator.is_short_cycling,
            current_device_offset=current_dev_offset,
            device_offset_entity_id=self.daikin_offset_entity,
        )
        if target_offset is not None and self.daikin_offset_entity:
            self.hass.async_create_task(self._async_write_daikin_offset(target_offset))
        self._notify_listeners()

    def _export_store(self) -> dict[str, Any]:
        data = self.calculator.export_store_data()
        data["smart_controller"] = self.controller.to_dict()
        return data

    async def async_start(self) -> None:
        """Load Store data, perform initial state read, and subscribe to listeners."""
        stored = await self._store.async_load()
        self.calculator.load_store_data(stored)
        if stored and isinstance(stored, dict):
            self.controller.load_dict(stored.get("smart_controller", {}))

        # If we switched back to Shadow Mode (or changed target entity) with an active write
        # still pending restoration, restore the exact user baseline before proceeding.
        if self.controller.has_written_active and (
            self.controller.control_mode != "active"
            or (
                self.controller.written_entity_id is not None
                and self.controller.written_entity_id != self.daikin_offset_entity
            )
        ):
            await self.async_restore_baseline()

        self._process_current_states(dt_util.now())
        tracked = self._tracked_entities()
        if tracked:
            self._unsub_state_listener = async_track_state_change_event(
                self.hass, tracked, self._async_on_state_change
            )
        self._unsub_midnight_listener = async_track_time_change(
            self.hass, self._async_on_midnight, hour=0, minute=0, second=0
        )
        self._unsub_save_listener = async_track_time_interval(
            self.hass, self._async_periodic_save, timedelta(minutes=5)
        )

    async def async_stop(self, *, restore_baseline: bool = False) -> None:
        """Persist Store data and unsubscribe all listeners."""
        if self._unsub_state_listener is not None:
            self._unsub_state_listener()
            self._unsub_state_listener = None
        if self._unsub_midnight_listener is not None:
            self._unsub_midnight_listener()
            self._unsub_midnight_listener = None
        if self._unsub_save_listener is not None:
            self._unsub_save_listener()
            self._unsub_save_listener = None
        if restore_baseline:
            await self.async_restore_baseline()
        await self._store.async_save(self._export_store())

    async def _async_periodic_save(self, now: datetime) -> None:
        """Periodically persist season & curve data."""
        await self._store.async_save(self._export_store())

    @callback
    def _async_on_state_change(self, event: Event) -> None:
        """Handle any tracked entity state change."""
        try:
            self._process_current_states(dt_util.now())
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Fout bij verwerken COP-meting: %s", err)

    @callback
    def _async_on_midnight(self, now: datetime) -> None:
        """Trigger exact 00:00 local-time rollover even when the heat pump is idle."""
        local_now = dt_util.as_local(now)
        if self.calculator.rollover_if_needed(local_now):
            self._notify_listeners()

    async def async_simulate_sample(
        self,
        *,
        power_w: float,
        buh_power_w: float = 0.0,
        thermal_power_w: float | None = None,
        flow_l_min: float | None = None,
        supply_temp_c: float | None = None,
        return_temp_c: float | None = None,
        duration_seconds: int = 300,
        mode: str | None = None,
    ) -> dict[str, Any]:
        """Run a dry-run simulation sample on an isolated temporary calculator."""
        if thermal_power_w is None and not (
            flow_l_min is not None
            and supply_temp_c is not None
            and return_temp_c is not None
        ):
            raise ServiceValidationError(
                "Geef thermal_power_w op, of geef flow_l_min, supply_temp_c en return_temp_c op."
            )

        sim_calc = CopCalculator(
            min_power_w=self.calculator.min_power_w,
            max_cop=self.calculator.max_cop,
            fluid_heat_capacity=self.calculator.fluid_heat_capacity,
            water_temp_compensation=self.calculator.water_temp_compensation,
            max_dt_seconds=max(self.calculator.max_dt_seconds, duration_seconds),
            gas_price_per_m3=self.calculator.gas_price_per_m3,
            reference_model=self.calculator.reference_model,
        )
        now = dt_util.now()
        t_start = now - timedelta(seconds=duration_seconds)
        sup_set = self._read_float(self.supply_setpoint_entity)
        room_t = self._read_float(self.room_temp_entity)
        room_set = self._read_float(self.room_setpoint_entity)
        out_t = self._read_float(self.outside_temp_entity)
        price = self._read_float(self.price_entity)

        for ts in (t_start, now):
            sim_calc.process_sample(
                now=ts,
                power_w=power_w,
                buh_power_w=buh_power_w,
                thermal_power_w=thermal_power_w,
                flow_l_min=flow_l_min,
                supply_temp_c=supply_temp_c,
                supply_setpoint_c=sup_set,
                return_temp_c=return_temp_c,
                room_temp_c=room_t,
                room_setpoint_c=room_set,
                mode=mode,
                outside_temp_c=out_t,
                price_eur_kwh=price,
                override_dt_seconds=float(duration_seconds) if ts == now else None,
                simulated=True,
            )

        return {
            "simulated": True,
            "power_w": power_w,
            "buh_power_w": buh_power_w,
            "thermal_power_w": sim_calc.last_thermal_w,
            "delta_t_c": sim_calc.last_delta_t,
            "live_cop": sim_calc.live_cop,
            "elec_kwh": round(sim_calc.daily_elec_kwh, 4),
            "thermal_kwh": round(sim_calc.daily_thermal_kwh, 4),
            "duration_seconds": duration_seconds,
            "mode": sim_calc.last_mode,
        }

    async def async_reset_daily(self) -> None:
        """Reset daily counters."""
        self.calculator.reset_daily()
        self._notify_listeners()

    async def async_reset_all(self) -> None:
        """Reset all SCOP and energy counters."""
        self.calculator.reset_all()
        self._notify_listeners()

    async def async_backfill_history(
        self,
        days: int = 730,
        import_statistics: bool = True,
        fallback_power_entity: str | None = None,
        room_temp_entity: str | None = None,
    ) -> dict[str, Any]:
        """Backfill season bins, SCOP, heat loss, and long-term statistics from recorder."""
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.models import (
            StatisticData,
            StatisticMeanType,
            StatisticMetaData,
        )
        from homeassistant.components.recorder.statistics import (
            async_import_statistics,
            statistics_during_period,
        )

        end_dt = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
        start_dt = end_dt - timedelta(days=days)

        eff_room_entity = room_temp_entity or self.room_temp_entity

        stat_ids = [
            eid
            for eid in (
                self.power_entity,
                fallback_power_entity,
                self.buh_power_entity,
                self.aux_pump_power_entity,
                self.thermal_power_entity,
                self.flow_entity,
                self.supply_temp_entity,
                self.return_temp_entity,
                self.outside_temp_entity,
                eff_room_entity,
            )
            if eid
        ]

        recorder = get_instance(self.hass)
        by_ts: dict[float, dict[str, float]] = {}
        chunk_start = start_dt
        while chunk_start < end_dt:
            chunk_end = min(end_dt, chunk_start + timedelta(days=7))
            chunk_stats = await recorder.async_add_executor_job(
                statistics_during_period,
                self.hass,
                chunk_start,
                chunk_end,
                set(stat_ids),
                "hour",
                None,
                {"mean", "state"},
            )
            for eid, rows in chunk_stats.items():
                for row in rows:
                    ts = float(row["start"])
                    val = row.get("mean")
                    if val is None:
                        val = row.get("state")
                    if val is not None:
                        by_ts.setdefault(ts, {})[eid] = float(val)
            chunk_start = chunk_end

        def _get_unit(eid: str | None) -> str | None:
            if not eid:
                return None
            st = self.hass.states.get(eid)
            return st.attributes.get("unit_of_measurement") if st else None

        p_unit = _get_unit(self.power_entity)
        fp_unit = _get_unit(fallback_power_entity)
        b_unit = _get_unit(self.buh_power_entity)
        a_unit = _get_unit(self.aux_pump_power_entity)
        th_unit = _get_unit(self.thermal_power_entity)
        fl_unit = _get_unit(self.flow_entity)

        calc = self.calculator
        temp_calc = CopCalculator(
            min_power_w=calc.min_power_w,
            max_cop=calc.max_cop,
            fluid_heat_capacity=calc.fluid_heat_capacity,
            water_temp_compensation=calc.water_temp_compensation,
            max_dt_seconds=calc.max_dt_seconds,
            gas_price_per_m3=calc.gas_price_per_m3,
            reference_model=calc.reference_model,
        )

        now_local = dt_util.now()
        season_year = now_local.year if now_local.month >= 10 else now_local.year - 1
        season_start_utc = dt_util.as_utc(
            datetime(season_year, 10, 1, 0, 0, 0, tzinfo=now_local.tzinfo)
        )
        hours_processed = 0
        skip_no_power = 0
        skip_low_power = 0
        skip_no_thermal = 0
        skip_cop_range = 0
        cum_elec_kwh = 0.0
        cum_thermal_kwh = 0.0
        season_elec_kwh = 0.0
        season_thermal_kwh = 0.0
        season_hours = 0
        cop_by_ts: dict[float, float] = {}
        elec_kwh_by_ts: dict[float, float] = {}
        thermal_kwh_by_ts: dict[float, float] = {}

        for ts in sorted(by_ts):
            row = by_ts[ts]
            p_raw = row.get(self.power_entity)
            used_p_unit = p_unit
            if p_raw is None and fallback_power_entity:
                p_raw = row.get(fallback_power_entity)
                used_p_unit = fp_unit
            if p_raw is None:
                skip_no_power += 1
                continue
            h2_w = max(0.0, normalize_power_w(p_raw, used_p_unit) or 0.0)
            buh_w = max(
                0.0,
                normalize_power_w(row.get(self.buh_power_entity), b_unit) or 0.0,
            )
            aux_w = max(
                0.0,
                normalize_power_w(row.get(self.aux_pump_power_entity), a_unit) or 0.0,
            )
            total_elec_w = h2_w + buh_w + aux_w
            if total_elec_w < calc.min_power_w:
                skip_low_power += 1
                continue

            th_raw = (
                normalize_power_w(row.get(self.thermal_power_entity), th_unit)
                if self.thermal_power_entity
                else None
            )
            if th_raw is not None and th_raw <= 0:
                th_raw = None
            flow_l = (
                normalize_flow_l_min(row.get(self.flow_entity), fl_unit)
                if self.flow_entity
                else None
            )
            sup_c = row.get(self.supply_temp_entity) if self.supply_temp_entity else None
            ret_c = row.get(self.return_temp_entity) if self.return_temp_entity else None
            out_c = row.get(self.outside_temp_entity) if self.outside_temp_entity else None
            room_c = row.get(eff_room_entity) if eff_room_entity else None

            raw_th_w, _, _ = compute_thermal_power_w(
                thermal_power_w=th_raw,
                flow_l_min=flow_l,
                supply_temp_c=sup_c,
                return_temp_c=ret_c,
                fluid_heat_capacity=calc.fluid_heat_capacity,
                water_temp_compensation=calc.water_temp_compensation,
            )
            if raw_th_w is None or raw_th_w <= 0:
                skip_no_thermal += 1
                continue

            cop = raw_th_w / total_elec_w
            if not (MIN_VALID_COP <= cop <= calc.max_cop):
                skip_cop_range += 1
                continue

            hours_processed += 1
            e_kwh = total_elec_w / 1000.0
            th_kwh = raw_th_w / 1000.0
            cum_elec_kwh += e_kwh
            cum_thermal_kwh += th_kwh
            dt_utc = dt_util.utc_from_timestamp(ts)

            if dt_utc >= season_start_utc:
                season_hours += 1
                season_elec_kwh += e_kwh
                season_thermal_kwh += th_kwh
                if out_c is not None:
                    temp_calc._record_curve_point(
                        now=dt_utc,
                        outside_temp_c=out_c,
                        cop=round(cop, 2),
                        thermal_kw=th_kwh,
                        total_kw=e_kwh,
                        room_temp_c=room_c,
                        silent_active=False,
                    )
                    if room_c is not None and (room_c - out_c) >= 3.0:
                        temp_calc.season_heat_loss_num += raw_th_w * 3600.0
                        temp_calc.season_heat_loss_den += (room_c - out_c) * 3600.0

            cop_by_ts[ts] = round(cop, 2)
            elec_kwh_by_ts[ts] = e_kwh
            thermal_kwh_by_ts[ts] = th_kwh

        if hours_processed > 0:
            if temp_calc.temp_bins:
                calc.temp_bins = temp_calc.temp_bins
                calc.recent_samples = temp_calc.recent_samples
            if temp_calc.season_heat_loss_den > 0:
                calc.season_heat_loss_num = temp_calc.season_heat_loss_num
                calc.season_heat_loss_den = temp_calc.season_heat_loss_den
            calc.total_elec_kwh = cum_elec_kwh
            calc.total_h2_elec_kwh = cum_elec_kwh
            calc.total_thermal_kwh = cum_thermal_kwh
            if season_hours > 0:
                calc.season_heating_elec_kwh = season_elec_kwh
                calc.season_heating_thermal_kwh = season_thermal_kwh
                calc.season_active_seconds = season_hours * 3600.0
            await self._store.async_save(self._export_store())
            self._notify_listeners()

        if import_statistics and hours_processed > 0:
            ent_reg = er.async_get(self.hass)
            eid_live = ent_reg.async_get_entity_id(
                "sensor", DOMAIN, f"{self.entry.entry_id}_live_cop"
            )
            eid_elec = ent_reg.async_get_entity_id(
                "sensor", DOMAIN, f"{self.entry.entry_id}_daily_elec_kwh"
            )
            eid_therm = ent_reg.async_get_entity_id(
                "sensor", DOMAIN, f"{self.entry.entry_id}_daily_thermal_kwh"
            )

            target_ids = [eid for eid in (eid_live, eid_elec, eid_therm) if eid]
            existing_all: dict[str, list[dict[str, Any]]] = {}
            if target_ids:
                existing_all = await recorder.async_add_executor_job(
                    statistics_during_period,
                    self.hass,
                    datetime(1970, 1, 1, tzinfo=timezone.utc),
                    end_dt + timedelta(hours=1),
                    set(target_ids),
                    "hour",
                    None,
                    {"sum", "state", "mean"},
                )

            def _build_aligned_energy_stats(
                hourly_kwh: dict[float, float],
                existing_rows: list[dict[str, Any]],
            ) -> list[StatisticData]:
                if existing_rows:
                    first_row = min(existing_rows, key=lambda r: float(r["start"]))
                    first_ts = float(first_row["start"])
                    first_sum = float(first_row.get("sum") or 0.0)
                    prior_ts = sorted(k for k in hourly_kwh if k < first_ts)
                    if not prior_ts:
                        return []
                    total_prior = sum(hourly_kwh[k] for k in prior_ts)
                    running = first_sum - total_prior
                else:
                    prior_ts = sorted(hourly_kwh)
                    if not prior_ts:
                        return []
                    running = 0.0

                stats_out: list[StatisticData] = [
                    StatisticData(
                        start=dt_util.utc_from_timestamp(prior_ts[0] - 3600),
                        state=0.0,
                        sum=round(running, 3),
                    )
                ]
                for k in prior_ts:
                    kwh = hourly_kwh[k]
                    running += kwh
                    stats_out.append(
                        StatisticData(
                            start=dt_util.utc_from_timestamp(k),
                            state=round(kwh, 3),
                            sum=round(running, 3),
                        )
                    )
                if existing_rows and stats_out:
                    first_row = min(existing_rows, key=lambda r: float(r["start"]))
                    stats_out[-1]["sum"] = round(float(first_row.get("sum") or 0.0), 3)
                return stats_out

            if eid_live:
                existing_live = existing_all.get(eid_live, [])
                first_live_ts = (
                    min(float(r["start"]) for r in existing_live)
                    if existing_live
                    else None
                )
                cop_stats = [
                    StatisticData(start=dt_util.utc_from_timestamp(k), mean=cop_by_ts[k])
                    for k in sorted(cop_by_ts)
                    if first_live_ts is None or k < first_live_ts
                ]
                if cop_stats:
                    async_import_statistics(
                        self.hass,
                        StatisticMetaData(
                            has_sum=False,
                            mean_type=StatisticMeanType.ARITHMETIC,
                            name=None,
                            source="recorder",
                            statistic_id=eid_live,
                            unit_class=None,
                            unit_of_measurement=None,
                        ),
                        cop_stats,
                    )
            if eid_elec:
                elec_stats = _build_aligned_energy_stats(
                    elec_kwh_by_ts, existing_all.get(eid_elec, [])
                )
                if elec_stats:
                    async_import_statistics(
                        self.hass,
                        StatisticMetaData(
                            has_sum=True,
                            mean_type=StatisticMeanType.NONE,
                            name=None,
                            source="recorder",
                            statistic_id=eid_elec,
                            unit_class="energy",
                            unit_of_measurement="kWh",
                        ),
                        elec_stats,
                    )
            if eid_therm:
                thermal_stats = _build_aligned_energy_stats(
                    thermal_kwh_by_ts, existing_all.get(eid_therm, [])
                )
                if thermal_stats:
                    async_import_statistics(
                        self.hass,
                        StatisticMetaData(
                            has_sum=True,
                            mean_type=StatisticMeanType.NONE,
                            name=None,
                            source="recorder",
                            statistic_id=eid_therm,
                            unit_class="energy",
                            unit_of_measurement="kWh",
                        ),
                        thermal_stats,
                    )

        sorted_ts = sorted(by_ts)
        return {
            "total_timestamps": len(sorted_ts),
            "first_ts": dt_util.utc_from_timestamp(sorted_ts[0]).isoformat() if sorted_ts else None,
            "last_ts": dt_util.utc_from_timestamp(sorted_ts[-1]).isoformat() if sorted_ts else None,
            "hours_processed": hours_processed,
            "skip_no_power": skip_no_power,
            "skip_low_power": skip_low_power,
            "skip_no_thermal": skip_no_thermal,
            "skip_cop_range": skip_cop_range,
            "total_elec_kwh": round(cum_elec_kwh, 1),
            "total_thermal_kwh": round(cum_thermal_kwh, 1),
            "season_hours": season_hours,
            "heat_loss_w_per_k": calc.heat_loss_w_per_k,
        }


def _resolve_coordinator(
    hass: HomeAssistant, entry_id: str | None, device_id: str | None
) -> CopMonitorCoordinator:
    """Resolve target CopMonitorCoordinator by entry_id or device_id."""
    coordinators: dict[str, CopMonitorCoordinator] = {
        k: v for k, v in hass.data.get(DOMAIN, {}).items()
        if isinstance(v, CopMonitorCoordinator)
    }
    if entry_id:
        if entry_id not in coordinators:
            raise ServiceValidationError(f"Onbekend entry_id: {entry_id}")
        return coordinators[entry_id]

    if device_id:
        dev_reg = dr.async_get(hass)
        device = dev_reg.async_get(device_id)
        if device is None:
            raise ServiceValidationError(f"Onbekend device_id: {device_id}")
        for cfg_id in device.config_entries:
            if cfg_id in coordinators:
                return coordinators[cfg_id]
        raise ServiceValidationError(
            f"Apparaat {device_id} hoort niet bij COP Monitor."
        )

    if len(coordinators) == 1:
        return next(iter(coordinators.values()))

    raise ServiceValidationError(
        "Geef entry_id of device_id op als er meerdere warmtepompen zijn geconfigureerd."
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): "cop_monitor/get_curve_data",
        vol.Optional("entry_id"): cv.string,
    }
)
@callback
def _ws_get_curve_data(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return heating curve, bins, regression, and season data via WebSocket."""
    coordinators = {
        k: v for k, v in hass.data.get(DOMAIN, {}).items()
        if isinstance(v, CopMonitorCoordinator)
    }
    entry_id = msg.get("entry_id")
    coord = coordinators.get(entry_id) if entry_id else (
        next(iter(coordinators.values())) if coordinators else None
    )
    if coord is None:
        connection.send_error(msg["id"], "not_found", "Geen COP Monitor gevonden")
        return
    connection.send_result(msg["id"], coord.calculator.get_curve_payload())


@websocket_api.websocket_command(
    {
        vol.Required("type"): "cop_monitor/get_period_stats",
        vol.Optional("entry_id"): cv.string,
        vol.Optional("period", default="season"): vol.In(
            ["season", "30d", "month", "year", "custom"]
        ),
        vol.Optional("start_date"): cv.string,
        vol.Optional("end_date"): cv.string,
    }
)
@websocket_api.async_response
async def _ws_get_period_stats(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return energy, COP, degree-days and year-over-year comparison for a period."""
    from homeassistant.components.recorder import get_instance
    from homeassistant.components.recorder.statistics import statistics_during_period

    coordinators = {
        k: v for k, v in hass.data.get(DOMAIN, {}).items()
        if isinstance(v, CopMonitorCoordinator)
    }
    entry_id = msg.get("entry_id")
    coord = coordinators.get(entry_id) if entry_id else (
        next(iter(coordinators.values())) if coordinators else None
    )
    if coord is None:
        connection.send_error(msg["id"], "not_found", "Geen COP Monitor gevonden")
        return

    now_local = dt_util.now()
    today = now_local.date()
    period = msg.get("period", "season")

    if period == "month":
        start_d = today.replace(day=1)
        end_d = today
        label = "Deze maand"
    elif period == "30d":
        start_d = (now_local - timedelta(days=29)).date()
        end_d = today
        label = "Laatste 30 dagen"
    elif period == "year":
        start_d = today.replace(month=1, day=1)
        end_d = today
        label = f"Jaar {today.year}"
    elif period == "custom" and msg.get("start_date") and msg.get("end_date"):
        try:
            start_d = datetime.strptime(msg["start_date"], "%Y-%m-%d").date()
            end_d = datetime.strptime(msg["end_date"], "%Y-%m-%d").date()
            if end_d < start_d:
                start_d, end_d = end_d, start_d
            label = f"{start_d.strftime('%d-%m-%Y')} t/m {end_d.strftime('%d-%m-%Y')}"
        except ValueError:
            connection.send_error(msg["id"], "invalid_format", "Ongeldige datum")
            return
    else:
        s_year = today.year if today.month >= 10 else today.year - 1
        start_d = datetime(s_year, 10, 1).date()
        end_d = today
        label = f"Stookseizoen {s_year}/{s_year + 1}"

    def _shift_year(d: Any, delta: int) -> Any:
        try:
            return d.replace(year=d.year + delta)
        except ValueError:
            return d.replace(year=d.year + delta, day=28)

    prev_start_d = _shift_year(start_d, -1)
    prev_end_d = _shift_year(end_d, -1)

    ent_reg = er.async_get(hass)
    eid_elec = ent_reg.async_get_entity_id(
        "sensor", DOMAIN, f"{coord.entry.entry_id}_daily_elec_kwh"
    )
    eid_therm = ent_reg.async_get_entity_id(
        "sensor", DOMAIN, f"{coord.entry.entry_id}_daily_thermal_kwh"
    )
    eid_out = coord.outside_temp_entity

    stat_ids = {eid for eid in (eid_elec, eid_therm, eid_out) if eid}
    recorder = get_instance(hass)

    async def _query_range(sd: Any, ed: Any, rng_label: str) -> dict[str, Any]:
        s_utc = dt_util.as_utc(
            datetime(sd.year, sd.month, sd.day, 0, 0, 0, tzinfo=now_local.tzinfo)
        )
        e_utc = dt_util.as_utc(
            datetime(ed.year, ed.month, ed.day, 23, 59, 59, tzinfo=now_local.tzinfo)
        )
        if not stat_ids:
            return {"label": rng_label, "has_data": False}

        rows_by_id = await recorder.async_add_executor_job(
            statistics_during_period,
            hass,
            s_utc,
            e_utc,
            stat_ids,
            "day",
            None,
            {"change", "mean"},
        )
        elec_kwh = sum(
            max(0.0, float(r.get("change") or 0.0))
            for r in rows_by_id.get(eid_elec or "", [])
        )
        thermal_kwh = sum(
            max(0.0, float(r.get("change") or 0.0))
            for r in rows_by_id.get(eid_therm or "", [])
        )
        out_temps = [
            float(r["mean"])
            for r in rows_by_id.get(eid_out or "", [])
            if r.get("mean") is not None
        ]
        avg_out = round(sum(out_temps) / len(out_temps), 1) if out_temps else None
        hdd = round(sum(max(0.0, 18.0 - t) for t in out_temps), 1) if out_temps else None
        cop = round(thermal_kwh / elec_kwh, 2) if elec_kwh > 0 else None
        kwh_per_hdd = (
            round(elec_kwh / hdd, 3) if hdd is not None and hdd > 0 and elec_kwh > 0 else None
        )
        return {
            "label": rng_label,
            "start": sd.isoformat(),
            "end": ed.isoformat(),
            "has_data": (elec_kwh > 0 or thermal_kwh > 0),
            "elec_kwh": round(elec_kwh, 1),
            "thermal_kwh": round(thermal_kwh, 1),
            "cop": cop,
            "avg_outside_temp_c": avg_out,
            "hdd": hdd,
            "kwh_per_hdd": kwh_per_hdd,
            "days": len(rows_by_id.get(eid_elec or "", [])),
        }

    cur = await _query_range(start_d, end_d, label)
    prev = await _query_range(
        prev_start_d,
        prev_end_d,
        f"Vorig jaar ({prev_start_d.strftime('%d-%m-%Y')} t/m {prev_end_d.strftime('%d-%m-%Y')})",
    )

    def _pct(a: float | None, b: float | None) -> float | None:
        if a is None or b is None or b == 0:
            return None
        return round(((a - b) / b) * 100.0, 1)

    diff = {
        "elec_pct": _pct(cur.get("elec_kwh"), prev.get("elec_kwh")) if prev.get("has_data") else None,
        "thermal_pct": _pct(cur.get("thermal_kwh"), prev.get("thermal_kwh")) if prev.get("has_data") else None,
        "cop_diff": (
            round(cur["cop"] - prev["cop"], 2)
            if prev.get("has_data") and cur.get("cop") is not None and prev.get("cop") is not None
            else None
        ),
        "kwh_per_hdd_pct": _pct(cur.get("kwh_per_hdd"), prev.get("kwh_per_hdd"))
        if prev.get("has_data")
        else None,
    }
    connection.send_result(msg["id"], {"current": cur, "previous": prev, "diff": diff})


async def _async_register_card(hass: HomeAssistant) -> None:
    """Register all bundled Lovelace card JS files once with cache-busting."""
    if hass.data[DOMAIN].get("_card_registered"):
        return
    frontend_dir = Path(__file__).parent / "frontend"
    cards = [
        ("cop-monitor-card.js", "/cop_monitor/cop-monitor-card.js"),
        ("cop-monitor-flow-card.js", "/cop_monitor/cop-monitor-flow-card.js"),
        ("cop-monitor-banner-card.js", "/cop_monitor/cop-monitor-banner-card.js"),
        ("cop-monitor-curve-card.js", "/cop_monitor/cop-monitor-curve-card.js"),
    ]
    try:
        from homeassistant.components.frontend import add_extra_js_url
        from homeassistant.components.http import StaticPathConfig

        static_paths = []
        urls = []
        for fname, url in cards:
            fpath = frontend_dir / fname
            if fpath.exists():
                static_paths.append(StaticPathConfig(url, str(fpath), False))
                urls.append(url)
        if static_paths:
            await hass.http.async_register_static_paths(static_paths)
            for url in urls:
                add_extra_js_url(hass, f"{url}?v={CARD_VERSION}")
            hass.data[DOMAIN]["_card_registered"] = True
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug("Kon Lovelace-kaarten niet automatisch registreren: %s", err)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up COP Monitor from a config entry."""
    hass.data.setdefault(DOMAIN, {})
    await _async_register_card(hass)

    if not hass.data[DOMAIN].get("_ws_registered"):
        websocket_api.async_register_command(hass, _ws_get_curve_data)
        websocket_api.async_register_command(hass, _ws_get_period_stats)
        hass.data[DOMAIN]["_ws_registered"] = True

    coordinator = CopMonitorCoordinator(hass, entry)
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await coordinator.async_start()

    entry.async_on_unload(entry.add_update_listener(_async_reload_entry))

    if not hass.services.has_service(DOMAIN, SERVICE_SIMULATE_SAMPLE):

        async def _handle_simulate_sample(call: ServiceCall) -> dict[str, Any]:
            target = _resolve_coordinator(
                hass,
                call.data.get(ATTR_ENTRY_ID),
                call.data.get(ATTR_DEVICE_ID),
            )
            return await target.async_simulate_sample(
                power_w=call.data[ATTR_POWER_W],
                buh_power_w=call.data[ATTR_BUH_POWER_W],
                thermal_power_w=call.data.get(ATTR_THERMAL_POWER_W),
                flow_l_min=call.data.get(ATTR_FLOW_L_MIN),
                supply_temp_c=call.data.get(ATTR_SUPPLY_TEMP_C),
                return_temp_c=call.data.get(ATTR_RETURN_TEMP_C),
                duration_seconds=call.data[ATTR_DURATION_SECONDS],
                mode=call.data.get(ATTR_MODE),
            )

        hass.services.async_register(
            DOMAIN,
            SERVICE_SIMULATE_SAMPLE,
            _handle_simulate_sample,
            schema=SIMULATE_SAMPLE_SCHEMA,
            supports_response=SupportsResponse.OPTIONAL,
        )

    if not hass.services.has_service(DOMAIN, SERVICE_BACKFILL_HISTORY):

        async def _handle_backfill_history(call: ServiceCall) -> dict[str, Any]:
            target = _resolve_coordinator(
                hass,
                call.data.get(ATTR_ENTRY_ID),
                call.data.get(ATTR_DEVICE_ID),
            )
            return await target.async_backfill_history(
                days=call.data[ATTR_DAYS],
                import_statistics=call.data[ATTR_IMPORT_STATISTICS],
                fallback_power_entity=call.data.get("fallback_power_entity"),
                room_temp_entity=call.data.get("room_temp_entity"),
            )

        hass.services.async_register(
            DOMAIN,
            SERVICE_BACKFILL_HISTORY,
            _handle_backfill_history,
            schema=BACKFILL_HISTORY_SCHEMA,
            supports_response=SupportsResponse.OPTIONAL,
        )

    if not hass.services.has_service(DOMAIN, SERVICE_EXPORT_REPORT):

        async def _handle_export_report(call: ServiceCall) -> dict[str, Any]:
            target = _resolve_coordinator(
                hass,
                call.data.get(ATTR_ENTRY_ID),
                call.data.get(ATTR_DEVICE_ID),
            )
            fmt = call.data["format"]
            payload = target.calculator.get_curve_payload()
            season = payload["season"]
            reg = payload["regression"]
            bins = payload["bins"]
            w_per_k = target.calculator.heat_loss_w_per_k

            if fmt == "csv":
                lines = [
                    "temp_c,samples,avg_cop,thermal_kw,elec_kw,room_temp_c,silent_pct"
                ]
                for b in bins:
                    lines.append(
                        f"{b['temp']},{b['count']},{b['cop']},{b['thermal_kw']},"
                        f"{b['total_kw']},{b['room_temp'] if b['room_temp'] is not None else ''},"
                        f"{b['silent_pct']}"
                    )
                content = "\n".join(lines) + "\n"
            else:
                md = [
                    f"# COP Monitor Seizoensrapport — {target.name}",
                    "",
                    f"- **Stookseizoen:** {season.get('label', '—')} ({season.get('pct_elapsed', 0)}%)",
                    f"- **SCOP H2 (zonder BUH):** {season.get('scop_h2', '—')}",
                    f"- **SCOP H3 (incl. BUH):** {season.get('scop_h3', '—')}",
                    f"- **Netto warmte:** {season.get('net_heat_kwh', 0)} kWh",
                    f"- **Stroom verwarming (H2):** {season.get('elec_kwh', 0)} kWh",
                    f"- **Bijverwarming (BUH):** {season.get('buh_kwh', 0)} kWh",
                    f"- **Actieve verwarmingsuren:** {season.get('active_hours', 0)} u",
                    f"- **Warmteverliescoëfficiënt:** {w_per_k if w_per_k is not None else '—'} W/K",
                    f"- **Warmteverlies @ -10 °C:** {reg.get('heat_loss_minus10_kw', '—')} kW",
                    f"- **Bivalentiepunt:** {reg.get('bivalence_temp_c', '—')} °C",
                    "",
                    "## Buitentemperatuurbins (1 °C)",
                    "",
                    "| Buiten (°C) | Meetpunten | Gem. COP | Warmtevraag (kW) | Elektrisch (kW) | Binnentemp (°C) | Stille modus (%) |",
                    "|---:|---:|---:|---:|---:|---:|---:|",
                ]
                for b in bins:
                    rt = f"{b['room_temp']}" if b["room_temp"] is not None else "—"
                    md.append(
                        f"| {b['temp']} | {b['count']} | {b['cop']} | {b['thermal_kw']} | {b['total_kw']} | {rt} | {b['silent_pct']}% |"
                    )
                content = "\n".join(md) + "\n"

            return {
                "format": fmt,
                "bins_count": len(bins),
                "report": content,
            }

        hass.services.async_register(
            DOMAIN,
            SERVICE_EXPORT_REPORT,
            _handle_export_report,
            schema=EXPORT_REPORT_SCHEMA,
            supports_response=SupportsResponse.ONLY,
        )

    return True


async def _async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry when options are updated."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a COP Monitor config entry cleanly and restore any active offset baseline."""
    coordinator = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if isinstance(coordinator, CopMonitorCoordinator):
        await coordinator.async_stop(restore_baseline=True)

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        remaining = [
            v for v in hass.data[DOMAIN].values() if isinstance(v, CopMonitorCoordinator)
        ]
        if not remaining:
            hass.services.async_remove(DOMAIN, SERVICE_SIMULATE_SAMPLE)
            hass.services.async_remove(DOMAIN, SERVICE_BACKFILL_HISTORY)
            hass.services.async_remove(DOMAIN, SERVICE_EXPORT_REPORT)

    return unload_ok


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Ensure any stored active-control baseline offset is restored when the entry is removed."""
    store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}_{entry.entry_id}")
    stored = await store.async_load()
    if isinstance(stored, dict):
        sc = stored.get("smart_controller")
        if (
            isinstance(sc, dict)
            and sc.get("has_written_active")
            and sc.get("baseline_offset") is not None
        ):
            cfg = {**entry.data, **entry.options}
            entity_id = sc.get("written_entity_id") or cfg.get(CONF_DAIKIN_OFFSET_ENTITY)
            if entity_id:
                try:
                    await hass.services.async_call(
                        "number",
                        "set_value",
                        {"entity_id": entity_id, "value": float(sc["baseline_offset"])},
                        blocking=True,
                    )
                except Exception as err:  # noqa: BLE001
                    _LOGGER.warning(
                        "Failed to restore baseline offset %s on %s during removal: %s",
                        sc["baseline_offset"],
                        entity_id,
                        err,
                    )
    await store.async_remove()
