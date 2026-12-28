import json
import os
from datetime import datetime
import pandas as pd
import streamlit as st

from engine_bridge import run_validator_engine

st.set_page_config(
    page_title="Pharmacy Dosage & Prescription Rule Validator",
    layout="wide",
)

LOG_DIR = "gradio_logs"
os.makedirs(LOG_DIR, exist_ok=True)
CSV_PATH = os.path.join(LOG_DIR, "audit_log.csv")
JSON_PATH = os.path.join(LOG_DIR, "audit_log.json")

PRESETS = {
    "Safe Pediatric Fever": (
        24, 45, "fever", 500,
        "IF symptom == fever AND age >= 18 THEN disease = influenza drug = Paracetamol dose = weight * 10 ELSE dose = MAX_DOSE",
    ),
    "Cough Rule": (
        19, 65, "cough", 200,
        "IF symptom == cough AND age >= 12 THEN disease = bronchitis drug = Dextromethorphan dose = weight * 2 ELSE dose = MAX_DOSE",
    ),
    "Max Dose Guard": (
        24, 45, "fever", 400,
        "IF symptom == fever AND age >= 18 THEN disease = influenza drug = Paracetamol dose = weight * 10 ELSE dose = MAX_DOSE",
    ),
    "Invalid Syntax": (
        30, 70, "fever", 4000,
        "IF symptom == THEN drug = Paracetamol",
    ),
}

if "history" not in st.session_state:
    st.session_state.history = []

st.title("Pharmacy Dosage & Prescription Rule Validator")
st.caption("Group 4 Compiler Design Project — C Engine + Streamlit")

tab_work, tab_audit, tab_domain = st.tabs(
    ["Validator Workspace", "Audit Log & Reports", "Supported Domain"]
)

with tab_work:
    preset_name = st.selectbox("Quick Test Presets", list(PRESETS.keys()))
    p_age, p_weight, p_symptom, p_max, p_rule = PRESETS[preset_name]

    col1, col2, col3 = st.columns(3)
    age = col1.number_input("Age (years)", value=p_age, step=1)
    weight = col2.number_input("Weight (kg)", value=p_weight, step=1)
    max_dose = col3.number_input("MAX_DOSE Limit (mg)", value=p_max, step=10)

    symptom = st.text_input("Symptom", value=p_symptom)
    rule = st.text_area("Prescription Rule", value=p_rule, height=90)

    if st.button("Validate Rule", type="primary"):
        res = run_validator_engine(age, weight, symptom, max_dose, rule)
        entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": res.status,
            "age": age,
            "weight": weight,
            "symptom": symptom,
            "max_dose": max_dose,
            "rule": rule,
        }
        st.session_state.history.append(entry)

        df = pd.DataFrame(st.session_state.history)
        df.to_csv(CSV_PATH, index=False)
        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(st.session_state.history, f, indent=2, ensure_ascii=False)

        st.write(f"**STATUS:** `{res.status}` | **OK:** `{res.ok}`")
        st.code(res.raw_output or "(empty)", language="text")
        if res.stderr:
            st.error(res.stderr)

with tab_audit:
    df = pd.DataFrame(st.session_state.history)
    if df.empty:
        df = pd.DataFrame(
            columns=["timestamp", "status", "age", "weight", "symptom", "max_dose", "rule"]
        )
    st.dataframe(df, use_container_width=True)

    c1, c2, c3 = st.columns(3)
    c1.download_button(
        "Download CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="audit_log.csv",
        mime="text/csv",
    )
    c2.download_button(
        "Download JSON",
        data=json.dumps(st.session_state.history, indent=2, ensure_ascii=False).encode("utf-8"),
        file_name="audit_log.json",
        mime="application/json",
    )
    if c3.button("Clear History"):
        st.session_state.history.clear()
        st.rerun()

with tab_domain:
    st.markdown(
        "- **Operators:** `==`, `>=`, `AND`, `*`\n"
        "- **Keywords:** `IF`, `THEN`, `ELSE`, `symptom`, `age`, `weight`, `disease`, `drug`, `dose`, `MAX_DOSE`\n"
        "- **Engine:** C validator compiled from `cpp/` via `engine_bridge.py`"
    )
