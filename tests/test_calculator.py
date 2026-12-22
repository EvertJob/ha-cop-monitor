"""Unit tests for COP Monitor calculation engine and specs."""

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

# Allow importing calculator/const/specs without installing full Home Assistant
PKG_DIR = Path(__file__).resolve().parent.parent / "custom_components" / "cop_monitor"
if "cop_monitor" not in sys.modules:
    pkg = types.ModuleType("cop_monitor")
    pkg.__path__ = [str(PKG_DIR)]
    sys.modules["cop_monitor"] = pkg

from cop_monitor.calculator import (  # noqa: E402
    CopCalculator,
    classify_mode,
    compute_thermal_power_w,
    normalize_flow_l_min,
    normalize_power_w,
    water_heat_capacity_wh_per_l_k,
)
from cop_monitor.specs import interpolate_spec  # noqa: E402


def test_unit_normalization() -> None:
    assert normalize_power_w(1.5, "kW") == 1500.0
    assert normalize_power_w(850, "W") == 850.0
    assert normalize_power_w("unavailable", "W") is None
    assert normalize_flow_l_min(0.9, "m³/h") == pytest.approx(15.0)
    assert normalize_flow_l_min(16.2, "L/min") == pytest.approx(16.2)


def test_thermal_power_and_water_compensation() -> None:
    cap_35 = water_heat_capacity_wh_per_l_k(32.5)
    assert 1.15 < cap_35 < 1.17

    q_w, dt, eff_cap = compute_thermal_power_w(
        thermal_power_w=None,
        flow_l_min=15.0,
        supply_temp_c=35.0,
        return_temp_c=30.0,
        water_temp_compensation=False,
        fluid_heat_capacity=1.163,
    )
    assert dt == 5.0
    assert eff_cap == 1.163
    assert q_w == pytest.approx(5233.5)


def test_bounded_trapezoidal_integration_and_gap_skip() -> None:
    calc = CopCalculator(max_dt_seconds=600)
    t0 = datetime(2026, 12, 22, 10, 0, 0)
    calc.process_sample(now=t0, power_w=1000.0, thermal_power_w=4000.0, mode="Heating")
    assert calc.daily_elec_kwh == 0.0

    # 300s step -> integrates average power
    t1 = t0 + timedelta(seconds=300)
    calc.process_sample(now=t1, power_w=1400.0, thermal_power_w=5600.0, mode="Heating")
    # avg elec = 1200W * 300/3600000 = 0.100 kWh; avg th = 4800W * 300/3600000 = 0.400 kWh
    assert calc.daily_elec_kwh == pytest.approx(0.100, rel=1e-4)
    assert calc.daily_thermal_kwh == pytest.approx(0.400, rel=1e-4)
    assert calc.daily_cop == pytest.approx(4.0, rel=1e-2)

    # Gap > max_dt_seconds (900s > 600s) -> skipped
    t2 = t1 + timedelta(seconds=900)
    calc.process_sample(now=t2, power_w=2000.0, thermal_power_w=6000.0, mode="Heating")
    assert calc.daily_elec_kwh == pytest.approx(0.100, rel=1e-4)


def test_spec_performance_and_live_heat_cost() -> None:
    calc = CopCalculator(reference_model="daikin_ehvx08s23ej6v")
    t0 = datetime(2026, 12, 22, 11, 0, 0)
    calc.process_sample(
        now=t0,
        power_w=1000.0,
        thermal_power_w=4600.0,
        supply_temp_c=35.0,
        return_temp_c=30.0,
        outside_temp_c=7.0,
        price_eur_kwh=0.28,
        mode="Heating",
    )
    ref_cop, _ = interpolate_spec("daikin_ehvx08s23ej6v", 7.0)
    assert ref_cop == pytest.approx(4.60)
    assert calc.live_cop == 4.60
    assert calc.spec_performance_pct == pytest.approx(100.0)
    assert calc.live_cost_per_kwh_heat == pytest.approx(0.28 / 4.60, abs=1e-4)


def test_heat_loss_degree_days_and_diagnostics() -> None:
    calc = CopCalculator()
    t0 = datetime(2026, 12, 22, 8, 0, 0)
    # Simulate 4 short starts
    for i in range(4):
        ts_on = t0 + timedelta(minutes=i * 20)
        ts_off = ts_on + timedelta(minutes=10)
        calc.process_sample(
            now=ts_on,
            power_w=1500.0,
            thermal_power_w=4500.0,
            room_temp_c=20.0,
            outside_temp_c=5.0,
            mode="Heating",
        )
        calc.process_sample(
            now=ts_off,
            power_w=20.0,
            thermal_power_w=0.0,
            room_temp_c=20.0,
            outside_temp_c=5.0,
            mode="Idle",
        )
    assert calc.daily_compressor_starts == 4
    assert calc.is_short_cycling is True
    assert calc.heat_loss_w_per_k == pytest.approx(300.0, rel=0.15)
    assert calc.heating_degree_days_today == pytest.approx(13.0, abs=0.1)


def test_mode_classification_and_rollover() -> None:
    assert classify_mode("Heating") == "heating"
    assert classify_mode("DHW") == "dhw"
    assert classify_mode("Heating", defrost_active=True) == "defrost"

    calc = CopCalculator()
    d1 = datetime(2026, 12, 21, 23, 55, 0)
    d2 = datetime(2026, 12, 22, 0, 1, 0)
    calc.process_sample(now=d1, power_w=1000.0, thermal_power_w=4000.0, mode="Heating")
    calc.process_sample(now=d2, power_w=1000.0, thermal_power_w=4000.0, mode="Heating")
    # Rollover clears previous day's counters before integrating into the new day
    assert calc.current_day == d2.date()
    assert calc.total_elec_kwh > 0
