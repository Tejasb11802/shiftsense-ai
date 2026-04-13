"""
ShiftSense Industrial Data
Two things live here:

1. ASSET_KNOWLEDGE — our mini version of Cognite's Industrial Knowledge Graph.
   In real Cognite CDF, this lives in a graph database. Here it's a Python dict.
   Contains: asset specs, normal operating ranges, maintenance history, known failure modes.

2. generate_shift_data() — simulates 8 hours of sensor readings for a chosen scenario.
   In real Cognite, this streams from OT systems (PLCs, SCADA, historians).
   Here we generate realistic fake data with numpy.
"""

import numpy as np
import pandas as pd

ASSET_KNOWLEDGE = {
    "Compressor C-201": {
        "asset_id": "C-201",
        "type": "Centrifugal Compressor",
        "location": "Plant B — Section 4",
        "service": "Natural gas compression — inlet to processing unit",
        "installation_year": 2014,
        "last_major_overhaul": "2022-08-15",
        "next_scheduled_maintenance": "2026-08-15",
        "operating_hours_since_overhaul": 14200,
        "normal_ranges": {
            "vibration_mm_s": (0.2, 2.5),
            "temperature_c": (55, 80),
            "pressure_bar": (12, 16),
            "motor_current_a": (42, 58),
        },
        "alarm_limits": {
            "vibration_mm_s": {"warning": 2.5, "trip": 3.5},
            "temperature_c": {"warning": 85, "trip": 95},
            "pressure_bar": {"low_warning": 11, "high_warning": 17},
        },
        "known_failure_modes": [
            {"mode": "Bearing wear", "iso14224_code": "BRG-001",
             "symptoms": "Progressive vibration increase, especially at running frequency",
             "typical_onset": "Gradual over weeks", "mtbf_hours": 25000},
            {"mode": "Seal degradation", "iso14224_code": "SEL-002",
             "symptoms": "Gas leak, pressure drop, temperature rise near seal face",
             "typical_onset": "Sudden or gradual", "mtbf_hours": 18000},
            {"mode": "Impeller fouling", "iso14224_code": "IMP-003",
             "symptoms": "Reduced flow, increased power draw, mild vibration increase",
             "typical_onset": "Gradual over months", "mtbf_hours": 12000},
            {"mode": "Misalignment", "iso14224_code": "ALN-004",
             "symptoms": "High vibration at 2x running frequency, bearing temp increase",
             "typical_onset": "After maintenance work", "mtbf_hours": 8000},
        ],
        "recent_work_orders": [
            {"date": "2025-11-10", "type": "Lube oil filter replacement", "result": "Normal"},
            {"date": "2025-09-02", "type": "Vibration measurement", "result": "Within limits — 1.8 mm/s"},
            {"date": "2025-06-15", "type": "Coupling inspection", "result": "Slight wear noted, monitored"},
        ],
        "shift_notes_context": "Unit has been running continuously for 47 days. Operator noted slight increase in vibration during last week's readings but within alarm limits.",
    },

    "Heat Exchanger HX-12": {
        "asset_id": "HX-12",
        "type": "Shell and Tube Heat Exchanger",
        "location": "Plant A — Cooling Loop",
        "service": "Cooling water for primary reactor loop",
        "installation_year": 2018,
        "last_major_overhaul": "2024-03-20",
        "next_scheduled_maintenance": "2026-03-20",
        "operating_hours_since_overhaul": 5800,
        "normal_ranges": {
            "inlet_temp_c": (40, 50),
            "outlet_temp_c": (24, 32),
            "flow_rate_lpm": (100, 140),
            "differential_pressure_bar": (0.3, 0.8),
        },
        "alarm_limits": {
            "outlet_temp_c": {"warning": 35, "trip": 42},
            "differential_pressure_bar": {"high_warning": 1.2},
            "flow_rate_lpm": {"low_warning": 85},
        },
        "known_failure_modes": [
            {"mode": "Tube fouling", "iso14224_code": "FUL-001",
             "symptoms": "Rising outlet temp, increasing differential pressure, reduced flow",
             "typical_onset": "Gradual over months", "mtbf_hours": 8760},
            {"mode": "Tube leak", "iso14224_code": "LEK-002",
             "symptoms": "Cross-contamination, pressure fluctuations, sudden flow changes",
             "typical_onset": "Often sudden", "mtbf_hours": 35000},
            {"mode": "Pump cavitation", "iso14224_code": "CIT-003",
             "symptoms": "Noise, vibration, erratic flow, outlet temp rising",
             "typical_onset": "Intermittent", "mtbf_hours": 15000},
        ],
        "recent_work_orders": [
            {"date": "2025-12-01", "type": "Chemical cleaning", "result": "Fouling factor improved"},
            {"date": "2025-10-15", "type": "Flow meter calibration", "result": "Calibration OK"},
        ],
        "shift_notes_context": "Unit cleaned 5 months ago. Outlet temperature has been creeping up slowly since last month. Maintenance aware.",
    },

    "Turbine TG-3": {
        "asset_id": "TG-3",
        "type": "Gas Turbine Generator",
        "location": "Power Block — Grid Sync Zone A",
        "service": "50 MW electricity generation",
        "installation_year": 2011,
        "last_major_overhaul": "2023-06-01",
        "next_scheduled_maintenance": "2027-06-01",
        "operating_hours_since_overhaul": 19500,
        "normal_ranges": {
            "vibration_mm_s": (0.2, 1.8),
            "bearing_temp_c": (60, 82),
            "exhaust_temp_c": (480, 560),
            "shaft_rpm": (3580, 3620),
        },
        "alarm_limits": {
            "vibration_mm_s": {"warning": 2.5, "trip": 3.5},
            "bearing_temp_c": {"warning": 85, "trip": 95},
            "exhaust_temp_c": {"high_warning": 580, "trip": 620},
        },
        "known_failure_modes": [
            {"mode": "Hot section degradation", "iso14224_code": "HOT-001",
             "symptoms": "Rising exhaust temp, efficiency drop, increased fuel consumption",
             "typical_onset": "Gradual over thousands of hours", "mtbf_hours": 20000},
            {"mode": "Bearing failure", "iso14224_code": "BRG-002",
             "symptoms": "Vibration spike, bearing temp rise, oil pressure fluctuation",
             "typical_onset": "Often rapid", "mtbf_hours": 30000},
            {"mode": "Compressor fouling", "iso14224_code": "FUL-003",
             "symptoms": "Reduced output, higher fuel-to-power ratio, slight vibration increase",
             "typical_onset": "Gradual", "mtbf_hours": 4000},
        ],
        "recent_work_orders": [
            {"date": "2025-11-20", "type": "Compressor wash online", "result": "Output recovered +2%"},
            {"date": "2025-08-10", "type": "Vibration survey", "result": "1.4 mm/s — normal"},
        ],
        "shift_notes_context": "Turbine approaching 20,000 hours since last major overhaul. Hot section inspection due at 20,000 hours. Operations team monitoring exhaust temp closely.",
    },
}

SCENARIOS = {
    "Normal operation": {
        "description": "All parameters within normal operating range throughout shift.",
        "asset": "Compressor C-201",
    },
    "Pre-alarm early warning (no alarms fired yet)": {
        "description": "Readings look normal to a rule-based system — all under alarm limits. But the rate-of-change pattern matches early bearing wear. This is what LLM-native detection catches that threshold rules miss.",
        "asset": "Compressor C-201",
    },
    "Bearing wear — vibration spike": {
        "description": "Compressor showing progressive vibration increase. Classic bearing wear signature.",
        "asset": "Compressor C-201",
    },
    "Heat exchanger fouling — temperature creep": {
        "description": "HX-12 outlet temperature gradually rising. Differential pressure also increasing.",
        "asset": "Heat Exchanger HX-12",
    },
    "Turbine — multi-parameter alarm": {
        "description": "Turbine TG-3 showing simultaneous vibration and bearing temp rise. High severity.",
        "asset": "Turbine TG-3",
    },
}


def generate_shift_data(scenario_name: str) -> tuple[pd.DataFrame, dict]:
    rng = np.random.default_rng(42)
    timestamps = pd.date_range("2025-04-08 06:00", periods=32, freq="15min")
    asset_name = SCENARIOS[scenario_name]["asset"]
    asset = ASSET_KNOWLEDGE[asset_name]

    if scenario_name == "Normal operation":
        vibration = rng.normal(1.2, 0.08, 32).clip(0.2, 2.4)
        temperature = rng.normal(68, 0.8, 32).clip(55, 80)
        pressure = rng.normal(14.2, 0.15, 32).clip(12, 16)
        current = rng.normal(50, 0.6, 32).clip(42, 58)
        df = pd.DataFrame({"timestamp": timestamps, "vibration_mm_s": vibration,
                           "temperature_c": temperature, "pressure_bar": pressure,
                           "motor_current_a": current})

    elif scenario_name == "Pre-alarm early warning (no alarms fired yet)":
        vib = np.array([
            1.10, 1.12, 1.11, 1.13, 1.15, 1.14, 1.16, 1.18,
            1.19, 1.22, 1.21, 1.24, 1.26, 1.25, 1.28, 1.31,
            1.33, 1.37, 1.36, 1.40, 1.43, 1.45, 1.48, 1.52,
            1.56, 1.61, 1.65, 1.70, 1.76, 1.82, 1.89, 1.97,
        ]) + rng.normal(0, 0.02, 32)
        temperature = rng.normal(71, 0.7, 32).clip(55, 80)
        temperature[-8:] += np.linspace(0, 2.5, 8)
        pressure = rng.normal(14.1, 0.15, 32).clip(12, 16)
        current = rng.normal(50.5, 0.5, 32).clip(42, 58)
        current[-8:] += np.linspace(0, 1.2, 8)
        df = pd.DataFrame({"timestamp": timestamps, "vibration_mm_s": vib,
                           "temperature_c": temperature, "pressure_bar": pressure,
                           "motor_current_a": current})

    elif scenario_name == "Bearing wear — vibration spike":
        vib_normal = rng.normal(1.4, 0.07, 20)
        vib_rising = np.linspace(1.6, 3.8, 12) + rng.normal(0, 0.12, 12)
        vibration = np.concatenate([vib_normal, vib_rising])
        temperature = rng.normal(70, 0.9, 32).clip(55, 80)
        temperature[-8:] += np.linspace(0, 6, 8)
        pressure = rng.normal(14.1, 0.15, 32).clip(12, 16)
        current = rng.normal(51, 0.7, 32).clip(42, 58)
        df = pd.DataFrame({"timestamp": timestamps, "vibration_mm_s": vibration,
                           "temperature_c": temperature, "pressure_bar": pressure,
                           "motor_current_a": current})

    elif scenario_name == "Heat exchanger fouling — temperature creep":
        inlet = rng.normal(45, 0.4, 32).clip(40, 50)
        outlet = np.linspace(29.5, 36.8, 32) + rng.normal(0, 0.3, 32)
        flow = np.linspace(128, 104, 32) + rng.normal(0, 1.2, 32)
        dp = np.linspace(0.52, 1.18, 32) + rng.normal(0, 0.02, 32)
        df = pd.DataFrame({"timestamp": timestamps, "inlet_temp_c": inlet,
                           "outlet_temp_c": outlet, "flow_rate_lpm": flow,
                           "differential_pressure_bar": dp})

    elif scenario_name == "Turbine — multi-parameter alarm":
        vib_normal = rng.normal(1.1, 0.06, 18)
        vib_rising = np.linspace(1.3, 3.2, 14) + rng.normal(0, 0.1, 14)
        vibration = np.concatenate([vib_normal, vib_rising])
        temp_normal = rng.normal(74, 0.7, 18)
        temp_rising = np.linspace(76, 91, 14) + rng.normal(0, 0.5, 14)
        bearing_temp = np.concatenate([temp_normal, temp_rising])
        exhaust = rng.normal(520, 3.0, 32).clip(480, 560)
        rpm = rng.normal(3600, 2, 32).clip(3580, 3620)
        df = pd.DataFrame({"timestamp": timestamps, "vibration_mm_s": vibration,
                           "bearing_temp_c": bearing_temp, "exhaust_temp_c": exhaust,
                           "shaft_rpm": rpm})

    return df, asset


def summarise_readings(df: pd.DataFrame, asset: dict) -> str:
    lines = ["SENSOR READINGS SUMMARY — 8-hour shift (06:00-14:00)\n"]
    for col in df.columns:
        if col == "timestamp":
            continue
        series = df[col]
        lines.append(
            f"{col}: min={series.min():.2f}, max={series.max():.2f}, "
            f"mean={series.mean():.2f}, last_value={series.iloc[-1]:.2f}"
        )

    lines.append("\nALARM LIMIT CROSSINGS:")
    alarm_limits = asset.get("alarm_limits", {})
    found_alarms = False
    for col in df.columns:
        if col == "timestamp":
            continue
        col_limits = alarm_limits.get(col, {})
        for limit_name, limit_val in col_limits.items():
            if "high" in limit_name or ("warning" in limit_name and "low" not in limit_name) or limit_name == "trip":
                crossings = (df[col] > limit_val).sum()
                if crossings > 0:
                    found_alarms = True
                    lines.append(f"  {col} exceeded {limit_name} ({limit_val}) — {crossings} readings")
            if "low" in limit_name:
                crossings = (df[col] < limit_val).sum()
                if crossings > 0:
                    found_alarms = True
                    lines.append(f"  {col} below {limit_name} ({limit_val}) — {crossings} readings")
    if not found_alarms:
        lines.append("  None — all readings within limits")

    lines.append("\nTREND DIRECTION (last 8 vs first 8 readings):")
    for col in df.columns:
        if col == "timestamp":
            continue
        first_avg = df[col].iloc[:8].mean()
        last_avg = df[col].iloc[-8:].mean()
        pct_change = ((last_avg - first_avg) / first_avg) * 100
        direction = "rising" if pct_change > 2 else ("falling" if pct_change < -2 else "stable")
        lines.append(f"  {col}: {direction} ({pct_change:+.1f}%)")

    return "\n".join(lines)