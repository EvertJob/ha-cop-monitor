"""Unit tests for Phase 0/1 Central Write Layer, Shadow Mode & Heating Curve Autotuner."""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
import sys
import types

import pytest

# Stub minimal homeassistant.const.Platform so const.py imports cleanly in CI
if "homeassistant" not in sys.modules:
    ha_mod = types.ModuleType("homeassistant")
    ha_const = types.ModuleType("homeassistant.const")

    class _Platform:
        SENSOR = "sensor"
        BINARY_SENSOR = "binary_sensor"
        BUTTON = "button"

    ha_const.Platform = _Platform
    ha_mod.const = ha_const
    sys.modules["homeassistant"] = ha_mod
    sys.modules["homeassistant.const"] = ha_const

PKG_DIR = Path(__file__).resolve().parent.parent / "custom_components" / "cop_monitor"
if "cop_monitor" not in sys.modules:
    pkg = types.ModuleType("cop_monitor")
    pkg.__path__ = [str(PKG_DIR)]
    sys.modules["cop_monitor"] = pkg

from cop_monitor.controller import (  # noqa: E402
    SmartControlController,
    clamp_effective_offset,
    compute_heating_curve_target,
)


def test_clamp_effective_offset() -> None:
    base, eff = clamp_effective_offset(4.5, 2.0)
    assert base == 3.0
    assert eff == 3.5

    base2, eff2 = clamp_effective_offset(-4.0, -2.0)
    assert base2 == -3.0
    assert eff2 == -3.5

    base3, eff3 = clamp_effective_offset(1.0, -1.5)
    assert base3 == 1.0
    assert eff3 == -0.5


def test_daikin_two_point_heating_curve() -> None:
    # Default Daikin EHVX08S23EJ6V field settings: (-5->40, 19->25)
    assert compute_heating_curve_target(-10.0) == 40.0
    assert compute_heating_curve_target(-5.0) == 40.0
    assert compute_heating_curve_target(7.0) == 32.5
    assert compute_heating_curve_target(19.0) == 25.0
    assert compute_heating_curve_target(25.0) == 25.0
    assert compute_heating_curve_target(None) is None


def test_shadow_mode_no_pv_and_autotuner_clean_hours() -> None:
    ctrl = SmartControlController()
    t0 = datetime(2026, 12, 22, 18, 0, 0)

    # Without PV sensors, pv_surplus_w is 0 and Shadow Mode returns None (never writes)
    for h in range(8):
        write_val = ctrl.evaluate_step(
            now=t0 + timedelta(hours=h),
            outside_temp_c=5.0,
            room_temp_c=21.6,
            room_setpoint_c=21.0,
            solar_w_m2=10.0,
            grid_export_w=None,
            pv_power_w=None,
            elec_price=0.22,
            cop_hat=4.0,
            energy_integral=20.0,
            is_defrost=False,
            is_dhw=False,
            is_holiday=False,
            is_short_cycling=False,
        )
        assert write_val is None
        assert ctrl.pv_surplus_w == 0.0
        assert ctrl.heat_price_per_kwh == pytest.approx(0.055)

    assert ctrl.clean_hours_today == 8

    # At 03:00 next morning, room was +0.6 °C too warm -> autotuner steps -0.5 °C
    t_eval = datetime(2026, 12, 23, 3, 0, 0)
    write_val = ctrl.evaluate_step(
        now=t_eval,
        outside_temp_c=5.0,
        room_temp_c=21.6,
        room_setpoint_c=21.0,
        solar_w_m2=0.0,
        grid_export_w=None,
        pv_power_w=None,
        elec_price=0.22,
        cop_hat=4.0,
        energy_integral=20.0,
        is_defrost=False,
        is_dhw=False,
        is_holiday=False,
        is_short_cycling=False,
    )
    assert write_val is None
    assert ctrl.base_autotuner_offset == -0.5
    assert ctrl.effective_offset == -0.5
    assert ctrl.autotuner_status == "tuned_down"


def test_active_mode_baseline_capture_safety_and_restore() -> None:
    ctrl = SmartControlController(control_mode="active")
    t0 = datetime(2026, 12, 22, 12, 0, 0)
    ent = "number.altherma_offset"

    # 1. If current device offset cannot be read, NEVER write
    assert (
        ctrl.evaluate_step(
            now=t0,
            outside_temp_c=4.0,
            room_temp_c=21.0,
            room_setpoint_c=21.0,
            solar_w_m2=250.0,
            grid_export_w=0.0,
            pv_power_w=0.0,
            elec_price=0.20,
            cop_hat=4.0,
            energy_integral=0.0,
            is_defrost=False,
            is_dhw=False,
            is_holiday=False,
            is_short_cycling=False,
            current_device_offset=None,
            device_offset_entity_id=ent,
        )
        is None
    )
    assert ctrl.baseline_offset is None
    assert ctrl.optimizer_state == "ACTIVE_WAIT_BASELINE"

    # 2. Once readable (user set 2.0), capture baseline = 2.0; do not write when effective == 0.0
    assert (
        ctrl.evaluate_step(
            now=t0 + timedelta(minutes=1),
            outside_temp_c=4.0,
            room_temp_c=21.0,
            room_setpoint_c=21.0,
            solar_w_m2=250.0,
            grid_export_w=0.0,
            pv_power_w=0.0,
            elec_price=0.20,
            cop_hat=4.0,
            energy_integral=0.0,
            is_defrost=False,
            is_dhw=False,
            is_holiday=False,
            is_short_cycling=False,
            current_device_offset=2.0,
            device_offset_entity_id=ent,
        )
        is None
    )
    assert ctrl.baseline_offset == 2.0
    assert ctrl.has_written_active is False

    # 3. Defrost before any active write must NOT overwrite the user's 2.0 with 0.0
    assert (
        ctrl.evaluate_step(
            now=t0 + timedelta(minutes=2),
            outside_temp_c=1.0,
            room_temp_c=21.0,
            room_setpoint_c=21.0,
            solar_w_m2=50.0,
            grid_export_w=0.0,
            pv_power_w=0.0,
            elec_price=0.20,
            cop_hat=4.0,
            energy_integral=0.0,
            is_defrost=True,
            is_dhw=False,
            is_holiday=False,
            is_short_cycling=False,
            current_device_offset=2.0,
            device_offset_entity_id=ent,
        )
        is None
    )

    # 4. Autotuner adjusts -1.0 -> target is baseline (2.0) + (-1.0) = 1.0
    ctrl.base_autotuner_offset = -1.0
    write_val = ctrl.evaluate_step(
        now=t0 + timedelta(minutes=3),
        outside_temp_c=4.0,
        room_temp_c=21.0,
        room_setpoint_c=21.0,
        solar_w_m2=250.0,
        grid_export_w=4500.0,
        pv_power_w=5000.0,
        elec_price=0.20,
        cop_hat=4.0,
        energy_integral=0.0,
        is_defrost=False,
        is_dhw=False,
        is_holiday=False,
        is_short_cycling=False,
        current_device_offset=2.0,
        device_offset_entity_id=ent,
    )
    assert write_val == 1.0
    assert ctrl.clean_hours_today == 0
    assert ctrl.optimizer_state == "DHW_PV"
    ctrl.record_active_write(ent, write_val)

    # 5. Defrost after an active write restores exact baseline (2.0), NOT 0.0
    safety_val = ctrl.evaluate_step(
        now=t0 + timedelta(minutes=5),
        outside_temp_c=1.0,
        room_temp_c=21.0,
        room_setpoint_c=21.0,
        solar_w_m2=50.0,
        grid_export_w=0.0,
        pv_power_w=0.0,
        elec_price=0.20,
        cop_hat=4.0,
        energy_integral=0.0,
        is_defrost=True,
        is_dhw=False,
        is_holiday=False,
        is_short_cycling=False,
        current_device_offset=1.0,
        device_offset_entity_id=ent,
    )
    assert safety_val == 2.0
    assert ctrl.optimizer_state == "SAFETY_DEFROST"

    # 6. Persistence round-trip preserves baseline and write tracking
    saved = ctrl.to_dict()
    restored = SmartControlController(control_mode="active")
    restored.load_dict(saved)
    assert restored.base_autotuner_offset == -1.0
    assert restored.effective_offset == -1.0
    assert restored.baseline_offset == 2.0
    assert restored.has_written_active is True
    assert restored.written_entity_id == ent

    # 7. After restore, grace period keeps original baseline if cloud entity hasn't polled yet
    t_restore = t0 + timedelta(minutes=10)
    restored.mark_baseline_restored(t_restore)
    assert restored.baseline_offset is None
    assert restored.has_written_active is False
    write_after_reload = restored.evaluate_step(
        now=t_restore + timedelta(seconds=5),
        outside_temp_c=4.0,
        room_temp_c=21.0,
        room_setpoint_c=21.0,
        solar_w_m2=250.0,
        grid_export_w=0.0,
        pv_power_w=0.0,
        elec_price=0.20,
        cop_hat=4.0,
        energy_integral=0.0,
        is_defrost=False,
        is_dhw=False,
        is_holiday=False,
        is_short_cycling=False,
        current_device_offset=1.0,  # stale cloud value matching last_written_device_offset
        device_offset_entity_id=ent,
    )
    assert restored.baseline_offset == 2.0
    assert write_after_reload == 1.0
