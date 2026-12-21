"""Config flow and options flow with auto-suggestions for COP Monitor v3."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import (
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
)
from .specs import HEAT_PUMP_SPECS


def _suggest_entities(hass: HomeAssistant) -> dict[str, str]:
    """Scan existing sensor states to suggest likely heat pump entities."""
    best: dict[str, tuple[int, str]] = {}

    def _consider(field: str, score: int, entity_id: str) -> None:
        if score <= 0:
            return
        if field not in best or score > best[field][0]:
            best[field] = (score, entity_id)

    for state in hass.states.async_all("sensor"):
        eid = state.entity_id
        eid_l = eid.lower()
        name_l = str(state.attributes.get("friendly_name", "")).lower()
        text = f"{eid_l} {name_l}"
        dc = str(state.attributes.get("device_class", "")).lower()
        unit = str(state.attributes.get("unit_of_measurement", "")).strip().lower()

        is_power = dc == "power" or unit in ("w", "kw")
        is_temp = dc == "temperature" or unit in ("°c", "c")
        is_flow = dc == "volume_flow_rate" or unit in ("l/min", "m³/h", "m3/h")
        is_price = dc == "monetary" or "€/kwh" in unit or "eur/kwh" in unit

        if is_power:
            s = 0
            if any(k in text for k in ("warmtepomp", "altherma", "heat_pump", "heatpump")):
                s += 5
            if "power" in eid_l or "vermogen" in text:
                s += 2
            if any(k in text for k in ("buh", "backup", "heat_yield", "thermal", "airco", "phase_1", "fase 1")):
                s -= 10
            _consider(CONF_POWER_ENTITY, s, eid)

        if is_power and any(k in text for k in ("buh", "backup")):
            s = 5
            if any(k in text for k in ("warmtepomp", "altherma", "heat_pump")):
                s += 3
            if "phase_1" in eid_l or "fase 1" in text:
                s -= 4
            _consider(CONF_BUH_POWER_ENTITY, s, eid)

        if is_power and any(k in text for k in ("heat_yield", "thermal")):
            s = 6
            if "heat_yield" in eid_l:
                s += 3
            _consider(CONF_THERMAL_POWER_ENTITY, s, eid)

        if is_flow or any(k in text for k in ("flowpump", "debiet")):
            s = 3 if is_flow else 1
            if any(k in text for k in ("flow", "debiet", "flowpump")):
                s += 4
            if any(k in text for k in ("exhaust", "supply_flow", "wtw", "ventilat")):
                s -= 8
            _consider(CONF_FLOW_ENTITY, s, eid)

        if is_temp:
            if any(k in text for k in ("leaving", "aanvoer", "supply")):
                if "setpoint" in text:
                    _consider(CONF_SUPPLY_SETPOINT_ENTITY, 6, eid)
                else:
                    s = 5 + (3 if "water_leaving" in eid_l else 0)
                    _consider(CONF_SUPPLY_TEMP_ENTITY, s, eid)
            if any(k in text for k in ("inlet", "return", "retour")):
                s = 5 + (3 if "water_inlet" in eid_l else 0)
                _consider(CONF_RETURN_TEMP_ENTITY, s, eid)
            if any(k in text for k in ("room", "ruimte", "binnen")):
                if "setpoint" in text:
                    _consider(CONF_ROOM_SETPOINT_ENTITY, 6, eid)
                elif "altherma" in text or eid_l == "sensor.roomtemperature":
                    _consider(CONF_ROOM_TEMP_ENTITY, 6, eid)
            if any(k in text for k in ("outdoor", "outside", "buiten")):
                s = 4
                if "altherma" in text or eid_l == "sensor.outdoor_temperature":
                    s += 3
                if "air_conditioner" in eid_l or "filter" in text:
                    s -= 5
                _consider(CONF_OUTSIDE_TEMP_ENTITY, s, eid)

        if any(k in eid_l for k in ("i_o_mode", "operation_mode", "bedrijfsmodus")):
            s = 5 + (3 if "i_o_mode" in eid_l else 0)
            _consider(CONF_MODE_ENTITY, s, eid)

        if any(k in eid_l for k in ("defrost", "ontdooi")):
            _consider(CONF_DEFROST_ENTITY, 6, eid)

        if any(k in eid_l for k in ("stille_modus", "low_noise", "silent", "fluister")):
            _consider(CONF_SILENT_MODE_ENTITY, 6, eid)

        if is_price or any(k in text for k in ("electricity_price", "stroomprijs", "energieprijs")):
            s = 4 + (2 if ("single" in eid_l or "normal" in eid_l) else 0)
            _consider(CONF_PRICE_ENTITY, s, eid)

    return {field: pair[1] for field, pair in best.items()}


def _build_schema(
    defaults: dict[str, Any] | None = None,
    suggestions: dict[str, str] | None = None,
) -> vol.Schema:
    """Build the config/options schema with optional defaults or suggestions."""
    d = defaults or {}
    sug = suggestions or {}

    def _opt_entity(key: str, domain: str | list[str] = "sensor") -> tuple[Any, Any]:
        val = d.get(key)
        desc = {"suggested_value": val if val else sug[key]} if (val or key in sug) else None
        return (
            vol.Optional(key, description=desc) if desc else vol.Optional(key),
            selector.EntitySelector(selector.EntitySelectorConfig(domain=domain)),
        )

    pwr_val = d.get(CONF_POWER_ENTITY)
    pwr_desc = (
        {"suggested_value": pwr_val if pwr_val else sug[CONF_POWER_ENTITY]}
        if (pwr_val or CONF_POWER_ENTITY in sug)
        else None
    )

    fields: dict[Any, Any] = {
        vol.Required(
            CONF_NAME,
            default=d.get(CONF_NAME, DEFAULT_NAME),
        ): selector.TextSelector(),
        (
            vol.Required(CONF_POWER_ENTITY, description=pwr_desc)
            if pwr_desc
            else vol.Required(CONF_POWER_ENTITY)
        ): selector.EntitySelector(
            selector.EntitySelectorConfig(domain="sensor")
        ),
    }

    for opt_key, dom in (
        (CONF_BUH_POWER_ENTITY, "sensor"),
        (CONF_AUX_PUMP_POWER_ENTITY, "sensor"),
        (CONF_THERMAL_POWER_ENTITY, "sensor"),
        (CONF_FLOW_ENTITY, "sensor"),
        (CONF_SUPPLY_TEMP_ENTITY, "sensor"),
        (CONF_SUPPLY_SETPOINT_ENTITY, "sensor"),
        (CONF_RETURN_TEMP_ENTITY, "sensor"),
        (CONF_ROOM_TEMP_ENTITY, "sensor"),
        (CONF_ROOM_SETPOINT_ENTITY, "sensor"),
        (CONF_MODE_ENTITY, "sensor"),
        (CONF_DEFROST_ENTITY, ["sensor", "binary_sensor"]),
        (CONF_SILENT_MODE_ENTITY, ["sensor", "binary_sensor"]),
        (CONF_OUTSIDE_TEMP_ENTITY, "sensor"),
        (CONF_PRICE_ENTITY, "sensor"),
    ):
        k, sel = _opt_entity(opt_key, dom)
        fields[k] = sel

    spec_options = [
        selector.SelectOptionDict(value=k, label=v["label"])
        for k, v in HEAT_PUMP_SPECS.items()
    ]
    fields[
        vol.Optional(
            CONF_REFERENCE_MODEL,
            default=d.get(CONF_REFERENCE_MODEL, DEFAULT_REFERENCE_MODEL),
        )
    ] = selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=spec_options, mode=selector.SelectSelectorMode.DROPDOWN
        )
    )

    fields[
        vol.Optional(
            CONF_MIN_POWER_W,
            default=d.get(CONF_MIN_POWER_W, DEFAULT_MIN_POWER_W),
        )
    ] = selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=0, max=5000, step=10, unit_of_measurement="W", mode=selector.NumberSelectorMode.BOX
        )
    )
    fields[
        vol.Optional(
            CONF_MAX_COP,
            default=d.get(CONF_MAX_COP, DEFAULT_MAX_COP),
        )
    ] = selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=1.0, max=25.0, step=0.5, mode=selector.NumberSelectorMode.BOX
        )
    )
    fields[
        vol.Optional(
            CONF_WATER_TEMP_COMPENSATION,
            default=d.get(CONF_WATER_TEMP_COMPENSATION, DEFAULT_WATER_TEMP_COMPENSATION),
        )
    ] = selector.BooleanSelector()
    fields[
        vol.Optional(
            CONF_FLUID_HEAT_CAPACITY,
            default=d.get(CONF_FLUID_HEAT_CAPACITY, DEFAULT_FLUID_HEAT_CAPACITY),
        )
    ] = selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=0.5, max=2.0, step=0.001, unit_of_measurement="Wh/(L·K)", mode=selector.NumberSelectorMode.BOX
        )
    )
    fields[
        vol.Optional(
            CONF_MAX_DT_SECONDS,
            default=d.get(CONF_MAX_DT_SECONDS, DEFAULT_MAX_DT_SECONDS),
        )
    ] = selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=30, max=3600, step=30, unit_of_measurement="s", mode=selector.NumberSelectorMode.BOX
        )
    )
    fields[
        vol.Optional(
            CONF_GAS_PRICE_PER_M3,
            default=d.get(CONF_GAS_PRICE_PER_M3, DEFAULT_GAS_PRICE_PER_M3),
        )
    ] = selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=0.0, max=10.0, step=0.01, unit_of_measurement="€/m³", mode=selector.NumberSelectorMode.BOX
        )
    )

    return vol.Schema(fields)


def _validate_input(user_input: dict[str, Any]) -> dict[str, str]:
    """Validate that either thermal_power_entity or full Flow+Delta-T is set."""
    errors: dict[str, str] = {}
    has_thermal = bool(user_input.get(CONF_THERMAL_POWER_ENTITY))
    has_flow_dt = all(
        user_input.get(k)
        for k in (CONF_FLOW_ENTITY, CONF_SUPPLY_TEMP_ENTITY, CONF_RETURN_TEMP_ENTITY)
    )
    if not has_thermal and not has_flow_dt:
        errors["base"] = "missing_thermal_source"
    return errors


class CopMonitorConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for COP Monitor."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial configuration step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate_input(user_input)
            if not errors:
                await self.async_set_unique_id(user_input[CONF_POWER_ENTITY])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=user_input[CONF_NAME].strip(),
                    data=user_input,
                )

        suggestions = _suggest_entities(self.hass) if user_input is None else {}
        return self.async_show_form(
            step_id="user",
            data_schema=_build_schema(user_input, suggestions),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow handler."""
        return CopMonitorOptionsFlow()


class CopMonitorOptionsFlow(OptionsFlow):
    """Handle options flow for COP Monitor."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage options for an existing COP Monitor unit."""
        errors: dict[str, str] = {}
        current = {**self.config_entry.data, **self.config_entry.options}

        if user_input is not None:
            errors = _validate_input(user_input)
            if not errors:
                return self.async_create_entry(title="", data=user_input)
            current = user_input

        return self.async_show_form(
            step_id="init",
            data_schema=_build_schema(current),
            errors=errors,
        )
