import json
from pathlib import Path

import pandas as pd
import streamlit as st


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Message Intelligence System",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# CUSTOM UI THEME
# ============================================================

st.markdown(
    """
    <style>

    /* ======================================================
       GLOBAL APPLICATION
       ====================================================== */

    .stApp {
        background:
            radial-gradient(
                circle at 8% 5%,
                rgba(124, 92, 255, 0.18),
                transparent 27%
            ),
            radial-gradient(
                circle at 92% 8%,
                rgba(0, 210, 190, 0.12),
                transparent 30%
            ),
            linear-gradient(
                135deg,
                #080b14 0%,
                #0d1220 45%,
                #0a101c 100%
            );

        color: #edf2f7;
    }


    /* ======================================================
       MAIN CONTENT
       ====================================================== */

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }


    /* ======================================================
       MAIN TITLE
       ====================================================== */

    h1 {
        font-size: 3rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.045em;

        background:
            linear-gradient(
                90deg,
                #ffffff 0%,
                #b7c2ff 48%,
                #69e7dc 100%
            );

        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }


    /* ======================================================
       HEADINGS
       ====================================================== */

    h2,
    h3 {
        color: #f4f7ff !important;
        font-weight: 700 !important;
    }


    /* ======================================================
       SUBTITLE
       ====================================================== */

    [data-testid="stCaptionContainer"] {
        color: #9da9bd !important;
        font-size: 1rem;
    }


    /* ======================================================
       KPI CARDS
       ====================================================== */

    [data-testid="stMetric"] {

        background:
            linear-gradient(
                145deg,
                rgba(26, 33, 55, 0.96),
                rgba(13, 19, 34, 0.96)
            );

        border:
            1px solid rgba(128, 145, 190, 0.22);

        border-radius: 18px;

        padding:
            20px 22px;

        box-shadow:
            0 15px 40px rgba(0, 0, 0, 0.25);

        transition:
            transform 0.2s ease,
            border-color 0.2s ease;
    }


    [data-testid="stMetric"]:hover {

        transform: translateY(-3px);

        border-color:
            rgba(105, 231, 220, 0.45);
    }


    [data-testid="stMetricLabel"] {

        color: #9da9bd !important;

        font-size: 0.9rem !important;
    }


    [data-testid="stMetricValue"] {

        color: #ffffff !important;

        font-weight: 800 !important;
    }


    /* ======================================================
       TABS
       ====================================================== */

    button[data-baseweb="tab"] {

        color: #8f9bb0 !important;

        font-weight: 600;

        font-size: 0.95rem;

        padding:
            12px 18px;

        transition:
            color 0.2s ease;
    }


    button[data-baseweb="tab"]:hover {

        color: #cbd5ff !important;
    }


    button[data-baseweb="tab"][aria-selected="true"] {

        color: #69e7dc !important;
    }


    div[data-baseweb="tab-highlight"] {

        background-color:
            #69e7dc !important;

        height: 3px !important;
    }


    /* ======================================================
       DATA TABLES
       ====================================================== */

    [data-testid="stDataFrame"] {

        border:
            1px solid rgba(128, 145, 190, 0.20);

        border-radius: 14px;

        overflow: hidden;

        box-shadow:
            0 10px 35px rgba(0, 0, 0, 0.18);
    }


    /* ======================================================
       TEXT INPUT
       ====================================================== */

    div[data-baseweb="input"] {

        background:
            #141a2a !important;

        border:
            1px solid #303b56 !important;

        border-radius:
            10px !important;
    }


    div[data-baseweb="input"]:focus-within {

        border-color:
            #69e7dc !important;

        box-shadow:
            0 0 0 1px rgba(105, 231, 220, 0.25);
    }


    /* ======================================================
       SELECT BOX
       ====================================================== */

    div[data-baseweb="select"] > div {

        background:
            #141a2a !important;

        border:
            1px solid #303b56 !important;

        border-radius:
            10px !important;
    }


    /* ======================================================
       MULTI SELECT TAGS
       ====================================================== */

    span[data-baseweb="tag"] {

        background:
            linear-gradient(
                135deg,
                #5146a8,
                #226d73
            ) !important;

        border:
            none !important;

        color:
            #ffffff !important;
    }


    /* ======================================================
       SLIDER
       ====================================================== */

    div[data-testid="stSlider"] div[role="slider"] {

        background-color:
            #69e7dc !important;
    }


    /* ======================================================
       ALERTS
       ====================================================== */

    div[data-testid="stAlert"] {

        border-radius:
            14px;

        border:
            1px solid rgba(128, 145, 190, 0.18);
    }


    /* ======================================================
       SUCCESS MESSAGE
       ====================================================== */

    div[data-testid="stAlert"][kind="success"] {

        background:
            rgba(24, 120, 110, 0.16);
    }


    /* ======================================================
       WARNING MESSAGE
       ====================================================== */

    div[data-testid="stAlert"][kind="warning"] {

        background:
            rgba(130, 93, 30, 0.18);
    }


    /* ======================================================
       INFO MESSAGE
       ====================================================== */

    div[data-testid="stAlert"][kind="info"] {

        background:
            rgba(48, 82, 145, 0.16);
    }


    /* ======================================================
       BUTTONS
       ====================================================== */

    .stButton > button {

        background:
            linear-gradient(
                135deg,
                #17253a,
                #18383a
            );

        color:
            #eafcff;

        border:
            1px solid rgba(105, 231, 220, 0.35);

        border-radius:
            10px;

        transition:
            all 0.2s ease;
    }


    .stButton > button:hover {

        background:
            linear-gradient(
                135deg,
                #1c304b,
                #1c4546
            );

        border-color:
            #69e7dc;

        color:
            #ffffff;
    }


    /* ======================================================
       CHART
       ====================================================== */

    [data-testid="stVegaLiteChart"] {

        background:
            rgba(14, 20, 35, 0.65);

        border:
            1px solid rgba(128, 145, 190, 0.18);

        border-radius:
            16px;

        padding:
            12px;

        box-shadow:
            0 10px 30px rgba(0, 0, 0, 0.16);
    }


    /* ======================================================
       HORIZONTAL LINE
       ====================================================== */

    hr {

        border-color:
            rgba(128, 145, 190, 0.18) !important;
    }


    /* ======================================================
       SIDEBAR
       ====================================================== */

    section[data-testid="stSidebar"] {

        background:
            linear-gradient(
                180deg,
                #090e1b,
                #11182a
            );
    }


    /* ======================================================
       SCROLLBAR
       ====================================================== */

    ::-webkit-scrollbar {

        width:
            8px;
    }


    ::-webkit-scrollbar-track {

        background:
            #090d17;
    }


    ::-webkit-scrollbar-thumb {

        background:
            #303b56;

        border-radius:
            10px;
    }


    ::-webkit-scrollbar-thumb:hover {

        background:
            #4d5d83;
    }


    /* ======================================================
       REMOVE DEFAULT STREAMLIT FOOTER / MENU
       ====================================================== */

    #MainMenu {
        visibility:
            hidden;
    }


    footer {
        visibility:
            hidden;
    }


    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# LOAD PROJECT DATA
# ============================================================

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"


summary = json.loads(
    (OUT / "summary.json").read_text(
        encoding="utf-8"
    )
)


classification = pd.read_csv(
    OUT / "classifications.csv"
)


mandatory = pd.read_csv(
    OUT / "mandatory_demo_results.csv"
)


tasks_events = json.loads(
    (OUT / "tasks_events.json").read_text(
        encoding="utf-8"
    )
)


sensitive = json.loads(
    (OUT / "sensitive_information.json").read_text(
        encoding="utf-8"
    )
)


# ============================================================
# HEADER
# ============================================================

st.title(
    "Message Intelligence System"
)

st.caption(
    "Privacy-aware local NLP pipeline for message classification, "
    "task/event extraction, and sensitive-information protection."
)


# ============================================================
# NAVIGATION TABS
# ============================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "Overview",
        "Classification",
        "Tasks & Events",
        "Sensitive Information",
        "Mandatory IDs",
    ]
)


# ============================================================
# TAB 1 — OVERVIEW
# ============================================================

with tab1:

    c1, c2, c3, c4 = st.columns(4)


    with c1:
        st.metric(
            "Messages",
            summary["message_count"]
        )


    with c2:
        st.metric(
            "Tasks",
            summary["task_count"]
        )


    with c3:
        st.metric(
            "Events",
            summary["event_count"]
        )


    with c4:
        st.metric(
            "Sensitive",
            summary["sensitive_count"]
        )


    st.markdown("---")


    st.subheader(
        "Category Distribution"
    )


    counts = (
        classification["category"]
        .value_counts()
        .rename_axis("category")
        .reset_index(
            name="count"
        )
    )


    st.bar_chart(
        counts.set_index("category")
    )


    st.success(
        "Privacy check: generated outputs contain "
        "masked sensitive values only. Raw sensitive "
        "values are not displayed."
    )


    st.info(
        "No ground-truth labels were supplied with the "
        "assignment dataset. Confidence is therefore a "
        "deterministic signal-strength score, not claimed "
        "model accuracy."
    )


# ============================================================
# TAB 2 — CLASSIFICATION
# ============================================================

with tab2:

    st.subheader(
        "Classification Results"
    )


    left, right = st.columns(
        [1, 2]
    )


    with left:

        search_id = st.text_input(
            "Search Message ID",
            placeholder="e.g. MSG_0037"
        )


    with right:

        categories = sorted(
            classification["category"].unique()
        )


        selected = st.multiselect(
            "Filter Categories",
            categories,
            default=categories,
        )


    min_conf = st.slider(
        "Minimum Confidence",
        0.0,
        1.0,
        0.0,
        0.01
    )


    view = classification[
        classification["category"].isin(
            selected
        )
    ].copy()


    view = view[
        view["confidence"] >= min_conf
    ]


    if search_id.strip():

        view = view[
            view["message_id"].str.contains(
                search_id.strip(),
                case=False,
                na=False
            )
        ]


    st.caption(
        f"Showing {len(view)} of "
        f"{len(classification)} messages."
    )


    st.dataframe(
        view[
            [
                "message_id",
                "timestamp",
                "sender",
                "safe_message",
                "category",
                "confidence",
                "reason",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# TAB 3 — TASKS & EVENTS
# ============================================================

with tab3:

    tasks = pd.DataFrame(
        [
            x
            for x in tasks_events
            if x["type"] == "task"
        ]
    )


    events = pd.DataFrame(
        [
            x
            for x in tasks_events
            if x["type"] == "meeting"
        ]
    )


    st.subheader(
        f"Tasks ({len(tasks)})"
    )


    if not tasks.empty:

        st.dataframe(
            tasks,
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.info(
            "No tasks were extracted."
        )


    st.subheader(
        f"Meetings / Events ({len(events)})"
    )


    if not events.empty:

        st.dataframe(
            events,
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.info(
            "No meetings or events were extracted."
        )


    unresolved = pd.DataFrame(
        [
            x
            for x in tasks_events
            if x.get("unresolved_fields")
        ]
    )


    st.subheader(
        f"Unresolved / Incomplete Information "
        f"({len(unresolved)})"
    )


    if not unresolved.empty:

        st.warning(
            "The system does not invent missing information. "
            "Missing date, time, or person fields remain "
            "null and are explicitly flagged."
        )


        st.dataframe(
            unresolved,
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.success(
            "No unresolved task/event fields were detected."
        )


# ============================================================
# TAB 4 — SENSITIVE INFORMATION
# ============================================================

with tab4:

    st.subheader(
        "Sensitive Information — Masked Only"
    )


    st.warning(
        "Raw sensitive values are intentionally "
        "never displayed."
    )


    sensitive_df = pd.DataFrame(
        sensitive
    )


    if not sensitive_df.empty:

        st.dataframe(
            sensitive_df,
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.success(
            "No sensitive information was detected."
        )


    st.caption(
        "High-risk credentials, payment, and identity "
        "values use do_not_store. Other sensitive information "
        "is recommended for local processing or confirmation."
    )


# ============================================================
# TAB 5 — MANDATORY IDS
# ============================================================

with tab5:

    st.subheader(
        "Mandatory Demonstration IDs"
    )


    st.caption(
        f"{summary['mandatory_ids_found']} of "
        f"15 mandatory IDs were processed."
    )


    st.dataframe(
        mandatory[
            [
                "message_id",
                "safe_message",
                "category",
                "confidence",
                "reason",
                "risk",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )


    st.markdown("---")


    st.subheader(
        "Mandatory-ID Checklist"
    )


    for msg_id in mandatory[
        "message_id"
    ].tolist():

        st.write(
            f"✅ {msg_id}"
        )