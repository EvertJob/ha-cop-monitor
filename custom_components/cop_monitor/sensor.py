"""Sensor entities for COP Monitor v2."""

from __future__ import annotations

from datetime import date
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfEnergy
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from . import CopMonitorCoordinator
from .const import DOMAIN

DAILY_ATTR_KEYS = (
    "daily_elec_kwh",
    "daily_h2_elec_kwh",
    "daily_buh_elec_kwh",
    "daily_aux_elec_kwh",
    "daily_thermal_kwh",
    "daily_cost_eur",
    "daily_heating_elec_kwh",
    "daily_heating_thermal_kwh",
    "daily_dhw_elec_kwh",
    "daily_dhw_thermal_kwh",
    "daily_standby_elec_kwh",
    "daily_defrost_elec_kwh",
    "daily_defrost_cycles",
    "daily_compressor_starts",
    "daily_active_seconds",
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up COP Monitor sensor entities."""
    coordinator: CopMonitorCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[SensorEntity] = [
        CopLiveSensor(coordinator, entry),
        CopPeriodSensor(coordinator, entry, "daily_cop", "Dag-COP", "mdi:chart-line"),
        CopPeriodSensor(
            coordinator, entry, "daily_cop_h2", "Dag-COP H2 (zonder BUH)", "mdi:heat-pump-outline"
        ),
        CopPeriodSensor(
            coordinator, entry, "daily_heating_cop", "Dag-COP Verwarming", "mdi:radiator"
        ),
        CopPeriodSensor(
            coordinator, entry, "daily_dhw_cop", "Dag-COP Tapwater", "mdi:water-boiler"
        ),
        CopPeriodSensor(
            coordinator, entry, "monthly_cop", "Maand-COP", "mdi:calendar-month"
        ),
        CopPeriodSensor(coordinator, entry, "total_scop", "Totaal SCOP", "mdi:sigma"),
        CopEnergySensor(
            coordinator,
            entry,
            "daily_elec_kwh",
            "Dagelijks elektrisch verbruik",
            "mdi:flash",
        ),
        CopEnergySensor(
            coordinator,
            entry,
            "daily_thermal_kwh",
            "Dagelijkse warmteopbrengst",
            "mdi:fire",
        ),
        CopEnergySensor(
            coordinator,
            entry,
            "daily_buh_elec_kwh",
            "BUH-verbruik vandaag",
            "mdi:heating-coil",
        ),
        CopDefrostSensor(coordinator, entry),
        CopExergySensor(coordinator, entry),
        CopStartsSensor(coordinator, entry),
    ]

    if coordinator.price_entity:
        entities.append(CopHeatCostSensor(coordinator, entry))
        entities.append(CopGasSavingSensor(coordinator, entry))

    async_add_entities(entities)


class _BaseCopSensor(SensorEntity):
    """Shared base class for COP Monitor sensors."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        self._coordinator = coordinator
        self._entry = entry
        self._attr_device_info = coordinator.device_info

    async def async_added_to_hass(self) -> None:
        """Subscribe to coordinator updates."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._coordinator.add_listener(self._handle_coordinator_update)
        )

    @callback
    def _handle_coordinator_update(self) -> None:
        self.async_write_ha_state()


class CopLiveSensor(_BaseCopSensor):
    """Live COP sensor with detailed diagnostic attributes."""

    _attr_name = "Live COP"
    _attr_icon = "mdi:heat-pump"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_live_cop"

    @property
    def native_value(self) -> float | None:
        return self._coordinator.calculator.live_cop

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self._coordinator.calculator
        return {
            "thermal_power_w": c.last_thermal_w,
            "electric_power_w": c.last_elec_w,
            "h2_power_w": c.last_h2_w,
            "buh_power_w": c.last_buh_w,
            "aux_pump_power_w": c.last_aux_w,
            "delta_t_c": c.last_delta_t,
            "mode": c.last_mode,
            "outside_temp_c": c.last_outside_temp,
            "fluid_heat_capacity": c.last_effective_cap,
            "carnot_cop": c.carnot_cop,
            "exergy_efficiency_pct": c.exergy_efficiency_pct,
            "last_run_simulated": c.last_run_simulated,
            "daily_heating_cop": c.daily_heating_cop,
            "daily_dhw_cop": c.daily_dhw_cop,
        }


class CopPeriodSensor(RestoreEntity, _BaseCopSensor):
    """Persistent SCOP sensor with midnight-safe date verification."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    def __init__(
        self,
        coordinator: CopMonitorCoordinator,
        entry: ConfigEntry,
        attr_name: str,
        label: str,
        icon: str,
    ) -> None:
        super().__init__(coordinator, entry)
        self._prop = attr_name
        self._attr_name = label
        self._attr_icon = icon
        self._attr_unique_id = f"{entry.entry_id}_{attr_name}"
        self._restored_value: float | None = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is None:
            return

        c = self._coordinator.calculator
        local_today = dt_util.now().date()
        saved_day_str = last_state.attributes.get("current_day")
        same_day = saved_day_str == local_today.isoformat()

        if self._prop in ("monthly_cop", "total_scop") or same_day:
            if last_state.state not in ("unknown", "unavailable", None):
                try:
                    self._restored_value = float(last_state.state)
                except (TypeError, ValueError):
                    pass

        if same_day:
            c.current_day = local_today
            for key in DAILY_ATTR_KEYS:
                val = last_state.attributes.get(key)
                if isinstance(val, (int, float)) and getattr(c, key, 0) == 0:
                    setattr(c, key, int(val) if isinstance(getattr(c, key), int) else float(val))

        saved_month = last_state.attributes.get("current_month")
        local_month = f"{local_today.year}-{local_today.month:02d}"
        if saved_month == local_month:
            c.current_month = (local_today.year, local_today.month)
            for key in ("monthly_elec_kwh", "monthly_thermal_kwh"):
                val = last_state.attributes.get(key)
                if isinstance(val, (int, float)) and getattr(c, key, 0.0) == 0.0:
                    setattr(c, key, float(val))

        for key in (
            "total_elec_kwh",
            "total_h2_elec_kwh",
            "total_thermal_kwh",
            "total_heating_elec_kwh",
            "total_heating_thermal_kwh",
            "total_dhw_elec_kwh",
            "total_dhw_thermal_kwh",
        ):
            val = last_state.attributes.get(key)
            if isinstance(val, (int, float)) and getattr(c, key, 0.0) == 0.0:
                setattr(c, key, float(val))

    @property
    def native_value(self) -> float | None:
        val = getattr(self._coordinator.calculator, self._prop)
        return val if val is not None else self._restored_value

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self._coordinator.calculator
        day_str = c.current_day.isoformat() if c.current_day else dt_util.now().date().isoformat()
        if self._prop == "daily_cop":
            return {
                "current_day": day_str,
                "daily_elec_kwh": round(c.daily_elec_kwh, 3),
                "daily_h2_elec_kwh": round(c.daily_h2_elec_kwh, 3),
                "daily_buh_elec_kwh": round(c.daily_buh_elec_kwh, 3),
                "daily_aux_elec_kwh": round(c.daily_aux_elec_kwh, 3),
                "daily_thermal_kwh": round(c.daily_thermal_kwh, 3),
                "daily_cost_eur": round(c.daily_cost_eur, 3),
                "daily_heating_elec_kwh": round(c.daily_heating_elec_kwh, 3),
                "daily_heating_thermal_kwh": round(c.daily_heating_thermal_kwh, 3),
                "daily_dhw_elec_kwh": round(c.daily_dhw_elec_kwh, 3),
                "daily_dhw_thermal_kwh": round(c.daily_dhw_thermal_kwh, 3),
                "daily_standby_elec_kwh": round(c.daily_standby_elec_kwh, 3),
                "daily_defrost_elec_kwh": round(c.daily_defrost_elec_kwh, 3),
                "daily_defrost_cycles": c.daily_defrost_cycles,
                "daily_compressor_starts": c.daily_compressor_starts,
                "daily_active_seconds": round(c.daily_active_seconds, 1),
            }
        if self._prop == "monthly_cop":
            ym = c.current_month or (dt_util.now().year, dt_util.now().month)
            return {
                "current_month": f"{ym[0]}-{ym[1]:02d}",
                "monthly_elec_kwh": round(c.monthly_elec_kwh, 3),
                "monthly_thermal_kwh": round(c.monthly_thermal_kwh, 3),
            }
        if self._prop == "total_scop":
            return {
                "total_elec_kwh": round(c.total_elec_kwh, 3),
                "total_h2_elec_kwh": round(c.total_h2_elec_kwh, 3),
                "total_thermal_kwh": round(c.total_thermal_kwh, 3),
            }
        return {"current_day": day_str}


class CopEnergySensor(RestoreEntity, _BaseCopSensor):
    """Persistent daily kWh energy sensor."""

    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_suggested_display_precision = 2

    def __init__(
        self,
        coordinator: CopMonitorCoordinator,
        entry: ConfigEntry,
        attr_name: str,
        label: str,
        icon: str,
    ) -> None:
        super().__init__(coordinator, entry)
        self._prop = attr_name
        self._attr_name = label
        self._attr_icon = icon
        self._attr_unique_id = f"{entry.entry_id}_{attr_name}"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is None:
            return
        local_today = dt_util.now().date().isoformat()
        if last_state.attributes.get("current_day") == local_today:
            if last_state.state not in ("unknown", "unavailable", None):
                try:
                    restored = float(last_state.state)
                    if getattr(self._coordinator.calculator, self._prop, 0.0) == 0.0:
                        setattr(self._coordinator.calculator, self._prop, restored)
                except (TypeError, ValueError):
                    pass

    @property
    def native_value(self) -> float:
        return round(getattr(self._coordinator.calculator, self._prop, 0.0), 3)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self._coordinator.calculator
        return {
            "current_day": c.current_day.isoformat()
            if c.current_day
            else dt_util.now().date().isoformat()
        }


class CopDefrostSensor(CopEnergySensor):
    """Daily defrost energy sensor with cycle count attribute."""

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            "daily_defrost_elec_kwh",
            "Defrost-verbruik vandaag",
            "mdi:snowflake-melt",
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs = super().extra_state_attributes
        attrs["defrost_cycles"] = self._coordinator.calculator.daily_defrost_cycles
        return attrs


class CopExergySensor(_BaseCopSensor):
    """Exergetic efficiency (% of theoretical Carnot COP)."""

    _attr_name = "Exergetisch rendement"
    _attr_icon = "mdi:gauge"
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 1

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_exergy_efficiency"

    @property
    def native_value(self) -> float | None:
        return self._coordinator.calculator.exergy_efficiency_pct

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"carnot_cop": self._coordinator.calculator.carnot_cop}


class CopStartsSensor(RestoreEntity, _BaseCopSensor):
    """Daily compressor start counter (short-cycling indicator)."""

    _attr_name = "Compressorstarts vandaag"
    _attr_icon = "mdi:counter"
    _attr_state_class = SensorStateClass.TOTAL_INCREASING

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_daily_compressor_starts"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is None:
            return
        local_today = dt_util.now().date().isoformat()
        if last_state.attributes.get("current_day") == local_today:
            if last_state.state not in ("unknown", "unavailable", None):
                try:
                    val = int(float(last_state.state))
                    if self._coordinator.calculator.daily_compressor_starts == 0:
                        self._coordinator.calculator.daily_compressor_starts = val
                except (TypeError, ValueError):
                    pass

    @property
    def native_value(self) -> int:
        return self._coordinator.calculator.daily_compressor_starts

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self._coordinator.calculator
        return {
            "current_day": c.current_day.isoformat()
            if c.current_day
            else dt_util.now().date().isoformat(),
            "avg_run_minutes": c.avg_run_minutes,
        }


class CopHeatCostSensor(RestoreEntity, _BaseCopSensor):
    """Persistent sensor for average cost per kWh of delivered heat."""

    _attr_name = "Kosten per kWh warmte"
    _attr_icon = "mdi:currency-eur"
    _attr_native_unit_of_measurement = "€/kWh"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 3

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_cost_per_kwh_heat"
        self._restored_value: float | None = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None and last_state.state not in (
            "unknown",
            "unavailable",
            None,
        ):
            try:
                self._restored_value = float(last_state.state)
            except (TypeError, ValueError):
                pass

    @property
    def native_value(self) -> float | None:
        val = self._coordinator.calculator.cost_per_kwh_heat
        return val if val is not None else self._restored_value


class CopGasSavingSensor(RestoreEntity, _BaseCopSensor):
    """Daily estimated savings in EUR compared to a gas boiler."""

    _attr_name = "Besparing t.o.v. aardgas vandaag"
    _attr_icon = "mdi:piggy-bank-outline"
    _attr_native_unit_of_measurement = "€"
    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL
    _attr_suggested_display_precision = 2

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_daily_gas_saving_eur"
        self._restored_value: float | None = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is None:
            return
        local_today = dt_util.now().date().isoformat()
        if last_state.attributes.get("current_day") == local_today:
            if last_state.state not in ("unknown", "unavailable", None):
                try:
                    self._restored_value = float(last_state.state)
                except (TypeError, ValueError):
                    pass

    @property
    def native_value(self) -> float | None:
        val = self._coordinator.calculator.daily_gas_saving_eur
        return val if val is not None else self._restored_value

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self._coordinator.calculator
        return {
            "current_day": c.current_day.isoformat()
            if c.current_day
            else dt_util.now().date().isoformat(),
            "gas_price_per_m3": c.gas_price_per_m3,
        }
