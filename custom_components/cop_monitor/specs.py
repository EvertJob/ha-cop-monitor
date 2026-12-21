"""Reference heat pump specifications database (EN 14511 / EN 14825 W35 curves)."""

from __future__ import annotations

from typing import TypedDict


class HeatPumpSpec(TypedDict):
    """Reference curve definition for a heat pump model."""

    label: str
    # Points: outside_temp_c -> (nominal_cop_w35, max_thermal_kw_w35)
    points: dict[int, tuple[float, float]]


HEAT_PUMP_SPECS: dict[str, HeatPumpSpec] = {
    "daikin_altherma_3_4": {
        "label": "Daikin Altherma 3 (4 kW · W35)",
        "points": {
            -10: (2.70, 3.6),
            -7: (3.10, 4.0),
            2: (4.10, 4.4),
            7: (5.10, 4.6),
            12: (5.80, 4.8),
            15: (6.30, 5.0),
        },
    },
    "daikin_altherma_3_6": {
        "label": "Daikin Altherma 3 (6 kW · W35)",
        "points": {
            -10: (2.75, 5.2),
            -7: (3.15, 5.6),
            2: (4.05, 6.0),
            7: (4.85, 6.2),
            12: (5.65, 6.5),
            15: (6.15, 6.8),
        },
    },
    "daikin_altherma_3_8": {
        "label": "Daikin Altherma 3 (8 kW · W35)",
        "points": {
            -10: (2.70, 6.4),
            -7: (3.05, 7.0),
            2: (3.95, 7.5),
            7: (4.60, 8.0),
            12: (5.45, 8.4),
            15: (5.95, 8.8),
        },
    },
    "daikin_ehvx08s23ej6v": {
        "label": "Daikin Altherma 3 R F (EHVX08S23EJ6V · 8 kW · W35)",
        "points": {
            -10: (2.45, 6.50),
            -7: (2.74, 7.28),
            2: (3.50, 7.80),
            7: (4.60, 7.50),
            12: (5.30, 8.00),
            15: (5.80, 8.30),
        },
    },
    "daikin_altherma_3_11": {
        "label": "Daikin Altherma 3 H HT (11–14 kW · W35)",
        "points": {
            -10: (2.80, 9.8),
            -7: (3.15, 10.8),
            2: (4.00, 11.5),
            7: (4.80, 12.2),
            12: (5.55, 13.0),
            15: (6.00, 13.5),
        },
    },
    "daikin_altherma_3_16": {
        "label": "Daikin Altherma 3 H HT (16 kW · W35)",
        "points": {
            -10: (2.75, 13.2),
            -7: (3.05, 14.5),
            2: (3.90, 15.5),
            7: (4.65, 16.0),
            12: (5.40, 16.5),
            15: (5.85, 17.0),
        },
    },
    "generic_w35": {
        "label": "Algemene Lucht-Water richtlijn (W35)",
        "points": {
            -10: (2.60, 5.5),
            -7: (3.00, 6.0),
            2: (3.90, 6.5),
            7: (4.60, 7.0),
            12: (5.40, 7.5),
            15: (5.90, 7.8),
        },
    },
    "none": {
        "label": "Geen referentiecurve",
        "points": {},
    },
}


def interpolate_spec(
    model_key: str, outside_temp_c: float
) -> tuple[float | None, float | None]:
    """Linearly interpolate reference (COP, max_kW) at a given outside temperature."""
    spec = HEAT_PUMP_SPECS.get(model_key)
    if not spec or not spec["points"]:
        return None, None

    pts = sorted(spec["points"].items())
    if outside_temp_c <= pts[0][0]:
        return pts[0][1]
    if outside_temp_c >= pts[-1][0]:
        return pts[-1][1]

    for i in range(len(pts) - 1):
        t0, (cop0, kw0) = pts[i]
        t1, (cop1, kw1) = pts[i + 1]
        if t0 <= outside_temp_c <= t1:
            ratio = (outside_temp_c - t0) / (t1 - t0)
            return (
                round(cop0 + ratio * (cop1 - cop0), 2),
                round(kw0 + ratio * (kw1 - kw0), 2),
            )
    return None, None


def get_spec_curve(model_key: str) -> list[dict[str, float]]:
    """Return reference curve points as a JSON-serializable list."""
    spec = HEAT_PUMP_SPECS.get(model_key)
    if not spec or not spec["points"]:
        return []
    return [
        {"temp": float(t), "cop": cop, "max_kw": kw}
        for t, (cop, kw) in sorted(spec["points"].items())
    ]
