"""Constants for the COP Monitor integration."""

from homeassistant.const import Platform

DOMAIN = "cop_monitor"
CARD_VERSION = "3.2.0"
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
