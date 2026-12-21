"""Button entities for COP Monitor."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import CopMonitorCoordinator
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up COP Monitor button entities."""
    coordinator: CopMonitorCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            CopResetDailyButton(coordinator, entry),
            CopResetAllButton(coordinator, entry),
        ]
    )


class CopResetDailyButton(ButtonEntity):
    """Button to reset daily counters."""

    _attr_has_entity_name = True
    _attr_name = "Reset dagtellers"
    _attr_icon = "mdi:calendar-refresh"

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        self._coordinator = coordinator
        self._attr_unique_id = f"{entry.entry_id}_reset_daily"
        self._attr_device_info = coordinator.device_info

    async def async_press(self) -> None:
        """Reset daily counters."""
        await self._coordinator.async_reset_daily()


class CopResetAllButton(ButtonEntity):
    """Button to reset all SCOP and energy counters."""

    _attr_has_entity_name = True
    _attr_name = "Reset alle SCOP-tellers"
    _attr_icon = "mdi:restart"

    def __init__(
        self, coordinator: CopMonitorCoordinator, entry: ConfigEntry
    ) -> None:
        self._coordinator = coordinator
        self._attr_unique_id = f"{entry.entry_id}_reset_all"
        self._attr_device_info = coordinator.device_info

    async def async_press(self) -> None:
        """Reset all SCOP counters."""
        await self._coordinator.async_reset_all()
