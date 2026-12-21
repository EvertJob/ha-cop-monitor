"""COP Monitor v3 integration setup, WebSocket API, Store, and coordinator."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from pathlib import Path
from typing import Any, Callable

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv, device_registry as dr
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
    normalize_flow_l_min,
    normalize_power_w,
    safe_float,
)
from .const import (
    ATTR_BUH_POWER_W,
    ATTR_DEVICE_ID,
    ATTR_DURATION_SECONDS,
    ATTR_ENTRY_ID,
    ATTR_FLOW_L_MIN,
    ATTR_MODE,
    ATTR_POWER_W,
    ATTR_RETURN_TEMP_C,
    ATTR_SUPPLY_TEMP_C,
    ATTR_THERMAL_POWER_W,
    CARD_VERSION,
    CONF_AUX_PUMP_POWER_ENTITY,
    CONF_BUH_POWER_ENTITY,
    CONF_DEFROST_ENTITY,
    CONF_FLOW_ENTITY,
    CONF_FLUID_HEAT_CAPACITY,
    CONF_GAS_PRICE_PER_M3,
    CONF_MAX_COP,
    CONF_MAX_DT_SECONDS,
    CONF_MIN_POWER_W,
    CONF_MODE_ENTITY,
    CONF_NAME,
    CONF_OUTSIDE_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_PRICE_ENTITY,
    CONF_REFERENCE_MODEL,
    CONF_RETURN_TEMP_ENTITY,
    CONF_ROOM_SETPOINT_ENTITY,
    CONF_ROOM_TEMP_ENTITY,
    CONF_SILENT_MODE_ENTITY,
    CONF_SUPPLY_SETPOINT_ENTITY,
    CONF_SUPPLY_TEMP_ENTITY,
    CONF_THERMAL_POWER_ENTITY,
    CONF_WATER_TEMP_COMPENSATION,
    DEFAULT_FLUID_HEAT_CAPACITY,
    DEFAULT_GAS_PRICE_PER_M3,
    DEFAULT_MAX_COP,
    DEFAULT_MAX_DT_SECONDS,
    DEFAULT_MIN_POWER_W,
    DEFAULT_NAME,
    DEFAULT_REFERENCE_MODEL,
    DEFAULT_WATER_TEMP_COMPENSATION,
    DOMAIN,
    PLATFORMS,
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
        ]
        return [eid for eid in candidates if eid]

    @callback
    def _process_current_states(self, now: datetime) -> None:
        """Read all configured entities and feed a real sample to the calculator."""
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
            room_temp_c=self._read_float(self.room_temp_entity),
            room_setpoint_c=self._read_float(self.room_setpoint_entity),
            mode=self._read_str(self.mode_entity),
            defrost_active=self._read_bool(self.defrost_entity),
            silent_active=self._read_bool(self.silent_mode_entity),
            outside_temp_c=self._read_float(self.outside_temp_entity),
            price_eur_kwh=self._read_float(self.price_entity),
            simulated=False,
        )
        self._notify_listeners()

    async def async_start(self) -> None:
        """Load Store data, perform initial state read, and subscribe to listeners."""
        stored = await self._store.async_load()
        self.calculator.load_store_data(stored)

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

    async def async_stop(self) -> None:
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
        await self._store.async_save(self.calculator.export_store_data())

    async def _async_periodic_save(self, now: datetime) -> None:
        """Periodically persist season & curve data."""
        await self._store.async_save(self.calculator.export_store_data())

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
    ) -> None:
        """Run a dry-run simulation sample through the real calculator."""
        if thermal_power_w is None and not (
            flow_l_min is not None
            and supply_temp_c is not None
            and return_temp_c is not None
        ):
            raise ServiceValidationError(
                "Geef thermal_power_w op, of geef flow_l_min, supply_temp_c en return_temp_c op."
            )

        self.calculator.process_sample(
            now=dt_util.now(),
            power_w=power_w,
            buh_power_w=buh_power_w,
            thermal_power_w=thermal_power_w,
            flow_l_min=flow_l_min,
            supply_temp_c=supply_temp_c,
            supply_setpoint_c=self._read_float(self.supply_setpoint_entity),
            return_temp_c=return_temp_c,
            room_temp_c=self._read_float(self.room_temp_entity),
            room_setpoint_c=self._read_float(self.room_setpoint_entity),
            mode=mode,
            outside_temp_c=self._read_float(self.outside_temp_entity),
            price_eur_kwh=self._read_float(self.price_entity),
            override_dt_seconds=float(duration_seconds),
            simulated=True,
        )
        self._notify_listeners()

    async def async_reset_daily(self) -> None:
        """Reset daily counters."""
        self.calculator.reset_daily()
        self._notify_listeners()

    async def async_reset_all(self) -> None:
        """Reset all SCOP and energy counters."""
        self.calculator.reset_all()
        self._notify_listeners()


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
        hass.data[DOMAIN]["_ws_registered"] = True

    coordinator = CopMonitorCoordinator(hass, entry)
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await coordinator.async_start()

    entry.async_on_unload(entry.add_update_listener(_async_reload_entry))

    if not hass.services.has_service(DOMAIN, SERVICE_SIMULATE_SAMPLE):

        async def _handle_simulate_sample(call: ServiceCall) -> None:
            target = _resolve_coordinator(
                hass,
                call.data.get(ATTR_ENTRY_ID),
                call.data.get(ATTR_DEVICE_ID),
            )
            await target.async_simulate_sample(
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
        )

    return True


async def _async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry when options are updated."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a COP Monitor config entry cleanly."""
    coordinator = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if isinstance(coordinator, CopMonitorCoordinator):
        await coordinator.async_stop()

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        remaining = [
            v for v in hass.data[DOMAIN].values() if isinstance(v, CopMonitorCoordinator)
        ]
        if not remaining:
            hass.services.async_remove(DOMAIN, SERVICE_SIMULATE_SAMPLE)

    return unload_ok
