"""
ShiftSense Pipeline — Mock mode (no API key needed).
Results are pre-crafted to be realistic and demo-ready.
The architecture is identical to the real version — same StateGraph,
same 3 agents, same state passing. Only the LLM calls are replaced
with realistic hardcoded outputs.
"""

from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END


class ShiftState(TypedDict):
    scenario_name: str
    asset_name: str
    sensor_summary: str
    asset_knowledge: dict
    anomalies: Optional[dict]
    root_cause: Optional[dict]
    shift_report: Optional[str]
    work_order: Optional[dict]
    steps_log: list


# ── Pre-crafted results per scenario ─────────────────────────────────────────

MOCK_ANOMALIES = {
    "Normal operation": {
        "early_warnings": [],
        "alarm_events": [],
        "asset_condition": "NORMAL",
        "detection_mode": "NORMAL",
        "health_trajectory": "stable",
        "analyst_summary": "All four sensors held within normal operating ranges throughout the 8-hour shift. Vibration stable at 1.2 mm/s mean, temperature steady at 68°C, pressure nominal. No degradation signatures detected. Asset in good health.",
    },

    "Pre-alarm early warning (no alarms fired yet)": {
        "early_warnings": [
            {
                "sensor": "vibration_mm_s",
                "pattern_type": "rate_of_change_increase",
                "pattern_description": "Vibration started at 1.10 mm/s and reached 1.97 mm/s by end of shift. All readings remain under the 2.5 mm/s warning limit — but the rate of increase itself is accelerating. The gap between each reading is growing, not staying constant.",
                "matched_failure_signature": "Bearing wear",
                "iso14224_code": "BRG-001",
                "alarm_crossed": False,
                "pre_alarm_detection": True,
                "estimated_weeks_to_alarm": 2,
                "confidence": "HIGH",
                "reasoning": "A bearing wear signature shows gradual vibration increase that starts slow and accelerates as the bearing surface degrades. The vibration curve here — 1.10 to 1.97 over 8 hours with increasing slope — matches this pattern precisely. At the current rate of acceleration, the 2.5 mm/s warning limit will be crossed in approximately 2 weeks.",
            },
            {
                "sensor": "motor_current_a",
                "pattern_type": "gradual_rise",
                "pattern_description": "Motor current rose from 50.5A baseline to 51.7A in the final 2 hours of the shift. A motor drawing more current than usual indicates increased mechanical resistance — consistent with bearing friction.",
                "matched_failure_signature": "Bearing wear",
                "iso14224_code": "BRG-001",
                "alarm_crossed": False,
                "pre_alarm_detection": True,
                "estimated_weeks_to_alarm": 3,
                "confidence": "MEDIUM",
                "reasoning": "Increased current draw correlates with the vibration rise. As bearing surfaces wear, friction increases, requiring the motor to work harder. This secondary confirmation strengthens the bearing wear hypothesis.",
            },
        ],
        "alarm_events": [],
        "asset_condition": "EARLY_WARNING",
        "detection_mode": "PRE_ALARM_EARLY_WARNING",
        "health_trajectory": "accelerating",
        "analyst_summary": "No alarms have fired — a rule-based threshold system would show green across the board. However, LLM pattern analysis has identified an accelerating vibration signature matching early-stage bearing wear. At the current trajectory, the warning limit will be crossed in approximately 2 weeks. This window allows planned maintenance rather than emergency shutdown.",
    },

    "Bearing wear — vibration spike": {
        "early_warnings": [
            {
                "sensor": "vibration_mm_s",
                "pattern_type": "gradual_rise",
                "pattern_description": "Vibration crossed the 2.5 mm/s warning limit at approximately 11:15 and reached a peak of 3.8 mm/s by end of shift, approaching the 3.5 mm/s trip threshold.",
                "matched_failure_signature": "Bearing wear",
                "iso14224_code": "BRG-001",
                "alarm_crossed": True,
                "pre_alarm_detection": False,
                "estimated_weeks_to_alarm": None,
                "confidence": "HIGH",
                "reasoning": "Classic bearing wear pattern — gradual vibration increase over multiple hours followed by acceleration. Peak value of 3.8 mm/s is within 8% of the trip setpoint.",
            },
        ],
        "alarm_events": [
            {
                "sensor": "vibration_mm_s",
                "peak_value": 3.8,
                "limit_crossed": "warning",
                "first_crossing_time": "11:15",
            }
        ],
        "asset_condition": "ABNORMAL",
        "detection_mode": "ALARM_REACTIVE",
        "health_trajectory": "critical",
        "analyst_summary": "Vibration alarm active. Peak reading of 3.8 mm/s is close to the 3.5 mm/s trip threshold. Bearing wear is the primary diagnosis. Immediate controlled shutdown and inspection recommended before the unit trips automatically.",
    },

    "Heat exchanger fouling — temperature creep": {
        "early_warnings": [
            {
                "sensor": "outlet_temp_c",
                "pattern_type": "gradual_rise",
                "pattern_description": "Outlet temperature rose steadily from 29.5°C to 36.8°C over the 8-hour shift. Warning limit is 35°C — crossed at approximately 12:30.",
                "matched_failure_signature": "Tube fouling",
                "iso14224_code": "FUL-001",
                "alarm_crossed": True,
                "pre_alarm_detection": False,
                "estimated_weeks_to_alarm": None,
                "confidence": "HIGH",
                "reasoning": "Steady outlet temperature rise combined with increasing differential pressure and falling flow rate is the classic fouling signature. Heat transfer efficiency is degrading as deposits build up on tube surfaces.",
            },
        ],
        "alarm_events": [
            {
                "sensor": "outlet_temp_c",
                "peak_value": 36.8,
                "limit_crossed": "warning",
                "first_crossing_time": "12:30",
            }
        ],
        "asset_condition": "DEGRADING",
        "detection_mode": "ALARM_REACTIVE",
        "health_trajectory": "slowly_degrading",
        "analyst_summary": "Outlet temperature warning active at 36.8°C. Differential pressure rising and flow rate falling — all three parameters together confirm progressive tube fouling. Chemical cleaning should be scheduled within 1 week.",
    },

    "Turbine — multi-parameter alarm": {
        "early_warnings": [
            {
                "sensor": "vibration_mm_s",
                "pattern_type": "gradual_rise",
                "pattern_description": "Vibration rose from 1.1 mm/s to 3.2 mm/s, crossing the 2.5 mm/s warning limit at approximately 11:30.",
                "matched_failure_signature": "Bearing failure",
                "iso14224_code": "BRG-002",
                "alarm_crossed": True,
                "pre_alarm_detection": False,
                "estimated_weeks_to_alarm": None,
                "confidence": "HIGH",
                "reasoning": "Simultaneous vibration and bearing temperature rise is the hallmark of accelerating bearing degradation. The rate of increase is faster than typical gradual wear — possible lubrication failure.",
            },
            {
                "sensor": "bearing_temp_c",
                "pattern_type": "gradual_rise",
                "pattern_description": "Bearing temperature rose from 74°C baseline to 91°C, crossing the 85°C warning limit at approximately 12:00.",
                "matched_failure_signature": "Bearing failure",
                "iso14224_code": "BRG-002",
                "alarm_crossed": True,
                "pre_alarm_detection": False,
                "estimated_weeks_to_alarm": None,
                "confidence": "HIGH",
                "reasoning": "Temperature of 91°C is within 4°C of the 95°C trip setpoint. Combined with high vibration this is a critical multi-parameter alarm situation.",
            },
        ],
        "alarm_events": [
            {"sensor": "vibration_mm_s", "peak_value": 3.2, "limit_crossed": "warning", "first_crossing_time": "11:30"},
            {"sensor": "bearing_temp_c", "peak_value": 91.0, "limit_crossed": "warning", "first_crossing_time": "12:00"},
        ],
        "asset_condition": "CRITICAL",
        "detection_mode": "ALARM_REACTIVE",
        "health_trajectory": "critical",
        "analyst_summary": "CRITICAL: Two simultaneous alarms active — vibration at 3.2 mm/s and bearing temperature at 91°C. Both are approaching trip setpoints. Immediate controlled shutdown required. Do not continue operation.",
    },
}

MOCK_RCA = {
    "Normal operation": {
        "primary_root_cause": "No fault detected",
        "iso14224_code": "N/A",
        "confidence": "HIGH",
        "confidence_reasoning": "All sensor readings were within normal operating ranges throughout the shift with no anomalous trends.",
        "cause_map": {
            "failure_symptom": "None detected",
            "failure_mode": "None",
            "failure_mechanism": "None",
            "root_cause": "Asset operating normally",
            "contributing_factors": ["Regular maintenance up to date", "Operating within design parameters"],
        },
        "supporting_evidence": ["Vibration stable at 1.2 mm/s", "Temperature steady at 68°C", "No alarm crossings"],
        "differential_diagnoses": [],
        "time_to_failure_estimate": "No failure anticipated within normal maintenance interval",
        "risk_level": "LOW",
        "recommended_inspection": "Continue standard monitoring. Next scheduled inspection per maintenance calendar.",
    },

    "Pre-alarm early warning (no alarms fired yet)": {
        "primary_root_cause": "Early-stage bearing wear on main or auxiliary bearing",
        "iso14224_code": "BRG-001",
        "confidence": "HIGH",
        "confidence_reasoning": "The accelerating vibration curve combined with corroborating motor current increase and 14,200 operating hours since last overhaul — approaching the MTBF of 25,000 hours — all point strongly to early bearing degradation. The pattern matches bearing wear signatures documented in ISO 14224 for centrifugal compressors.",
        "cause_map": {
            "failure_symptom": "Gradually accelerating vibration, slight motor current rise",
            "failure_mode": "Bearing surface degradation",
            "failure_mechanism": "Rolling element fatigue — micro-pitting of bearing race surface under cyclic load",
            "root_cause": "Normal wear accumulation at 14,200 operating hours; lubrication film thinning under continuous 47-day operation",
            "contributing_factors": [
                "47 consecutive days of operation without shutdown",
                "Coupling wear noted in June 2025 inspection — may be transmitting additional vibration",
            ],
        },
        "supporting_evidence": [
            "Vibration acceleration from 1.10 to 1.97 mm/s with increasing slope — matches bearing wear onset",
            "Motor current rise of +1.2A in final 2 hours — indicates increased mechanical friction",
            "14,200 operating hours — within the wear initiation zone for this bearing type",
            "Previous inspection (Sep 2025) recorded 1.8 mm/s — current readings show progression",
        ],
        "differential_diagnoses": [
            {"cause": "Misalignment", "ruled_out_because": "No maintenance work performed recently that would cause misalignment; pattern is gradual not sudden"},
            {"cause": "Impeller fouling", "ruled_out_because": "Fouling typically shows flow reduction and pressure changes — pressure is stable here"},
            {"cause": "Seal degradation", "ruled_out_because": "No pressure drop or temperature spike at seal face locations"},
        ],
        "time_to_failure_estimate": "Approximately 2-3 weeks to warning alarm crossing at current acceleration rate. 4-6 weeks to potential trip if unaddressed.",
        "risk_level": "MEDIUM",
        "recommended_inspection": "Vibration spectrum (FFT) analysis to confirm bearing wear frequency signature. Oil sample for metallic particle analysis. Visual inspection of coupling and bearing housing.",
    },

    "Bearing wear — vibration spike": {
        "primary_root_cause": "Advanced bearing wear — immediate intervention required",
        "iso14224_code": "BRG-001",
        "confidence": "HIGH",
        "confidence_reasoning": "Vibration at 3.8 mm/s with alarm active and temperature rising confirms bearing in late-stage degradation.",
        "cause_map": {
            "failure_symptom": "Vibration alarm at 3.8 mm/s, temperature rising",
            "failure_mode": "Bearing surface failure",
            "failure_mechanism": "Spalling of bearing race — large metal fragments in oil",
            "root_cause": "Fatigue failure after extended operation beyond optimal maintenance interval",
            "contributing_factors": ["14,200 hours since overhaul", "Previous coupling wear not addressed"],
        },
        "supporting_evidence": ["Peak vibration 3.8 mm/s — 52% above warning limit", "Temperature rise of 6°C in final hour"],
        "differential_diagnoses": [
            {"cause": "Misalignment", "ruled_out_because": "Pattern is gradual onset, not sudden post-maintenance spike"},
        ],
        "time_to_failure_estimate": "Hours to days without intervention. Trip likely if vibration continues to rise.",
        "risk_level": "HIGH",
        "recommended_inspection": "Immediate controlled shutdown. Full bearing inspection. Oil analysis for metallic particles.",
    },

    "Heat exchanger fouling — temperature creep": {
        "primary_root_cause": "Progressive tube fouling reducing heat transfer efficiency",
        "iso14224_code": "FUL-001",
        "confidence": "HIGH",
        "confidence_reasoning": "All three fouling indicators present simultaneously: rising outlet temp, increasing differential pressure, falling flow rate.",
        "cause_map": {
            "failure_symptom": "Outlet temp 36.8°C (warning at 35°C), rising differential pressure",
            "failure_mode": "Reduced heat transfer",
            "failure_mechanism": "Mineral/biological deposit accumulation on tube inner surfaces",
            "root_cause": "5 months since last chemical cleaning — deposits rebuilding",
            "contributing_factors": ["Cooling water quality", "Time since last cleaning (Dec 2025)"],
        },
        "supporting_evidence": ["Outlet temp rise from 29.5 to 36.8°C", "Differential pressure rise from 0.52 to 1.18 bar", "Flow rate drop from 128 to 104 L/min"],
        "differential_diagnoses": [
            {"cause": "Tube leak", "ruled_out_because": "No sudden pressure change; gradual consistent trend rules out leak"},
        ],
        "time_to_failure_estimate": "1-2 weeks before outlet temperature approaches trip limit of 42°C if untreated.",
        "risk_level": "MEDIUM",
        "recommended_inspection": "Schedule chemical cleaning within 7 days. Check cooling water treatment dosing rates.",
    },

    "Turbine — multi-parameter alarm": {
        "primary_root_cause": "Accelerated bearing failure — possible lubrication system issue",
        "iso14224_code": "BRG-002",
        "confidence": "HIGH",
        "confidence_reasoning": "Simultaneous vibration and bearing temperature alarms with rapid onset strongly indicate bearing failure, potentially accelerated by lubrication degradation.",
        "cause_map": {
            "failure_symptom": "Vibration 3.2 mm/s + bearing temp 91°C simultaneously",
            "failure_mode": "Bearing failure",
            "failure_mechanism": "Lubrication film breakdown leading to metal-to-metal contact and heat generation",
            "root_cause": "Lube oil degradation or flow restriction after 19,500 operating hours",
            "contributing_factors": ["19,500 hours — approaching major overhaul interval", "Simultaneous multi-parameter deviation suggests systemic issue"],
        },
        "supporting_evidence": ["Vibration at 3.2 mm/s — 28% above warning", "Bearing temp at 91°C — 6°C from trip", "Rapid rate of change for both parameters"],
        "differential_diagnoses": [
            {"cause": "Hot section degradation", "ruled_out_because": "Exhaust temperature is stable — rules out combustion-side issue"},
        ],
        "time_to_failure_estimate": "IMMEDIATE. Trip expected within hours if operation continues.",
        "risk_level": "CRITICAL",
        "recommended_inspection": "IMMEDIATE CONTROLLED SHUTDOWN. Do not operate. Full bearing and lube oil system inspection before restart.",
    },
}

MOCK_REPORTS = {
    "Normal operation": """---
SHIFT HANDOVER REPORT
Asset: Centrifugal Compressor — C-201
Location: Plant B — Section 4
Shift: Day Shift | 06:00 - 14:00 | Normal operation
Prepared by: ShiftSense AI

1. SHIFT OVERVIEW
Uneventful shift with all parameters operating within normal ranges throughout. No alarms,
no anomalies, no operator interventions required. Asset performed as expected.

2. ASSET CONDITION AT END OF SHIFT
Condition: NORMAL
Vibration 1.2 mm/s, temperature 68°C, pressure 14.2 bar, motor current 50A — all nominal.

3. ANOMALIES DETECTED
None detected during this shift.

4. ROOT CAUSE ANALYSIS FINDING
Primary cause: No fault detected | ISO 14224 code: N/A | Confidence: HIGH
No RCA required. Asset operating within all design parameters.

5. ACTIONS TAKEN THIS SHIFT
No corrective actions required or taken.

6. HANDOVER INSTRUCTIONS FOR INCOMING SHIFT
Continue standard monitoring at normal intervals. No special watch items.
Next scheduled lube oil check due in 3 days per maintenance calendar.

7. ESCALATION STATUS
No escalation required. No notifications sent.
---""",

    "Pre-alarm early warning (no alarms fired yet)": """---
SHIFT HANDOVER REPORT
Asset: Centrifugal Compressor — C-201
Location: Plant B — Section 4
Shift: Day Shift | 06:00 - 14:00 | Pre-alarm early warning
Prepared by: ShiftSense AI

1. SHIFT OVERVIEW
No alarms fired during this shift — all readings remained within limits. However, ShiftSense AI
detected an accelerating vibration trend matching early bearing wear. This would not have been
caught by standard threshold monitoring. Estimated 2 weeks before warning alarm is reached.

2. ASSET CONDITION AT END OF SHIFT
Condition: EARLY_WARNING
Vibration ended at 1.97 mm/s (limit: 2.5 mm/s). The rate of increase is accelerating,
not linear. Motor current also slightly elevated in final 2 hours.

3. ANOMALIES DETECTED
- vibration_mm_s: Accelerating rise from 1.10 to 1.97 mm/s. Pre-alarm detection — no limit crossed.
  Pattern matches early bearing wear (BRG-001). Est. 2 weeks to warning alarm.
- motor_current_a: Slight rise +1.2A in final 2 hours. Corroborates bearing friction increase.

4. ROOT CAUSE ANALYSIS FINDING
Primary cause: Early-stage bearing wear — main or auxiliary bearing
ISO 14224 code: BRG-001 | Confidence: HIGH
Accelerating vibration curve at 14,200 operating hours matches bearing wear onset per ISO 14224.
Previous coupling wear (Jun 2025) may be a contributing factor. Oil sample and FFT analysis
recommended to confirm before scheduling maintenance.

5. ACTIONS TAKEN THIS SHIFT
Increased manual vibration monitoring frequency to every 2 hours for remainder of shift.
Maintenance team notified verbally of developing trend.

6. HANDOVER INSTRUCTIONS FOR INCOMING SHIFT
- Monitor vibration every 2 hours minimum — log each reading manually
- If vibration exceeds 2.2 mm/s at any reading, notify maintenance immediately (do not wait for alarm)
- Request FFT spectrum analysis from reliability team within 48 hours
- Do NOT reset or clear any monitoring without engineering approval

7. ESCALATION STATUS
Maintenance supervisor notified at 13:45. Reliability engineer to be contacted first thing
next business day to schedule FFT analysis and bearing inspection planning.
---""",

    "Bearing wear — vibration spike": """---
SHIFT HANDOVER REPORT
Asset: Centrifugal Compressor — C-201
Location: Plant B — Section 4
Shift: Day Shift | 06:00 - 14:00 | Bearing wear — vibration spike
Prepared by: ShiftSense AI

1. SHIFT OVERVIEW
Vibration warning alarm activated at 11:15 with readings reaching 3.8 mm/s by end of shift.
This is within 8% of the automatic trip setpoint of 3.5 mm/s. Unit remains running but
immediate maintenance intervention is required.

2. ASSET CONDITION AT END OF SHIFT
Condition: ABNORMAL
Vibration alarm active. Peak 3.8 mm/s. Bearing temperature elevated +6°C in final hour.

3. ANOMALIES DETECTED
- vibration_mm_s: Warning alarm active since 11:15. Peak 3.8 mm/s (warning: 2.5, trip: 3.5).
- temperature_c: Rose 6°C in final 2 hours — secondary bearing heat signature.

4. ROOT CAUSE ANALYSIS FINDING
Primary cause: Advanced bearing wear — immediate intervention required
ISO 14224 code: BRG-001 | Confidence: HIGH
Late-stage bearing degradation with spalling likely. Oil will contain metallic particles.
Trip is imminent if vibration continues to rise.

5. ACTIONS TAKEN THIS SHIFT
Load reduced by 15% at 12:00. Maintenance team called at 11:30. Operations manager notified.

6. HANDOVER INSTRUCTIONS FOR INCOMING SHIFT
- WATCH ITEM: If vibration exceeds 3.5 mm/s — initiate controlled shutdown immediately
- Do not increase load under any circumstances
- Maintenance team has been called and is planning inspection
- Have shutdown procedure ready

7. ESCALATION STATUS
Maintenance supervisor called at 11:30. Operations manager notified at 12:15.
P2-Urgent work order raised. Bearing inspection planned for next available window.
---""",

    "Heat exchanger fouling — temperature creep": """---
SHIFT HANDOVER REPORT
Asset: Shell and Tube Heat Exchanger — HX-12
Location: Plant A — Cooling Loop
Shift: Day Shift | 06:00 - 14:00 | Heat exchanger fouling
Prepared by: ShiftSense AI

1. SHIFT OVERVIEW
Outlet temperature warning alarm activated at 12:30 reaching 36.8°C. Differential pressure
simultaneously rising and flow rate falling — consistent pattern of progressive tube fouling.
Chemical cleaning required within 7 days.

2. ASSET CONDITION AT END OF SHIFT
Condition: DEGRADING
Outlet temp 36.8°C (warning: 35°C). Differential pressure 1.18 bar (warning: 1.2 bar).
Flow rate 104 L/min (warning: 85 L/min — still above limit but trending down).

3. ANOMALIES DETECTED
- outlet_temp_c: Warning active since 12:30. Rose from 29.5 to 36.8°C over full shift.
- differential_pressure_bar: Rose from 0.52 to 1.18 bar — approaching warning limit.
- flow_rate_lpm: Fell from 128 to 104 L/min — downward trend.

4. ROOT CAUSE ANALYSIS FINDING
Primary cause: Progressive tube fouling — deposits on heat exchanger tube surfaces
ISO 14224 code: FUL-001 | Confidence: HIGH
All three fouling indicators present. Last cleaned December 2025 — 5 months ago.
Fouling factor has rebuilt to warning-level performance impact.

5. ACTIONS TAKEN THIS SHIFT
Maintenance notified. Chemical cleaning scheduled for review.

6. HANDOVER INSTRUCTIONS FOR INCOMING SHIFT
- Monitor outlet temperature every hour — log readings
- If outlet temperature reaches 40°C, notify operations manager immediately
- Chemical cleaning must be scheduled within 7 days maximum
- Check cooling water treatment dosing rates

7. ESCALATION STATUS
Maintenance planner notified at 13:00. Chemical cleaning work order submitted.
Target cleaning window: within 7 days.
---""",

    "Turbine — multi-parameter alarm": """---
SHIFT HANDOVER REPORT
Asset: Gas Turbine Generator — TG-3
Location: Power Block — Grid Sync Zone A
Shift: Day Shift | 06:00 - 14:00 | Turbine multi-parameter alarm
Prepared by: ShiftSense AI

1. SHIFT OVERVIEW
CRITICAL SHIFT. Two simultaneous alarms activated — vibration warning at 11:30 and bearing
temperature warning at 12:00. Both parameters are approaching their respective trip setpoints.
Controlled shutdown is being planned. Operations leadership has been notified.

2. ASSET CONDITION AT END OF SHIFT
Condition: CRITICAL
Vibration: 3.2 mm/s (warning: 2.5, trip: 3.5). Bearing temp: 91°C (warning: 85, trip: 95).
Both within 10% of automatic trip values.

3. ANOMALIES DETECTED
- vibration_mm_s: Warning active since 11:30. Peak 3.2 mm/s.
- bearing_temp_c: Warning active since 12:00. Peak 91°C — 4°C from trip.

4. ROOT CAUSE ANALYSIS FINDING
Primary cause: Accelerated bearing failure — possible lubrication system issue
ISO 14224 code: BRG-002 | Confidence: HIGH
Simultaneous vibration and temperature rise indicates bearing contact from lube film breakdown.
At 19,500 hours the unit is approaching major overhaul interval. Trip is imminent.

5. ACTIONS TAKEN THIS SHIFT
Load reduced to minimum at 12:30. Grid operator notified of possible supply reduction.
Operations manager and plant manager both notified. Controlled shutdown initiated at 13:45.

6. HANDOVER INSTRUCTIONS FOR INCOMING SHIFT
- UNIT IS SHUTDOWN — DO NOT RESTART without engineering sign-off
- Bearing and lube oil system inspection must be completed before any restart
- Grid operator is aware — alternative generation capacity has been arranged
- All relevant managers have been notified

7. ESCALATION STATUS
Plant manager notified 12:15. Grid operator notified 12:30. Controlled shutdown completed
13:45. P1-Emergency work order raised. Maintenance team on site.
---""",
}

MOCK_WORK_ORDERS = {
    "Normal operation": None,

    "Pre-alarm early warning (no alarms fired yet)": {
        "work_order_type": "Predictive Maintenance",
        "priority": "P3-Scheduled",
        "title": "C-201 Bearing Inspection — Early Warning Detected",
        "description": "ShiftSense AI detected an accelerating vibration pattern matching early-stage bearing wear (BRG-001) on Compressor C-201. No alarms have fired yet — this is a proactive maintenance action with an estimated 2-week window before warning alarm is reached.",
        "specific_tasks": [
            "Perform FFT vibration spectrum analysis to confirm bearing wear frequency signature",
            "Pull oil sample for metallic particle analysis (ICP spectroscopy)",
            "Inspect bearing housing for temperature hot spots using thermal camera",
            "Inspect coupling for wear progression (noted in Jun 2025 inspection)",
            "Check lube oil pressure and flow rate at bearing inlet",
            "Review and update bearing condition in CMMS",
        ],
        "parts_likely_needed": [
            "Radial bearing set — C-201 compatible",
            "Bearing seals and O-rings",
            "Lube oil (top-up quantity)",
            "Coupling insert (if wear has progressed)",
        ],
        "estimated_labor_hours": 8,
        "must_complete_before": "Within 10 days — before warning alarm is expected",
        "safety_precautions": [
            "Isolate and lock out / tag out (LOTO) before any physical inspection",
            "Verify zero energy state before opening bearing housing",
            "Use appropriate PPE — hearing protection, gloves, safety glasses",
            "Confirm gas pressure is vented before opening compressor casing",
        ],
        "iso14224_failure_code": "BRG-001",
    },

    "Bearing wear — vibration spike": {
        "work_order_type": "Corrective Maintenance",
        "priority": "P2-Urgent",
        "title": "C-201 Bearing Replacement — Alarm Active",
        "description": "Vibration alarm active on Compressor C-201 with readings at 3.8 mm/s approaching trip setpoint. Bearing replacement required urgently.",
        "specific_tasks": [
            "Controlled shutdown and LOTO",
            "Oil drain and metallic particle analysis",
            "Full bearing replacement — main and auxiliary",
            "Coupling inspection and replacement if worn",
            "Post-maintenance vibration baseline measurement",
            "Gradual restart with vibration monitoring",
        ],
        "parts_likely_needed": ["Radial bearing set", "Thrust bearing", "Bearing seals", "Coupling insert", "Lube oil full charge"],
        "estimated_labor_hours": 16,
        "must_complete_before": "Within 24 hours",
        "safety_precautions": ["Full LOTO", "Gas isolation and venting", "Confined space procedure if applicable", "Hot work permit if welding required"],
        "iso14224_failure_code": "BRG-001",
    },

    "Heat exchanger fouling — temperature creep": {
        "work_order_type": "Corrective Maintenance",
        "priority": "P3-Scheduled",
        "title": "HX-12 Chemical Cleaning — Fouling Warning Active",
        "description": "Outlet temperature warning active on HX-12. Tube fouling confirmed by three simultaneous indicators. Chemical cleaning required within 7 days.",
        "specific_tasks": [
            "Isolate HX-12 from process loop",
            "Drain and flush with clean water",
            "Circulate chemical cleaning solution (acid clean per procedure)",
            "Flush and neutralise",
            "Inspect tubes for damage after cleaning",
            "Return to service and verify outlet temperature recovery",
        ],
        "parts_likely_needed": ["Chemical cleaning solution", "Neutralising agent", "Replacement gaskets"],
        "estimated_labor_hours": 12,
        "must_complete_before": "Within 7 days",
        "safety_precautions": ["Chemical handling PPE — acid-resistant gloves, face shield", "Ensure adequate ventilation", "Have eyewash station operational"],
        "iso14224_failure_code": "FUL-001",
    },

    "Turbine — multi-parameter alarm": {
        "work_order_type": "Emergency",
        "priority": "P1-Emergency",
        "title": "TG-3 Emergency Bearing Inspection — Unit Shutdown",
        "description": "CRITICAL: TG-3 shutdown due to simultaneous vibration and bearing temperature alarms. Full bearing and lube oil system inspection required before any restart attempt.",
        "specific_tasks": [
            "Confirm controlled shutdown complete and unit at rest",
            "Full LOTO — all energy sources",
            "Drain lube oil and send for metallic particle analysis",
            "Remove bearing housing covers — inspect all bearings",
            "Inspect lube oil supply lines and filters for blockage",
            "Replace all bearings regardless of visual condition",
            "Replace lube oil full charge",
            "Check alignment before reassembly",
            "Gradual restart with continuous monitoring — engineering sign-off required",
        ],
        "parts_likely_needed": ["Full bearing kit — TG-3 compatible", "Lube oil full charge", "Bearing seals", "Lube oil filters", "Alignment shims"],
        "estimated_labor_hours": 48,
        "must_complete_before": "IMMEDIATE — unit already shutdown",
        "safety_precautions": [
            "Full LOTO — electrical, mechanical, fuel gas",
            "Turbine must be confirmed at rest (zero RPM) before any access",
            "Hot surfaces — allow cooling period before inspection",
            "Gas isolation — confirm with gas detection equipment",
            "Engineering sign-off required before restart",
        ],
        "iso14224_failure_code": "BRG-002",
    },
}


# ── Agent functions (same structure, mock outputs) ────────────────────────────

def sensor_analyst_agent(state: ShiftState) -> dict:
    state["steps_log"].append("📡 Agent 1 — Early Warning Agent scanning for pre-failure patterns...")
    import time; time.sleep(0.8)
    anomalies = MOCK_ANOMALIES.get(state["scenario_name"], MOCK_ANOMALIES["Normal operation"])
    pre = [w for w in anomalies.get("early_warnings", []) if w.get("pre_alarm_detection")]
    alarms = anomalies.get("alarm_events", [])
    state["steps_log"].append(
        f"✅ Agent 1 done — {len(pre)} pre-alarm pattern(s), "
        f"{len(alarms)} in alarm — condition: {anomalies['asset_condition']}"
    )
    return {"anomalies": anomalies, "steps_log": state["steps_log"]}


def rca_agent(state: ShiftState) -> dict:
    state["steps_log"].append("🔍 Agent 2 — RCA Agent building cause map (ISO 14224)...")
    import time; time.sleep(0.8)
    rca = MOCK_RCA.get(state["scenario_name"], MOCK_RCA["Normal operation"])
    state["steps_log"].append(
        f"✅ Agent 2 done — cause: {rca['primary_root_cause'][:50]} "
        f"(confidence: {rca['confidence']})"
    )
    return {"root_cause": rca, "steps_log": state["steps_log"]}


def shift_report_agent(state: ShiftState) -> dict:
    state["steps_log"].append("📝 Agent 3 — Shift Report Agent writing handover document...")
    import time; time.sleep(0.8)
    report = MOCK_REPORTS.get(state["scenario_name"], MOCK_REPORTS["Normal operation"])
    wo = MOCK_WORK_ORDERS.get(state["scenario_name"])
    priority = wo.get("priority", "N/A") if wo else "N/A"
    wo_type = wo.get("work_order_type", "None") if wo else "None"
    state["steps_log"].append(f"✅ Agent 3 done — work order: {priority} | {wo_type}")
    return {"shift_report": report, "work_order": wo, "steps_log": state["steps_log"]}


# ── LangGraph pipeline ────────────────────────────────────────────────────────

def build_pipeline():
    graph = StateGraph(ShiftState)
    graph.add_node("sensor_analyst", sensor_analyst_agent)
    graph.add_node("rca_agent", rca_agent)
    graph.add_node("shift_reporter", shift_report_agent)
    graph.set_entry_point("sensor_analyst")
    graph.add_edge("sensor_analyst", "rca_agent")
    graph.add_edge("rca_agent", "shift_reporter")
    graph.add_edge("shift_reporter", END)
    return graph.compile()


def run_pipeline(api_key: str, scenario_name: str,
                 sensor_summary: str, asset_knowledge: dict, asset_name: str) -> ShiftState:
    pipeline = build_pipeline()
    initial: ShiftState = {
        "scenario_name": scenario_name,
        "asset_name": asset_name,
        "sensor_summary": sensor_summary,
        "asset_knowledge": asset_knowledge,
        "anomalies": None,
        "root_cause": None,
        "shift_report": None,
        "work_order": None,
        "steps_log": [],
    }
    return pipeline.invoke(initial)