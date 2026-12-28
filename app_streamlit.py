import csv
import io
import json
import os
import re
import subprocess
from datetime import datetime
import streamlit as st

st.set_page_config(
    page_title="Group 4: Pharmacy Dosage & Prescription Rule Validator",
    page_icon="💊",
    layout="wide",
)

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
BINARY_PATH = os.path.join(ROOT_DIR, "pharmacy_validator")
C_SOURCES = [
    os.path.join(ROOT_DIR, "cpp", "main.c"),
    os.path.join(ROOT_DIR, "cpp", "parser.c"),
    os.path.join(ROOT_DIR, "cpp", "lex.yy.c"),
]

SYMPTOMS = [
    "fever", "pain", "infection", "cough",
    "allergies", "nausea", "diarrhea", "acid_reflux",
]

DISEASES = [
    "influenza", "migraine", "bacterial_infection",
    "bronchitis", "allergic_rhinitis", "gastritis",
    "acute_enteritis", "gerd", "common_cold",
]

DRUGS = [
    "Paracetamol", "Ibuprofen", "Amoxicillin", "Azithromycin",
    "Cetirizine", "Loratadine", "Ondansetron", "Loperamide",
    "Oral_Rehydration_Salts", "Omeprazole", "Dextromethorphan",
]

PRESETS = {
    "Safe Pediatric Fever": (
        8, 25, "fever", 500,
        "IF symptom == fever AND age < 12 THEN disease = influenza drug = Paracetamol dose = weight * 10 ELSE dose = MAX_DOSE",
    ),
    "Overdose Alert (Exceeds MAX_DOSE)": (
        24, 45, "fever", 400,
        "IF age >= 22 THEN dose = 50 * 17",
    ),
    "Syntax Error Test": (
        30, 70, "cough", 800,
        "IF symptom == cough THEN dose = weight @",
    ),
}

HEADERS = [
    "Time", "Age", "Weight", "Symptom",
    "Disease", "Drug", "Dose", "Status", "Rule",
]

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

    .stApp {
        background:
            radial-gradient(circle at 12% 8%, rgba(13, 148, 136, 0.12), transparent 36%),
            radial-gradient(circle at 88% 12%, rgba(37, 99, 235, 0.12), transparent 38%),
            linear-gradient(180deg, #f8fafc 0%, #eaf3f6 100%);
        font-family: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 3.2rem !important;
    }
    .block-container {
        max-width: 960px !important;
        padding-top: 3.4rem !important;
        padding-bottom: 3rem !important;
        margin: 0 auto !important;
    }
    #app-header {
        background: linear-gradient(125deg, #0f766e 0%, #0369a1 52%, #1e3a8a 100%);
        color: #ffffff;
        border-radius: 18px;
        padding: 20px 24px;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.18);
        margin-top: 6px;
        margin-bottom: 14px;
    }
    #app-header .badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-bottom: 8px;
    }
    #app-header .pill {
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #f8fafc;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 999px;
    }
    #app-header h1 {
        margin: 0;
        font-size: 1.45rem;
        font-weight: 800;
        color: #ffffff !important;
        letter-spacing: -0.02em;
    }
    #app-header p {
        margin: 4px 0 0 0;
        color: rgba(255, 255, 255, 0.92) !important;
        font-size: 0.88rem;
    }
    .section-label {
        font-size: 0.78rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #0f766e;
        margin-bottom: 10px;
    }
    .status-card {
        border-radius: 14px;
        padding: 14px 16px;
        border: 1px solid #cbd5e1;
        height: 100%;
    }
    .status-ready {
        background: linear-gradient(145deg, #f8fafc 0%, #e2e8f0 100%);
        border-left: 6px solid #64748b;
    }
    .status-valid {
        background: linear-gradient(145deg, #ecfdf5 0%, #d1fae5 100%);
        border-left: 6px solid #059669;
    }
    .status-alert {
        background: linear-gradient(145deg, #fffbeb 0%, #fef3c7 100%);
        border-left: 6px solid #d97706;
    }
    .status-rejected {
        background: linear-gradient(145deg, #fef2f2 0%, #fee2e2 100%);
        border-left: 6px solid #dc2626;
    }
    .status-title {
        font-size: 1.05rem;
        font-weight: 800;
        margin-bottom: 10px;
        color: #0f172a;
    }
    .status-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 8px 10px;
    }
    .metric-box {
        background: rgba(255, 255, 255, 0.88);
        border: 1px solid rgba(15, 23, 42, 0.10);
        border-radius: 10px;
        padding: 8px 10px;
    }
    .metric-box span {
        display: block;
        font-size: 0.66rem;
        text-transform: uppercase;
        color: #475569;
        font-weight: 700;
    }
    .metric-box strong {
        color: #0f172a;
        font-size: 0.9rem;
    }
    .console-title {
        font-size: 0.8rem;
        font-weight: 700;
        color: #334155;
        margin-bottom: 6px;
    }
    .console-box {
        background: #070d19;
        color: #7dd3fc;
        font-family: 'JetBrains Mono', 'Consolas', monospace;
        font-size: 0.8rem;
        border-radius: 12px;
        border: 1px solid #1e293b;
        padding: 12px 14px;
        min-height: 185px;
        max-height: 240px;
        white-space: pre-wrap;
        overflow-y: auto;
    }
    #g4-footer {
        margin-top: 14px;
        margin-bottom: 12px;
        background: linear-gradient(90deg, #ecfeff 0%, #eff6ff 50%, #f0fdf4 100%);
        border: 1px solid #99f6e4;
        border-left: 5px solid #0f766e;
        border-radius: 12px;
        padding: 12px 16px;
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        color: #0f172a;
        font-size: 0.88rem;
        font-weight: 600;
    }
    #g4-footer .credit-badge {
        background: #0f766e;
        color: #ffffff;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
    }
    /* Styled bottom popover buttons (API / CLI Payload & Settings) */
    [data-testid="stPopover"] > button {
        background: linear-gradient(125deg, #0f172a 0%, #0f766e 100%) !important;
        color: #f8fafc !important;
        border: 1px solid rgba(148, 163, 184, 0.35) !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        min-height: 44px !important;
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.16) !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease !important;
    }
    [data-testid="stPopover"] > button:hover {
        background: linear-gradient(125deg, #0f766e 0%, #0369a1 100%) !important;
        border-color: #99f6e4 !important;
        transform: translateY(-1px) !important;
    }
    .action-bar {
        background: linear-gradient(90deg, #0f172a 0%, #1e293b 55%, #0f766e 100%);
        border-radius: 12px;
        min-height: 44px;
        padding: 8px 14px;
        border: 1px solid #334155;
        display: flex;
        justify-content: center;
        align-items: center;
        color: #f8fafc;
        font-size: 0.84rem;
        font-weight: 700;
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.16);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def compile_engine(force=False):
    if not force and os.path.exists(BINARY_PATH) and os.access(BINARY_PATH, os.X_OK):
        return True, "Binary ready"
    if not all(os.path.exists(p) for p in C_SOURCES):
        return False, "Missing C source files under cpp/."
    cmd = ["gcc", "-O2", "-Wall", *C_SOURCES, "-o", BINARY_PATH, "-lm"]
    proc = subprocess.run(cmd, text=True, capture_output=True)
    if proc.returncode != 0:
        return False, proc.stderr or proc.stdout or "gcc compilation failed."
    return True, "Compiled successfully"


def parse_engine_output(raw):
    if "[VALID & SAFE]" in raw:
        return "VALID & SAFE", "status-valid", "🟢 VALID & SAFE"
    if "SAFETY ALERT" in raw or "exceeds MAX_DOSE" in raw:
        return "SAFETY ALERT", "status-alert", "🟡 SAFETY ALERT"
    return "REJECTED", "status-rejected", "🔴 REJECTED"


def render_status_html(css_class, label, dis_str, drug_str, dose_str, max_dose_val):
    return (
        f'<div class="status-card {css_class}">'
        f'<div class="status-title">{label}</div>'
        f'<div class="status-grid">'
        f'<div class="metric-box"><span>Disease</span><strong>{dis_str}</strong></div>'
        f'<div class="metric-box"><span>Drug</span><strong>{drug_str}</strong></div>'
        f'<div class="metric-box"><span>Computed Dose</span><strong>{dose_str}</strong></div>'
        f'<div class="metric-box"><span>MAX_DOSE Limit</span><strong>{max_dose_val} mg</strong></div>'
        f'</div></div>'
    )


def run_engine(age_val, weight_val, symptom_val, max_dose_val, rule_val, timeout_sec):
    ok, build_msg = compile_engine(force=False)
    if not ok:
        return f"[Build Error]\n{build_msg}"
    payload = f"{age_val}\n{weight_val}\n{symptom_val}\n{max_dose_val}\n{rule_val}\nexit\n"
    try:
        proc = subprocess.run(
            [BINARY_PATH],
            input=payload,
            text=True,
            capture_output=True,
            timeout=timeout_sec,
        )
        return (proc.stdout or "") + (("\n[STDERR]\n" + proc.stderr) if proc.stderr else "")
    except Exception as exc:
        return f"[Execution Error] {exc}"


st.session_state.setdefault("age", 24)
st.session_state.setdefault("weight", 45)
st.session_state.setdefault("symptom", "fever")
st.session_state.setdefault("disease", "influenza")
st.session_state.setdefault("drug", "Paracetamol")
st.session_state.setdefault("max_dose", 400)
st.session_state.setdefault(
    "rule",
    "IF symptom == fever AND age >= 12 THEN drug = Paracetamol dose = weight * 10 ELSE dose = MAX_DOSE",
)
st.session_state.setdefault("history", [])
st.session_state.setdefault("raw_output", "")
st.session_state.setdefault("last_verdict", None)
st.session_state.setdefault("timeout_sec", 10)
st.session_state.setdefault("build_status", "Ready")

st.markdown(
    """
    <div id="app-header">
        <div class="badge-row">
            <span class="pill">Flex Lexical Analyzer</span>
            <span class="pill">Recursive Descent Parser</span>
            <span class="pill">MAX_DOSE Guard</span>
            <span class="pill">Offline-Ready C Engine</span>
        </div>
        <h1>Pharmacy Dosage &amp; Prescription Rule Validator</h1>
        <p>Interactive Clinical Safety Console · Compiler Design Coursework</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs(["Validator Workspace", "Audit Log & Reports", "Supported Domain"])

with tab1:
    st.markdown('<div class="section-label">1. Patient &amp; Rule Input</div>', unsafe_allow_html=True)

    p_col, b_col = st.columns([3, 1])
    with p_col:
        preset_name = st.selectbox("Quick Test Presets", list(PRESETS.keys()))
    with b_col:
        st.write("")
        if st.button("Load Preset", use_container_width=True):
            p_age, p_weight, p_symptom, p_max, p_rule = PRESETS[preset_name]
            st.session_state.age = p_age
            st.session_state.weight = p_weight
            st.session_state.symptom = p_symptom
            st.session_state.max_dose = p_max
            st.session_state.rule = p_rule
            st.rerun()

    c1, c2, c3 = st.columns(3)
    with c1:
        age = st.number_input("Age (years)", min_value=0, max_value=130, key="age")
    with c2:
        weight = st.number_input("Weight (kg)", min_value=0, max_value=300, key="weight")
    with c3:
        max_dose = st.number_input("MAX_DOSE Limit (mg)", min_value=0, max_value=10000, key="max_dose")

    d1, d2, d3 = st.columns(3)
    with d1:
        symptom = st.selectbox("Symptom (8)", SYMPTOMS, key="symptom")
    with d2:
        disease_hint = st.selectbox("Disease (9)", DISEASES, key="disease")
    with d3:
        drug_hint = st.selectbox("Drug (11)", DRUGS, key="drug")

    rule = st.text_area("Prescription Rule Expression", height=80, key="rule")

    v_col, cl_col = st.columns([3, 1])
    with v_col:
        validate_clicked = st.button("Validate Rule", type="primary", use_container_width=True)
    with cl_col:
        if st.button("Clear Audit Log", use_container_width=True):
            st.session_state.history = []
            st.rerun()

    if validate_clicked:
        raw = run_engine(
            age, weight, symptom, max_dose, rule.strip(), st.session_state.timeout_sec
        )
        status, css_class, badge = parse_engine_output(raw)
        dose_m = re.search(r"Dose:\s*([0-9.]+)\s*mg", raw)
        drug_m = re.search(r"Drug:\s*([^|\n]+)", raw)
        dis_m = re.search(r"Disease:\s*([^|\n]+)", raw)

        dose_str = f"{dose_m.group(1)} mg" if dose_m else "-"
        drug_str = drug_m.group(1).strip() if drug_m else (drug_hint or "-")
        dis_str = dis_m.group(1).strip() if dis_m else (disease_hint or "-")

        st.session_state.raw_output = raw
        st.session_state.last_verdict = (css_class, badge, dis_str, drug_str, dose_str, max_dose)
        st.session_state.history.insert(
            0,
            {
                "Time": datetime.now().strftime("%H:%M:%S"),
                "Age": age,
                "Weight": weight,
                "Symptom": symptom,
                "Disease": dis_str,
                "Drug": drug_str,
                "Dose": dose_str,
                "Status": status,
                "Rule": rule.strip(),
            },
        )

    st.markdown('<div class="section-label" style="margin-top:18px;">2. Live Verdict &amp; Engine Console</div>', unsafe_allow_html=True)
    left_col, right_col = st.columns([1, 2])
    with left_col:
        if st.session_state.last_verdict:
            card_html = render_status_html(*st.session_state.last_verdict)
        else:
            card_html = render_status_html("status-ready", "⚪ READY", "-", "-", "-", max_dose)
        st.markdown(card_html, unsafe_allow_html=True)
    with right_col:
        st.markdown('<div class="console-title">Engine Output (Flex + C)</div>', unsafe_allow_html=True)
        console_text = st.session_state.raw_output or "Waiting for rule validation..."
        st.markdown(f'<div class="console-box">{console_text}</div>', unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="section-label">Validation History &amp; Export</div>', unsafe_allow_html=True)
    rows = st.session_state.history
    st.dataframe(rows, use_container_width=True, hide_index=True)

    csv_buf = io.StringIO()
    writer = csv.DictWriter(csv_buf, fieldnames=HEADERS)
    writer.writeheader()
    writer.writerows(rows)

    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            "Download CSV Report",
            data=csv_buf.getvalue().encode("utf-8"),
            file_name="validation_log.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with dl2:
        st.download_button(
            "Download JSON Report",
            data=json.dumps(rows, indent=2, ensure_ascii=False).encode("utf-8"),
            file_name="validation_log.json",
            mime="application/json",
            use_container_width=True,
        )

with tab3:
    st.markdown("### Supported Clinical Vocabulary")
    st.markdown("- **Symptoms (8):** " + ", ".join(f"`{s}`" for s in SYMPTOMS))
    st.markdown("- **Diseases (9):** " + ", ".join(f"`{d}`" for d in DISEASES))
    st.markdown("- **Drugs (11):** " + ", ".join(f"`{dr}`" for dr in DRUGS))

st.markdown(
    """
    <div id="g4-footer">
        <div>Pharmacy Dosage &amp; Prescription Rule Validator · Compiler Design Lab</div>
        <div class="credit-badge">prepared by G4 Members</div>
    </div>
    """,
    unsafe_allow_html=True,
)

b1, b2, b3 = st.columns(3)
with b1:
    with st.popover("⚡ API / CLI Payload", use_container_width=True):
        st.code(
            f"{st.session_state.age}\n{st.session_state.weight}\n{st.session_state.symptom}\n"
            f"{st.session_state.max_dose}\n{st.session_state.rule}\nexit\n",
            language="text",
        )
with b2:
    st.markdown(
        '<div class="action-bar">Built with Streamlit + GCC</div>',
        unsafe_allow_html=True,
    )
with b3:
    with st.popover("⚙️ Settings", use_container_width=True):
        st.session_state.timeout_sec = st.slider(
            "Engine timeout (sec)", min_value=3, max_value=30, value=st.session_state.timeout_sec
        )
        if st.button("Recompile C Engine", use_container_width=True):
            ok, msg = compile_engine(force=True)
            st.session_state.build_status = msg
            if ok:
                st.success(msg)
            else:
                st.error(msg)
        st.caption(f"Status: {st.session_state.build_status}")
