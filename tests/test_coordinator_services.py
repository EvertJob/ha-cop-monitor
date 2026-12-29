"""Coordinator and service tests for simulate_sample, backfill_history, export_report, and Active Control."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import types
from typing import Any

import pytest


def _install_ha_stubs() -> dict[str, Any]:
    """Install minimal Home Assistant stubs so cop_monitor.__init__ imports cleanly in CI."""
    recorder_calls: dict[str, Any] = {
        "imported": [],
        "existing_stats": {},
        "source_stats": {},
    }

    # Ensure voluptuous is available or minimal stub
    try:
        import voluptuous  # noqa: F401
    except ImportError:
        vol_mod = types.ModuleType("voluptuous")

        class _Marker:
            def __init__(self, key: Any, default: Any = None) -> None:
                self.schema = key
                self.default = default

        vol_mod.Schema = lambda d: d
        vol_mod.Optional = _Marker
        vol_mod.Required = _Marker
        vol_mod.All = lambda *a: a
        vol_mod.Coerce = lambda t: t
        vol_mod.Range = lambda **kw: kw
        vol_mod.In = lambda opts: opts
        sys.modules["voluptuous"] = vol_mod

    ha = sys.modules.get("homeassistant") or types.ModuleType("homeassistant")
    sys.modules["homeassistant"] = ha

    ha_const = sys.modules.get("homeassistant.const") or types.ModuleType("homeassistant.const")
    if not hasattr(ha_const, "Platform"):
        class _Platform:
            SENSOR = "sensor"
            BINARY_SENSOR = "binary_sensor"
            BUTTON = "button"
        ha_const.Platform = _Platform
    ha.const = ha_const
    sys.modules["homeassistant.const"] = ha_const

    # components & websocket_api & recorder
    ha_comp = types.ModuleType("homeassistant.components")
    ha_ws = types.ModuleType("homeassistant.components.websocket_api")
    ha_ws.websocket_command = lambda schema: (lambda fn: fn)
    ha_ws.async_response = lambda fn: fn
    ha_ws.async_register_command = lambda hass, fn: None
    ha_ws.ActiveConnection = object
    ha_comp.websocket_api = ha_ws
    sys.modules["homeassistant.components"] = ha_comp
    sys.modules["homeassistant.components.websocket_api"] = ha_ws

    ha_rec = types.ModuleType("homeassistant.components.recorder")
    ha_rec_models = types.ModuleType("homeassistant.components.recorder.models")
    ha_rec_stats = types.ModuleType("homeassistant.components.recorder.statistics")

    class _FakeRecorder:
        async def async_add_executor_job(self, func: Any, *args: Any) -> Any:
            return func(*args)

    ha_rec.get_instance = lambda hass: _FakeRecorder()

    def _stat_data(**kwargs: Any) -> dict[str, Any]:
        # Real HA StatisticData is a TypedDict (plain dict at runtime!)
        return dict(kwargs)

    class _MeanType:
        NONE = 0
        ARITHMETIC = 1

    ha_rec_models.StatisticData = _stat_data
    ha_rec_models.StatisticMeanType = _MeanType
    ha_rec_models.StatisticMetaData = lambda **kwargs: dict(kwargs)

    def _statistics_during_period(
        hass: Any,
        start_time: Any,
        end_time: Any,
        statistic_ids: set[str],
        period: str,
        units: Any,
        types_req: set[str],
    ) -> dict[str, list[dict[str, Any]]]:
        out: dict[str, list[dict[str, Any]]] = {}
        for sid in statistic_ids:
            if sid in recorder_calls["existing_stats"]:
                out[sid] = recorder_calls["existing_stats"][sid]
            elif sid in recorder_calls["source_stats"]:
                out[sid] = [
                    row
                    for row in recorder_calls["source_stats"][sid]
                    if start_time.timestamp() <= float(row["start"]) < end_time.timestamp()
                ]
        return out

    def _async_import_statistics(hass: Any, metadata: dict[str, Any], stats: list[dict[str, Any]]) -> None:
        recorder_calls["imported"].append((metadata, stats))

    ha_rec_stats.statistics_during_period = _statistics_during_period
    ha_rec_stats.async_import_statistics = _async_import_statistics

    sys.modules["homeassistant.components.recorder"] = ha_rec
    sys.modules["homeassistant.components.recorder.models"] = ha_rec_models
    sys.modules["homeassistant.components.recorder.statistics"] = ha_rec_stats

    # config_entries, core, exceptions
    ha_ce = types.ModuleType("homeassistant.config_entries")
    ha_ce.ConfigEntry = object
    sys.modules["homeassistant.config_entries"] = ha_ce

    ha_core = types.ModuleType("homeassistant.core")
    ha_core.Event = object
    ha_core.HomeAssistant = object
    ha_core.ServiceCall = object
    ha_core.callback = lambda fn: fn

    class _SupportsResponse:
        NONE = "none"
        OPTIONAL = "optional"
        ONLY = "only"

    ha_core.SupportsResponse = _SupportsResponse
    sys.modules["homeassistant.core"] = ha_core

    ha_exc = types.ModuleType("homeassistant.exceptions")

    class ServiceValidationError(Exception):
        pass

    ha_exc.ServiceValidationError = ServiceValidationError
    sys.modules["homeassistant.exceptions"] = ha_exc

    # helpers
    ha_helpers = types.ModuleType("homeassistant.helpers")
    ha_cv = types.ModuleType("homeassistant.helpers.config_validation")
    ha_cv.string = str
    ha_cv.boolean = bool
    ha_cv.entity_id = str

    ha_dr = types.ModuleType("homeassistant.helpers.device_registry")
    ha_dr.DeviceInfo = dict
    ha_dr.async_get = lambda hass: None

    ha_er = types.ModuleType("homeassistant.helpers.entity_registry")

    class _FakeEntityRegistry:
        def __init__(self, mapping: dict[str, str]) -> None:
            self._mapping = mapping

        def async_get_entity_id(self, domain: str, platform: str, unique_id: str) -> str | None:
            return self._mapping.get(unique_id)

    ha_er.async_get = lambda hass: _FakeEntityRegistry(getattr(hass, "entity_reg_map", {}))

    ha_event = types.ModuleType("homeassistant.helpers.event")
    ha_event.async_track_state_change_event = lambda hass, eids, cb: (lambda: None)
    ha_event.async_track_time_change = lambda hass, cb, **kw: (lambda: None)
    ha_event.async_track_time_interval = lambda hass, cb, delta: (lambda: None)

    ha_storage = types.ModuleType("homeassistant.helpers.storage")

    class _FakeStore:
        _backing: dict[str, Any] = {}

        def __init__(self, hass: Any, version: int, key: str) -> None:
            self._key = key

        async def async_load(self) -> Any:
            return self._backing.get(self._key)

        async def async_save(self, data: Any) -> None:
            self._backing[self._key] = data

        async def async_remove(self) -> None:
            self._backing.pop(self._key, None)

    ha_storage.Store = _FakeStore

    ha_helpers.config_validation = ha_cv
    ha_helpers.device_registry = ha_dr
    ha_helpers.entity_registry = ha_er
    ha_helpers.event = ha_event
    ha_helpers.storage = ha_storage
    sys.modules["homeassistant.helpers"] = ha_helpers
    sys.modules["homeassistant.helpers.config_validation"] = ha_cv
    sys.modules["homeassistant.helpers.device_registry"] = ha_dr
    sys.modules["homeassistant.helpers.entity_registry"] = ha_er
    sys.modules["homeassistant.helpers.event"] = ha_event
    sys.modules["homeassistant.helpers.storage"] = ha_storage

    # util.dt
    ha_util = types.ModuleType("homeassistant.util")
    ha_dt = types.ModuleType("homeassistant.util.dt")
    ha_dt.now = lambda: datetime(2026, 12, 29, 12, 0, 0, tzinfo=timezone.utc)
    ha_dt.utcnow = lambda: datetime(2026, 12, 29, 12, 0, 0, tzinfo=timezone.utc)
    ha_dt.as_utc = lambda dt: dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    ha_dt.as_local = lambda dt: dt
    ha_dt.utc_from_timestamp = lambda ts: datetime.fromtimestamp(ts, tz=timezone.utc)
    ha_util.dt = ha_dt
    sys.modules["homeassistant.util"] = ha_util
    sys.modules["homeassistant.util.dt"] = ha_dt

    return recorder_calls


RECORDER_CALLS = _install_ha_stubs()

PKG_DIR = Path(__file__).resolve().parent.parent / "custom_components" / "cop_monitor"
# Load actual cop_monitor.__init__ module cleanly
import importlib.util  # noqa: E402

if "cop_monitor" not in sys.modules or not hasattr(sys.modules["cop_monitor"], "CopMonitorCoordinator"):
    spec = importlib.util.spec_from_file_location(
        "cop_monitor",
        PKG_DIR / "__init__.py",
        submodule_search_locations=[str(PKG_DIR)],
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["cop_monitor"] = mod
    spec.loader.exec_module(mod)

import cop_monitor as cm  # noqa: E402


class _FakeState:
    def __init__(self, state: str, attributes: dict[str, Any] | None = None) -> None:
        self.state = state
        self.attributes = attributes or {}


class _FakeStates:
    def __init__(self, states: dict[str, _FakeState] | None = None) -> None:
        self._states = states or {}

    def get(self, entity_id: str) -> _FakeState | None:
        return self._states.get(entity_id)

    def set(self, entity_id: str, state: str, attributes: dict[str, Any] | None = None) -> None:
        self._states[entity_id] = _FakeState(state, attributes)


class _FakeServices:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict[str, Any], bool]] = []

    async def async_call(
        self, domain: str, service: str, service_data: dict[str, Any], blocking: bool = False
    ) -> None:
        self.calls.append((domain, service, dict(service_data), blocking))

    def async_remove(self, domain: str, service: str) -> None:
        pass


class _FakeConfigEntries:
    async def async_unload_platforms(self, entry: Any, platforms: Any) -> bool:
        return True


class _FakeHass:
    def __init__(self, states: dict[str, _FakeState] | None = None) -> None:
        self.states = _FakeStates(states)
        self.services = _FakeServices()
        self.config_entries = _FakeConfigEntries()
        self.data: dict[str, Any] = {cm.DOMAIN: {}}
        self.entity_reg_map: dict[str, str] = {}
        self.tasks: list[asyncio.Task[Any]] = []

    def async_create_task(self, coro: Any) -> asyncio.Task[Any]:
        task = asyncio.create_task(coro)
        self.tasks.append(task)
        return task


class _FakeEntry:
    def __init__(self, entry_id: str, data: dict[str, Any], options: dict[str, Any] | None = None) -> None:
        self.entry_id = entry_id
        self.data = data
        self.options = options or {}


def test_export_report_schema_has_no_file_option() -> None:
    raw_schema = getattr(cm.EXPORT_REPORT_SCHEMA, "schema", cm.EXPORT_REPORT_SCHEMA)
    keys = {str(getattr(k, "schema", k)) for k in raw_schema}
    assert "save_to_www" not in keys
    assert "format" in keys


def test_simulate_sample_uses_real_attributes_and_preserves_counters() -> None:
    async def _run() -> None:
        hass = _FakeHass()
        entry = _FakeEntry(
            "entry_sim",
            {
                cm.CONF_NAME: "TestHP",
                cm.CONF_POWER_ENTITY: "sensor.hp_power",
                cm.CONF_THERMAL_POWER_ENTITY: "sensor.hp_thermal",
            },
        )
        coord = cm.CopMonitorCoordinator(hass, entry)

        res = await coord.async_simulate_sample(
            power_w=1000.0,
            flow_l_min=15.0,
            supply_temp_c=35.0,
            return_temp_c=30.0,
            duration_seconds=3600,
            mode="Heating",
        )
        assert res["simulated"] is True
        assert res["delta_t_c"] == 5.0
        assert res["thermal_power_w"] > 5000.0
        assert res["live_cop"] is not None and res["live_cop"] > 5.0
        assert res["elec_kwh"] == pytest.approx(1.0, rel=1e-3)
        assert res["thermal_kwh"] > 5.0
        assert res["mode"] == "Heating"

        # Real calculator must be completely untouched
        assert coord.calculator.daily_elec_kwh == 0.0
        assert coord.calculator.daily_thermal_kwh == 0.0
        assert coord.calculator.total_elec_kwh == 0.0
        assert coord.calculator.live_cop is None

    asyncio.run(_run())


def test_backfill_history_typeddict_aligned_sums_and_nonempty_curve_swap() -> None:
    async def _run() -> None:
        RECORDER_CALLS["imported"].clear()
        RECORDER_CALLS["existing_stats"].clear()
        RECORDER_CALLS["source_stats"].clear()

        hass = _FakeHass(
            {
                "sensor.hp_power": _FakeState("1000", {"unit_of_measurement": "W"}),
                "sensor.hp_thermal": _FakeState("4000", {"unit_of_measurement": "W"}),
                "sensor.out_temp": _FakeState("5.0", {"unit_of_measurement": "°C"}),
            }
        )
        entry_id = "entry_bf"
        hass.entity_reg_map = {
            f"{entry_id}_live_cop": "sensor.hp_live_cop",
            f"{entry_id}_daily_elec_kwh": "sensor.hp_daily_elec_kwh",
            f"{entry_id}_daily_thermal_kwh": "sensor.hp_daily_thermal_kwh",
        }
        entry = _FakeEntry(
            entry_id,
            {
                cm.CONF_NAME: "TestHP",
                cm.CONF_POWER_ENTITY: "sensor.hp_power",
                cm.CONF_THERMAL_POWER_ENTITY: "sensor.hp_thermal",
                cm.CONF_OUTSIDE_TEMP_ENTITY: "sensor.out_temp",
            },
        )
        coord = cm.CopMonitorCoordinator(hass, entry)

        # Pre-seed existing season curve & heat loss
        coord.calculator.temp_bins["5"] = {
            "count": 10,
            "cop_sum": 40.0,
            "thermal_kw_sum": 40.0,
            "total_kw_sum": 10.0,
            "room_sum": 210.0,
            "room_count": 10,
            "silent_count": 0,
        }
        coord.calculator.season_heat_loss_num = 50000.0
        coord.calculator.season_heat_loss_den = 250.0

        # Sensor's own existing statistics start at 2026-12-28 10:00 UTC with sum=5.0
        first_own = datetime(2026, 12, 28, 10, 0, 0, tzinfo=timezone.utc)
        RECORDER_CALLS["existing_stats"]["sensor.hp_daily_elec_kwh"] = [
            {"start": first_own.timestamp(), "state": 0.5, "sum": 5.0},
            {"start": (first_own + timedelta(hours=1)).timestamp(), "state": 1.0, "sum": 6.0},
        ]
        RECORDER_CALLS["existing_stats"]["sensor.hp_daily_thermal_kwh"] = [
            {"start": first_own.timestamp(), "state": 2.0, "sum": 20.0},
        ]
        RECORDER_CALLS["existing_stats"]["sensor.hp_live_cop"] = [
            {"start": first_own.timestamp(), "mean": 4.0},
        ]

        # Backfill source hours: 2 hours BEFORE first_own (1.0 and 2.0 kWh) + 1 hour AFTER first_own
        h1 = first_own - timedelta(hours=3)
        h2 = first_own - timedelta(hours=1)
        h3 = first_own + timedelta(hours=2)
        RECORDER_CALLS["source_stats"]["sensor.hp_power"] = [
            {"start": h1.timestamp(), "mean": 1000.0},
            {"start": h2.timestamp(), "mean": 2000.0},
            {"start": h3.timestamp(), "mean": 1500.0},
        ]
        RECORDER_CALLS["source_stats"]["sensor.hp_thermal"] = [
            {"start": h1.timestamp(), "mean": 4000.0},
            {"start": h2.timestamp(), "mean": 8000.0},
            {"start": h3.timestamp(), "mean": 6000.0},
        ]
        # Intentionally omit outside temp so temp_calc.temp_bins stays empty

        res = await coord.async_backfill_history(days=5, import_statistics=True)
        assert res["hours_processed"] == 3

        # Existing season curve & heat loss must NOT be wiped when new curve has no bins
        assert "5" in coord.calculator.temp_bins
        assert coord.calculator.season_heat_loss_den == 250.0

        # Check imported statistics
        by_id = {meta["statistic_id"]: stats for meta, stats in RECORDER_CALLS["imported"]}
        elec_stats = by_id["sensor.hp_daily_elec_kwh"]
        # Anchor + h1 + h2, all strictly before first_own!
        assert all(row["start"] < first_own for row in elec_stats)
        assert len(elec_stats) == 3
        # Sums are monotonically non-decreasing and end at exact first_own sum (5.0)
        sums = [row["sum"] for row in elec_stats]
        assert sums == [2.0, 3.0, 5.0]

        therm_stats = by_id["sensor.hp_daily_thermal_kwh"]
        assert all(row["start"] < first_own for row in therm_stats)
        assert [row["sum"] for row in therm_stats] == [8.0, 12.0, 20.0]

        cop_stats = by_id["sensor.hp_live_cop"]
        assert all(row["start"] < first_own for row in cop_stats)
        assert len(cop_stats) == 2

    asyncio.run(_run())


def test_active_control_coordinator_baseline_and_restore_on_unload_and_remove() -> None:
    async def _run() -> None:
        ent_offset = "number.altherma_offset"
        hass = _FakeHass(
            {
                ent_offset: _FakeState("unavailable", {"min": -5.0, "max": 5.0}),
                "sensor.hp_power": _FakeState("1000", {"unit_of_measurement": "W"}),
                "sensor.hp_thermal": _FakeState("4000", {"unit_of_measurement": "W"}),
            }
        )
        entry = _FakeEntry(
            "entry_act",
            {
                cm.CONF_NAME: "TestHP",
                cm.CONF_POWER_ENTITY: "sensor.hp_power",
                cm.CONF_THERMAL_POWER_ENTITY: "sensor.hp_thermal",
                cm.CONF_DAIKIN_OFFSET_ENTITY: ent_offset,
                cm.CONF_CONTROL_MODE: "active",
            },
        )
        coord = cm.CopMonitorCoordinator(hass, entry)
        hass.data[cm.DOMAIN][entry.entry_id] = coord

        # 1. Unavailable offset entity -> never writes
        await coord.async_start()
        if hass.tasks:
            await asyncio.gather(*hass.tasks)
            hass.tasks.clear()
        assert hass.services.calls == []
        assert coord.controller.baseline_offset is None

        # 2. Offset becomes readable at 2.0; effective_offset == 0.0 -> captures baseline, no write yet
        hass.states.set(ent_offset, "2.0", {"min": -5.0, "max": 5.0})
        coord._process_current_states(datetime(2026, 12, 29, 12, 5, 0, tzinfo=timezone.utc))
        if hass.tasks:
            await asyncio.gather(*hass.tasks)
            hass.tasks.clear()
        assert coord.controller.baseline_offset == 2.0
        assert hass.services.calls == []

        # 3. Autotuner adjusts -0.5 -> writes 1.5 (baseline 2.0 - 0.5)
        coord.controller.base_autotuner_offset = -0.5
        coord._process_current_states(datetime(2026, 12, 29, 12, 10, 0, tzinfo=timezone.utc))
        await asyncio.gather(*hass.tasks)
        hass.tasks.clear()
        assert hass.services.calls[-1] == ("number", "set_value", {"entity_id": ent_offset, "value": 1.5}, True)
        assert coord.controller.has_written_active is True

        # 4. Unload (e.g. switching back to Shadow Mode or removing integration) restores exact 2.0
        hass.states.set(ent_offset, "1.5", {"min": -5.0, "max": 5.0})
        ok = await cm.async_unload_entry(hass, entry)
        assert ok is True
        assert hass.services.calls[-1] == ("number", "set_value", {"entity_id": ent_offset, "value": 2.0}, True)
        assert coord.controller.has_written_active is False

        # 5. Also verify async_remove_entry restores from Store if unload didn't run
        store = cm.Store(hass, 1, f"{cm.DOMAIN}_{entry.entry_id}")
        await store.async_save(
            {
                "smart_controller": {
                    "has_written_active": True,
                    "baseline_offset": 2.5,
                    "written_entity_id": ent_offset,
                }
            }
        )
        await cm.async_remove_entry(hass, entry)
        assert hass.services.calls[-1] == ("number", "set_value", {"entity_id": ent_offset, "value": 2.5}, True)

    asyncio.run(_run())
