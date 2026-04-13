"""
ShiftSense AI — Industrial Shift Intelligence
Built by Tejas Bhanushali | ASU MS Data Science | May 2026
"""

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from data.industrial_data import (
    SCENARIOS, ASSET_KNOWLEDGE, generate_shift_data, summarise_readings
)
from pipeline.pipeline import run_pipeline

st.set_page_config(page_title="ShiftSense AI", page_icon="⚙️", layout="wide")

st.markdown("""
<style>
  .step-item {
    font-size: 13px; color: #9ca3af;
    padding: 4px 0 4px 10px;
    border-left: 2px solid #3b82f6; margin-bottom: 4px;
  }
  .condition-badge {
    display:inline-block; padding:6px 16px;
    border-radius:20px; font-weight:600; font-size:14px;
  }
  .cause-box {
    border:1px solid rgba(59,130,246,0.3); border-radius:8px;
    padding:14px 18px; background:rgba(59,130,246,0.06); margin-bottom:10px;
  }
</style>
""", unsafe_allow_html=True)

api_key = "mock"

with st.sidebar:
    st.markdown("## ⚙️ ShiftSense AI")
    st.markdown("*Industrial shift intelligence*")
    st.markdown("---")
    st.markdown("**3-agent pipeline**")
    st.markdown("Sensor data (8h shift)")
    st.markdown("↓ Agent 1: Early Warning (pre-failure patterns)")
    st.markdown("↓ Agent 2: RCA (ISO 14224 cause map)")
    st.markdown("↓ Agent 3: Shift Report (handover + work order)")
    st.markdown("---")
    st.caption("Built by Tejas Bhanushali · ASU MS DS")
    st.caption("[GitHub](https://github.com/Tejasb11802)")

st.markdown("# ⚙️ ShiftSense AI")
st.markdown("Select a scenario → 3 agents analyse sensor data, find root cause, write the handover report.")

st.markdown("---")
st.markdown("### Step 1 — Select Shift Scenario")

col_sel, col_info = st.columns([1, 1])

with col_sel:
    scenario_name = st.selectbox("Scenario:", list(SCENARIOS.keys()))
    scenario = SCENARIOS[scenario_name]
    asset_name = scenario["asset"]
    asset = ASSET_KNOWLEDGE[asset_name]
    st.markdown(f"**Asset:** {asset_name}")
    st.markdown(f"**Description:** {scenario['description']}")
    st.markdown(f"**Location:** {asset['location']}")
    st.markdown(f"**Hours since overhaul:** {asset['operating_hours_since_overhaul']:,}")

with col_info:
    st.markdown("**What ShiftSense replaces:**")
    st.markdown("""
Without this, a shift engineer:
- Manually scrolls through thousands of data points
- Writes the handover report from scratch (30-60 min)
- Looks up maintenance history in separate systems
- Calls a reliability engineer for RCA guidance

Cognite Atlas AI cuts handover time by 50%. ShiftSense shows the same 3-agent architecture plus pre-alarm early warning.
""")

st.markdown("---")
st.markdown("### Step 2 — Live Sensor Data (8-hour shift)")

df, _ = generate_shift_data(scenario_name)
sensor_cols = [c for c in df.columns if c != "timestamp"]
n_sensors = len(sensor_cols)
alarm_limits = asset.get("alarm_limits", {})

fig = make_subplots(
    rows=n_sensors, cols=1,
    shared_xaxes=True,
    subplot_titles=[c.replace("_", " ").title() for c in sensor_cols],
    vertical_spacing=0.08,
)

SENSOR_COLORS = ["#6366f1", "#f97316", "#10b981", "#f59e0b"]
for i, col in enumerate(sensor_cols, start=1):
    color = SENSOR_COLORS[(i - 1) % len(SENSOR_COLORS)]
    fig.add_trace(
        go.Scatter(x=df["timestamp"], y=df[col], name=col,
                   line=dict(color=color, width=2), showlegend=False),
        row=i, col=1
    )
    col_limits = alarm_limits.get(col, {})
    for lname, lval in col_limits.items():
        dash = "dash" if "warning" in lname else "dot"
        lcolor = "#f59e0b" if "warning" in lname else "#ef4444"
        fig.add_hline(
            y=lval, line_dash=dash, line_color=lcolor, line_width=1,
            annotation_text=lname, annotation_position="right",
            row=i, col=1
        )

fig.update_layout(
    height=160 * n_sensors,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#e5e7eb",
    margin=dict(t=30, b=20, l=10, r=80),
)
fig.update_xaxes(showgrid=False)
fig.update_yaxes(showgrid=True, gridcolor="rgba(255,255,255,0.05)")
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
if st.button("⚡ Run ShiftSense Pipeline", type="primary", use_container_width=True):
    sensor_summary = summarise_readings(df, asset)
    step_box = st.empty()
    with st.spinner("3 agents running..."):
        result = run_pipeline(
            api_key=api_key,
            scenario_name=scenario_name,
            sensor_summary=sensor_summary,
            asset_knowledge=asset,
            asset_name=asset_name,
        )
    steps_html = "".join(f'<div class="step-item">{s}</div>' for s in result["steps_log"])
    step_box.markdown(steps_html, unsafe_allow_html=True)
    st.session_state["result"] = result

if "result" in st.session_state:
    result = st.session_state["result"]
    anomalies = result.get("anomalies") or {}
    rca = result.get("root_cause") or {}
    report = result.get("shift_report") or ""
    wo = result.get("work_order") or {}

    st.markdown("---")
    st.markdown("### Results")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📡 Early Warning Analysis",
        "🔍 Root Cause Analysis",
        "📋 Shift Handover Report",
        "🔧 Work Order",
    ])

    with tab1:
        condition = anomalies.get("asset_condition", "UNKNOWN")
        detection_mode = anomalies.get("detection_mode", "NORMAL")
        early_warnings = anomalies.get("early_warnings", [])
        alarm_events = anomalies.get("alarm_events", [])
        pre_alarm_warnings = [w for w in early_warnings if w.get("pre_alarm_detection")]

        cond_colors = {
            "NORMAL": ("#10b981", "rgba(16,185,129,0.12)"),
            "EARLY_WARNING": ("#6366f1", "rgba(99,102,241,0.12)"),
            "DEGRADING": ("#f59e0b", "rgba(245,158,11,0.12)"),
            "ABNORMAL": ("#f97316", "rgba(249,115,22,0.12)"),
            "CRITICAL": ("#ef4444", "rgba(239,68,68,0.12)"),
        }
        fc, bc = cond_colors.get(condition, ("#9ca3af", "rgba(156,163,175,0.1)"))

        if pre_alarm_warnings:
            weeks = ", ".join(str(w.get("estimated_weeks_to_alarm", "?")) for w in pre_alarm_warnings)
            st.markdown(
                f'<div style="background:rgba(99,102,241,0.1); border:1px solid rgba(99,102,241,0.4); '
                f'border-radius:10px; padding:14px 18px; margin-bottom:16px;">'
                f'<span style="color:#818cf8; font-weight:600; font-size:15px;">Pre-alarm early warning detected</span><br>'
                f'<span style="color:#9ca3af; font-size:13px;">'
                f'The LLM identified {len(pre_alarm_warnings)} degradation pattern(s) that have not crossed any alarm limit yet. '
                f'Estimated weeks to alarm: {weeks}.</span></div>',
                unsafe_allow_html=True
            )

        col_cond, col_traj, col_mode = st.columns(3)
        with col_cond:
            st.markdown(
                f'<div class="condition-badge" style="background:{bc};color:{fc};border:1px solid {fc}44">'
                f'{condition}</div>', unsafe_allow_html=True
            )
        col_traj.metric("Health trajectory", anomalies.get("health_trajectory", "—"))
        col_mode.metric("Detection mode", detection_mode)

        st.info(anomalies.get("analyst_summary", ""))
        st.markdown("---")

        if pre_alarm_warnings:
            st.markdown(f"### {len(pre_alarm_warnings)} Pre-Alarm Pattern(s) — No Alarm Fired Yet")
            st.caption("Caught by LLM pattern recognition, not threshold rules.")
            for w in pre_alarm_warnings:
                conf = w.get("confidence", "LOW")
                with st.expander(
                    f"{w.get('sensor', '?')} — {w.get('matched_failure_signature', '?')} "
                    f"({w.get('estimated_weeks_to_alarm', '?')} weeks to alarm)"
                ):
                    c1, c2, c3 = st.columns(3)
                    c1.markdown(f"**Pattern:** {w.get('pattern_type', '?')}")
                    c2.markdown(f"**ISO 14224:** `{w.get('iso14224_code', '?')}`")
                    c3.markdown(f"**Confidence:** {conf}")
                    st.markdown(f"**Pattern description:** {w.get('pattern_description', '?')}")
                    st.markdown(f"**Why this matches:** {w.get('reasoning', '?')}")

        if alarm_events:
            st.markdown(f"### {len(alarm_events)} Alarm Limit Crossing(s)")
            for ev in alarm_events:
                st.markdown(
                    f"- **{ev.get('sensor', '?')}** crossed {ev.get('limit_crossed', '?')} "
                    f"limit — peak: {ev.get('peak_value', '?')} at {ev.get('first_crossing_time', '?')}"
                )

        if not pre_alarm_warnings and not alarm_events:
            st.success("All sensors within normal range. No early warning patterns detected.")

    with tab2:
        conf = rca.get("confidence", "?")
        conf_color = {"HIGH": "#10b981", "MEDIUM": "#f59e0b", "LOW": "#ef4444"}.get(conf, "#9ca3af")

        col_rc, col_conf = st.columns([2, 1])
        with col_rc:
            st.markdown(f"### Primary cause: {rca.get('primary_root_cause', '—')}")
            st.markdown(f"**ISO 14224 code:** `{rca.get('iso14224_code', '—')}`")
            st.markdown(f"**Risk level:** {rca.get('risk_level', '—')}")
            st.markdown(f"**Estimated time to failure:** {rca.get('time_to_failure_estimate', '—')}")
        with col_conf:
            st.markdown(
                f'<div style="text-align:center; padding:16px;">'
                f'<div style="font-size:42px; font-weight:700; color:{conf_color}">{conf}</div>'
                f'<div style="color:#9ca3af; font-size:13px">confidence</div></div>',
                unsafe_allow_html=True
            )

        st.info(rca.get("confidence_reasoning", ""))
        st.markdown("---")
        st.markdown("**Cause Map (ISO 14224):**")
        cm = rca.get("cause_map", {})
        if cm:
            cols = st.columns(4)
            labels = ["Failure symptom", "Failure mode", "Failure mechanism", "Root cause"]
            keys = ["failure_symptom", "failure_mode", "failure_mechanism", "root_cause"]
            for col, label, key in zip(cols, labels, keys):
                col.markdown(
                    f'<div class="cause-box"><div style="font-size:11px;color:#9ca3af;margin-bottom:4px">'
                    f'{label}</div><div style="font-size:14px">{cm.get(key, "—")}</div></div>',
                    unsafe_allow_html=True
                )
            if cm.get("contributing_factors"):
                st.markdown("**Contributing factors:**")
                for f in cm["contributing_factors"]:
                    st.markdown(f"- {f}")

        if rca.get("supporting_evidence"):
            st.markdown("**Supporting evidence:**")
            for ev in rca["supporting_evidence"]:
                st.markdown(f"- {ev}")

        if rca.get("differential_diagnoses"):
            st.markdown("**Ruled out:**")
            for alt in rca["differential_diagnoses"]:
                st.markdown(f"- {alt.get('cause', '?')} — {alt.get('ruled_out_because', '?')}")

        st.markdown(f"**Recommended inspection:** {rca.get('recommended_inspection', '—')}")

    with tab3:
        st.markdown("**Ready-to-hand-over shift report:**")
        st.markdown(
            f'<div style="border:1px solid rgba(255,255,255,0.1); border-radius:8px; '
            f'padding:22px; font-family:monospace; font-size:13px; line-height:1.9; '
            f'background:rgba(255,255,255,0.02); white-space:pre-wrap;">'
            f'{report}</div>',
            unsafe_allow_html=True,
        )
        asset_id = asset.get("asset_id", "asset")
        st.download_button(
            "Download Shift Report (.txt)",
            data=report,
            file_name=f"shift_handover_{asset_id}.txt",
            mime="text/plain",
            use_container_width=True,
        )

    with tab4:
        if not wo:
            st.info("No work order generated — asset condition normal.")
        else:
            pri = wo.get("priority", "P3-Scheduled")
            pri_color = {
                "P1-Emergency": "#ef4444", "P2-Urgent": "#f97316",
                "P3-Scheduled": "#f59e0b", "P4-Routine": "#10b981",
            }.get(pri, "#9ca3af")

            c1, c2, c3 = st.columns(3)
            c1.markdown(
                f'<div class="condition-badge" style="background:{pri_color}18;'
                f'color:{pri_color};border:1px solid {pri_color}44">{pri}</div>',
                unsafe_allow_html=True
            )
            c2.markdown(f"**Type:** {wo.get('work_order_type', '—')}")
            c3.markdown(f"**Est. labor:** {wo.get('estimated_labor_hours', '?')} hours")

            st.markdown(f"### {wo.get('title', 'Maintenance Work Order')}")
            st.markdown(wo.get("description", ""))

            col_tasks, col_parts = st.columns(2)
            with col_tasks:
                st.markdown("**Tasks:**")
                for t in wo.get("specific_tasks", []):
                    st.markdown(f"- {t}")
            with col_parts:
                st.markdown("**Parts likely needed:**")
                for p in wo.get("parts_likely_needed", []):
                    st.markdown(f"- {p}")

            st.markdown(f"**Complete before:** {wo.get('must_complete_before', '—')}")

            if wo.get("safety_precautions"):
                st.markdown("**Safety precautions:**")
                for s in wo.get("safety_precautions", []):
                    st.markdown(f"- {s}")

            st.markdown(f"**ISO 14224 failure code:** `{wo.get('iso14224_failure_code', '—')}`")