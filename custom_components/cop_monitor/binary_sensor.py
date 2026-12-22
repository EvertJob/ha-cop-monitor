"""Diagnostic binary sensors for COP Monitor."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import CopMonitorCoordinator
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up COP Monitor diagnostic binary sensors."""
    coordinator: CopMonitorCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            CopShortCyclingBinarySensor(coordinator, entry),
            CopFrequentDefrostBinarySensor(coordinator, entry),
        ]
    )


class _BaseCopBinarySensor(BinarySensorEntity):
    """Base diagnostic binary sensor."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        self._coordinator = coordinator
        self._entry = entry
        self._attr_device_info = coordinator.device_info

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(
            self._coordinator.add_listener(self._handle_coordinator_update)
        )

    @callback
    def _handle_coordinator_update(self) -> None:
        self.async_write_ha_state()


class CopShortCyclingBinarySensor(_BaseCopBinarySensor):
    """Problem indicator when compressor short-cycles."""

    _attr_name = "Pendel-detectie"
    _attr_icon = "mdi:restart-alert"

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_short_cycling"

    @property
    def is_on(self) -> bool:
        return self._coordinator.calculator.is_short_cycling

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self._coordinator.calculator
        return {
            "starts_today": c.daily_compressor_starts,
            "avg_run_minutes": c.avg_run_minutes,
            "threshold_minutes": 18.0,
        }


class CopFrequentDefrostBinarySensor(_BaseCopBinarySensor):
    """Problem indicator when defrost cycles occur too frequently."""

    _attr_name = "Frequente defrost"
    _attr_icon = "mdi:snowflake-alert"

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_frequent_defrost"

    @property
    def is_on(self) -> bool:
        return self._coordinator.calculator.is_frequent_defrost

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self._coordinator.calculator
        return {
            "defrost_cycles_today": c.daily_defrost_cycles,
            "defrost_loss_pct": c.defrost_loss_pct,
        }
