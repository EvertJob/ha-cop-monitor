"""Constants for the COP Monitor integration."""

from homeassistant.const import Platform

DOMAIN = "cop_monitor"
CARD_VERSION = "3.3.0"
PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.BUTTON]

CONF_NAME = "name"
CONF_POWER_ENTITY = "power_entity"
CONF_BUH_POWER_ENTITY = "buh_power_entity"
CONF_AUX_PUMP_POWER_ENTITY = "aux_pump_power_entity"
CONF_THERMAL_POWER_ENTITY = "thermal_power_entity"
CONF_FLOW_ENTITY = "flow_entity"
CONF_SUPPLY_TEMP_ENTITY = "supply_temp_entity"
CONF_SUPPLY_SETPOINT_ENTITY = "supply_setpoint_entity"
CONF_RETURN_TEMP_ENTITY = "return_temp_entity"
CONF_ROOM_TEMP_ENTITY = "room_temp_entity"
CONF_ROOM_SETPOINT_ENTITY = "room_setpoint_entity"
CONF_MODE_ENTITY = "mode_entity"
CONF_DEFROST_ENTITY = "defrost_entity"
CONF_SILENT_MODE_ENTITY = "silent_mode_entity"
CONF_OUTSIDE_TEMP_ENTITY = "outside_temp_entity"
CONF_PRICE_ENTITY = "price_entity"
CONF_REFERENCE_MODEL = "reference_model"

CONF_MIN_POWER_W = "min_power_w"
CONF_MAX_COP = "max_cop"
CONF_FLUID_HEAT_CAPACITY = "fluid_heat_capacity"
CONF_WATER_TEMP_COMPENSATION = "water_temp_compensation"
CONF_MAX_DT_SECONDS = "max_dt_seconds"
CONF_GAS_PRICE_PER_M3 = "gas_price_per_m3"

DEFAULT_NAME = "Warmtepomp"
DEFAULT_MIN_POWER_W = 100.0
DEFAULT_MAX_COP = 10.0
DEFAULT_FLUID_HEAT_CAPACITY = 1.163
DEFAULT_WATER_TEMP_COMPENSATION = True
DEFAULT_MAX_DT_SECONDS = 600
DEFAULT_GAS_PRICE_PER_M3 = 1.30
DEFAULT_REFERENCE_MODEL = "daikin_altherma_3_8"
GAS_USEFUL_KWH_PER_M3 = 8.8
MIN_VALID_COP = 0.1

# Phase 0/1: Central Write Layer, Shadow Mode & Heating Curve Autotuner (#18, #19)
CONF_CONTROL_MODE = "control_mode"
CONF_DAIKIN_OFFSET_ENTITY = "daikin_offset_entity"
CONF_SOLAR_RADIATION_ENTITY = "solar_radiation_entity"
CONF_GRID_POWER_ENTITY = "grid_power_entity"
CONF_GRID_EXPORT_ENTITY = "grid_export_entity"
CONF_PV_POWER_ENTITY = "pv_power_entity"
CONF_EV_POWER_ENTITY = "ev_power_entity"
CONF_EV_STATUS_ENTITY = "ev_status_entity"
CONF_WEATHER_ENTITY = "weather_entity"
CONF_HOLIDAY_ENTITY = "holiday_entity"
CONF_EV_PHASE_MODE = "ev_phase_mode"
CONF_EV_MIN_SURPLUS_W = "ev_min_surplus_w"
CONF_PV_PRIORITY = "pv_priority"
CONF_CURVE_T1_OUT = "curve_t1_out"
CONF_CURVE_T1_SUP = "curve_t1_sup"
CONF_CURVE_T2_OUT = "curve_t2_out"
CONF_CURVE_T2_SUP = "curve_t2_sup"

DEFAULT_CONTROL_MODE = "shadow"
DEFAULT_EV_PHASE_MODE = "auto_1_3"
DEFAULT_EV_MIN_SURPLUS_W = 4100.0
DEFAULT_PV_PRIORITY = "dhw_first"
DEFAULT_CURVE_T1_OUT = -5.0
DEFAULT_CURVE_T1_SUP = 40.0
DEFAULT_CURVE_T2_OUT = 19.0
DEFAULT_CURVE_T2_SUP = 25.0

MIN_EFFECTIVE_OFFSET_C = -3.5
MAX_EFFECTIVE_OFFSET_C = 3.5
MIN_AUTOTUNER_OFFSET_C = -3.0
MAX_AUTOTUNER_OFFSET_C = 3.0
AUTOTUNER_STEP_C = 0.5
AUTOTUNER_MIN_CLEAN_HOURS = 8
CLEAN_HOUR_MAX_SOLAR_W_M2 = 100.0
CLEAN_HOUR_MAX_OUTSIDE_SPREAD_C = 2.0
MODE_HOLD_SECONDS = 1800
EV_DHW_LOCKOUT_SECONDS = 1200

MAX_RECENT_SAMPLES = 450
MIN_SAMPLE_INTERVAL_SEC = 180  # 3 min between scatter points

SERVICE_SIMULATE_SAMPLE = "simulate_sample"
SERVICE_BACKFILL_HISTORY = "backfill_history"
SERVICE_EXPORT_REPORT = "export_report"
ATTR_ENTRY_ID = "entry_id"
ATTR_DEVICE_ID = "device_id"
ATTR_DAYS = "days"
ATTR_IMPORT_STATISTICS = "import_statistics"
ATTR_POWER_W = "power_w"
ATTR_BUH_POWER_W = "buh_power_w"
ATTR_THERMAL_POWER_W = "thermal_power_w"
ATTR_FLOW_L_MIN = "flow_l_min"
ATTR_SUPPLY_TEMP_C = "supply_temp_c"
ATTR_RETURN_TEMP_C = "return_temp_c"
ATTR_DURATION_SECONDS = "duration_seconds"
ATTR_MODE = "mode"
