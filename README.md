# ⚙️ ShiftSense AI — Industrial Shift Intelligence

**Built by Tejas Bhanushali** | ASU MS Data Science, Analytics & Engineering | May 2026

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-purple)](https://github.com/langchain-ai/langgraph)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-red)](https://streamlit.io)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Tejas_Bhanushali-blue)](https://linkedin.com/in/tejas-b-6a28aa263/)

---

## What is ShiftSense AI?

ShiftSense AI is a **3-agent LangGraph pipeline** that brings pre-alarm early warning intelligence to industrial shift operations, going beyond reactive threshold monitoring to catch equipment failures before any alarm fires.

Built as a portfolio project for the **Tech Talent Summit (April 2026)**, this project directly mirrors and extends the architecture of **Cognite's Atlas AI** RCA module, specifically targeting the gap between their current alarm-reactive system and their future NVIDIA NV-Tesseract-powered predictive intelligence roadmap.

---

## The Problem ShiftSense Solves

**Current industrial monitoring (including Cognite's existing Atlas AI):**
> Vibration crosses 2.5 mm/s → alarm fires → engineer reacts

**The gap:** By the time the alarm fires, the damage is already happening. A bearing wear signature shows up in the *shape* and *rate of change* of sensor data 2-3 weeks before any threshold is crossed. Rule-based systems are blind to this.

**ShiftSense AI:**
> Reads the raw pattern of sensor data → detects accelerating degradation signatures → flags early warning *before any alarm fires* → runs root cause analysis → writes the shift handover report automatically

---

## Architecture — 3-Agent LangGraph Pipeline

**Same architecture as Cognite's production Atlas AI RCA module:**

| Cognite Atlas AI | ShiftSense AI |
|---|---|
| Time Series Agent | Early Warning Agent |
| Cause Map Agent | RCA Agent (ISO 14224) |
| Operations Summarizer | Shift Report Agent |
| Industrial Knowledge Graph | Asset Knowledge dict (mini-KG) |

**Key differentiator:** ShiftSense adds *pre-alarm* pattern detection, the gap Cognite is closing with their NVIDIA NV-Tesseract partnership.

---

## Demo Scenarios

| Scenario | Asset | What it shows |
|---|---|---|
| **Normal operation** | Compressor C-201 | All green — no issues |
| **Pre-alarm early warning** | Compressor C-201 | Vibration accelerating but NO alarm fired — LLM catches it 2 weeks early |
| **Bearing wear — vibration spike** | Compressor C-201 | Active alarm — vibration at 3.8 mm/s near trip |
| **Heat exchanger fouling** | Heat Exchanger HX-12 | Temperature creep + pressure rise — fouling confirmed |
| **Turbine multi-parameter alarm** | Turbine TG-3 | CRITICAL — two simultaneous alarms, shutdown required |

**Best demo scenario: "Pre-alarm early warning"**
All sensor readings look green on the chart, below every alarm limit. The agent flags it anyway because the *rate of change is accelerating*. This is what makes Cognite engineers lean in.

---

## What Each Result Tab Shows

**Tab 1 — Early Warning Analysis**
- Asset condition badge (NORMAL / EARLY_WARNING / DEGRADING / ABNORMAL / CRITICAL)
- Purple banner if pre-alarm detection fired
- Each detected pattern with ISO 14224 code, confidence, and reasoning

**Tab 2 — Root Cause Analysis**
- Primary root cause with ISO 14224 failure code
- Confidence level (HIGH / MEDIUM / LOW) with reasoning
- Full cause map: symptom → failure mode → failure mechanism → root cause
- Differential diagnoses — what was ruled out and why
- Estimated time to failure

**Tab 3 — Shift Handover Report**
- Formal 7-section shift handover document
- Ready to hand to the incoming shift engineer
- Downloadable as .txt

**Tab 4 — Work Order**
- Priority (P1-Emergency through P4-Routine)
- Specific maintenance tasks
- Parts likely needed
- Safety precautions
- Estimated labor hours

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent orchestration | LangGraph (StateGraph) |
| LLM | OpenAI GPT-4o-mini (or mock mode) |
| UI | Streamlit |
| Sensor data | NumPy (synthetic time-series generation) |
| Charts | Plotly |
| Data handling | Pandas |
| Industrial taxonomy | ISO 14224 failure classification |

---

## How to Run

**Clone and install:**
```bash
git clone https://github.com/Tejasb11802/shiftsense-ai.git
cd shiftsense-ai
pip install langgraph streamlit pandas plotly numpy openai
```

**Run the app:**
```bash
streamlit run app.py
```

Opens at `http://localhost:8501`. No API key required, runs in mock mode by default.

**To enable live GPT-4o-mini (optional):**
In `app.py`, change line 32 from:
```python
api_key = "mock"
```
to:
```python
api_key = "your-openai-key-here"
```

---

## Project Structure

---

| File | Description |
|---|---|
| `app.py` | Streamlit UI — all 4 result tabs |
| `pipeline/pipeline.py` | LangGraph 3-agent StateGraph |
| `data/industrial_data.py` | Asset knowledge graph + sensor scenarios |
| `requirements.txt` | Python dependencies |

## The Cognite Connection

This project was built after researching Cognite's public product roadmap and engineering documentation:

- **Atlas AI RCA module** (Sep 2025 release) — three-agent architecture with Time Series, Cause Map, and RCA agents running in production at Aker BP, cutting RCA time by 70-90%
- **NVIDIA NV-Tesseract partnership** (Impact 2025) — targeting LLM-native time-series anomaly detection to forecast failures *before* alarms fire
- **Operations Summarizer agent** — cutting shift handover time by 50%

ShiftSense mirrors the first, demonstrates the capability gap the second is trying to close, and replicates the third — all in a single portable LangGraph app.

---

## About

Built for the **Tech Talent Summit, April 2026** as a targeted portfolio project for Cognite.

**Tejas Bhanushali**
MS Data Science, Analytics & Engineering — Arizona State University (GPA 3.80)
Graduating May 2026 | Available immediately

[LinkedIn](https://linkedin.com/in/tejas-b-6a28aa263/) · [GitHub](https://github.com/Tejasb11802)
