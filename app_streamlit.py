st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

    .stApp {
        background:
            radial-gradient(circle at 10% 8%, rgba(13, 148, 136, 0.11), transparent 36%),
            radial-gradient(circle at 90% 12%, rgba(37, 99, 235, 0.11), transparent 38%),
            linear-gradient(180deg, #f8fafc 0%, #eef6f8 100%);
        font-family: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif;
    }
    .block-container {
        max-width: 1080px !important;
        padding-top: 2rem !important;
        padding-bottom: 2.5rem !important;
        margin: 0 auto !important;
    }
    #app-header {
        background: linear-gradient(125deg, #0f766e 0%, #0369a1 52%, #1e3a8a 100%);
        color: #ffffff;
        border-radius: 16px;
        padding: 18px 22px;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.18);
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
        padding: 3px 9px;
        border-radius: 999px;
    }
    #app-header h1 {
        margin: 0;
        font-size: 1.35rem;
        font-weight: 800;
        color: #ffffff !important;
        letter-spacing: -0.02em;
    }
    #app-header p {
        margin: 4px 0 0 0;
        color: rgba(255, 255, 255, 0.92) !important;
        font-size: 0.86rem;
    }
    .section-label {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #0f766e;
        margin-bottom: 8px;
    }
    .status-card {
        border-radius: 14px;
        padding: 14px 16px;
        border: 1px solid #cbd5e1;
        height: 100%;
    }
    .status-ready {
        background: linear-gradient(145deg, #f8fafc 0%, #f1f5f9 100%);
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
    }
    .status-ready .status-title { color: #334155; }
    .status-valid .status-title { color: #065f46; }
    .status-alert .status-title { color: #92400e; }
    .status-rejected .status-title { color: #991b1b; }
    .status-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 8px 10px;
        font-size: 0.88rem;
    }
    .metric-box {
        background: rgba(255, 255, 255, 0.82);
        border: 1px solid rgba(15, 23, 42, 0.08);
        border-radius: 9px;
        padding: 7px 9px;
    }
    .metric-box span {
        display: block;
        font-size: 0.68rem;
        text-transform: uppercase;
        color: #475569;
        font-weight: 700;
    }
    .metric-box strong {
        color: #0f172a;
        font-size: 0.88rem;
    }
    .console-box {
        background: #0b1120;
        color: #7dd3fc;
        font-family: 'JetBrains Mono', 'Consolas', monospace;
        font-size: 0.8rem;
        border-radius: 12px;
        border: 1px solid #1e293b;
        padding: 12px 14px;
        min-height: 175px;
        max-height: 240px;
        white-space: pre-wrap;
        overflow-y: auto;
    }
    #g4-footer {
        margin-top: 16px;
        background: linear-gradient(90deg, #ecfeff 0%, #eff6ff 50%, #f0fdf4 100%);
        border: 1px solid #99f6e4;
        border-left: 5px solid #0f766e;
        border-radius: 12px;
        padding: 11px 16px;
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
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
