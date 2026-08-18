import re
from pathlib import Path
import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
DATA_PATH = APP_DIR / "data" / "student_support_reports.csv"

REQUIRED_COLUMNS = [
    "report_id", "age_band", "channel", "report_text",
    "repeated_contact_signal", "threat_signal", "insult_signal",
    "exclusion_signal", "rumor_signal", "image_sharing_signal",
    "impersonation_signal", "public_humiliation_signal",
    "frequency_7d", "distress_signal", "school_attendance_impact",
    "safety_concern", "support_requested", "counselor_status"
]

SIGNAL_WEIGHTS = {
    "repeated_contact_signal": 7,
    "threat_signal": 15,
    "insult_signal": 8,
    "exclusion_signal": 7,
    "rumor_signal": 7,
    "image_sharing_signal": 11,
    "impersonation_signal": 12,
    "public_humiliation_signal": 10,
    "distress_signal": 10,
    "school_attendance_impact": 9,
    "safety_concern": 15,
}

LABELS = {
    "repeated_contact_signal": "Repeated contact",
    "threat_signal": "Threat signal",
    "insult_signal": "Insult / degrading language",
    "exclusion_signal": "Social exclusion",
    "rumor_signal": "Rumor / reputation signal",
    "image_sharing_signal": "Image-sharing concern",
    "impersonation_signal": "Impersonation signal",
    "public_humiliation_signal": "Public humiliation",
    "distress_signal": "Distress signal",
    "school_attendance_impact": "Attendance / school impact",
    "safety_concern": "Safety concern",
}

def load_data(upload=None):
    if upload is not None:
        df = pd.read_csv(upload)
    elif DATA_PATH.exists():
        df = pd.read_csv(DATA_PATH)
    else:
        return pd.DataFrame(columns=REQUIRED_COLUMNS)
    for c in REQUIRED_COLUMNS:
        if c not in df.columns:
            df[c] = "" if c in ["report_id","age_band","channel","report_text","support_requested","counselor_status"] else 0
    return df[REQUIRED_COLUMNS].copy()

def as_bool(v):
    if pd.isna(v):
        return False
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() in {"1","true","yes","y","present"}

def score_row(row):
    contributions = {}
    total = 0.0
    for col, weight in SIGNAL_WEIGHTS.items():
        active = as_bool(row.get(col, 0))
        value = weight if active else 0
        if col == "frequency_7d":
            value = min(float(row.get(col, 0) or 0) * 1.2, 10)
        contributions[col] = round(value, 1)
        total += value

    # Frequency is deliberately capped and treated as context, not proof.
    total = min(total, 100)
    if total >= 70:
        level = "Critical review"
    elif total >= 50:
        level = "High review"
    elif total >= 30:
        level = "Moderate review"
    else:
        level = "Lower review"

    return round(total, 1), level, contributions

def score_dataframe(df):
    rows = []
    for _, row in df.iterrows():
        score, level, contrib = score_row(row)
        rows.append((score, level, contrib))
    out = df.copy()
    out["support_screen_score"] = [x[0] for x in rows]
    out["review_level"] = [x[1] for x in rows]
    return out, rows

def keyword_screen(text):
    text = str(text or "").lower()
    groups = {
        "Threat / intimidation": r"\b(kill|hurt|threat|danger|beat|destroy|blackmail)\b",
        "Repeated targeting": r"\b(every day|again and again|repeatedly|keeps messaging|won't stop)\b",
        "Humiliation": r"\b(embarrass|humiliate|mock|ridicule|everyone saw)\b",
        "Rumor / reputation": r"\b(rumor|rumour|fake story|spread lies|gossip)\b",
        "Image / media concern": r"\b(photo|picture|video|image|screenshot)\b",
        "Impersonation": r"\b(fake account|pretending to be|impersonat)\b",
    }
    return [name for name, pattern in groups.items() if re.search(pattern, text)]

def action_for(level, safety=False):
    if safety or level == "Critical review":
        return "Prioritize prompt human review by a trained school counselor or designated safeguarding professional; follow the school's established safety and escalation procedures."
    if level == "High review":
        return "Route to trained human support promptly, preserve relevant context appropriately, and check whether the student wants additional support."
    if level == "Moderate review":
        return "Offer a supportive check-in and consider counselor review, especially if the pattern is repeated or worsening."
    return "Keep the report available for supportive follow-up; do not dismiss it solely because the screening level is lower."

st.set_page_config(
    page_title="SafeSignal Local",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
:root {
    --ink:#18324a; --muted:#607589; --line:#dce7ef; --paper:#ffffff;
    --soft:#f5f9fc; --blue:#2878c8; --teal:#159a8c; --amber:#c78319; --red:#c94b58;
}
.stApp { background: #f5f8fb; color: var(--ink); }
.block-container { max-width: 1420px; padding-top: 1.5rem; padding-bottom: 3rem; }
[data-testid="stSidebar"] { background: #ffffff; border-right:1px solid var(--line); }
h1,h2,h3 { color:var(--ink)!important; letter-spacing:-0.02em; }
p, label, .stMarkdown, .stCaption { color:var(--ink); }
.hero {
    background:linear-gradient(135deg,#ffffff 0%,#eef7ff 58%,#eaf9f6 100%);
    border:1px solid var(--line); border-radius:24px; padding:28px 32px;
    box-shadow:0 10px 35px rgba(38,73,105,.07);
}
.eyebrow { color:#2878c8; font-weight:800; letter-spacing:.12em; font-size:.75rem; text-transform:uppercase; }
.hero-title { font-size:2.45rem; font-weight:850; margin:.25rem 0 .5rem; color:#173149; }
.hero-copy { color:#607589; font-size:1rem; max-width:900px; line-height:1.65; }
.notice {
    background:#fffaf0; border:1px solid #f0ddb1; border-radius:14px;
    padding:13px 16px; color:#6d531c; font-size:.9rem;
}
.metric {
    background:#fff; border:1px solid var(--line); border-radius:18px;
    padding:18px 20px; min-height:112px; box-shadow:0 7px 24px rgba(38,73,105,.05);
}
.metric-label { color:#607589; font-size:.8rem; font-weight:750; text-transform:uppercase; letter-spacing:.07em; }
.metric-value { color:#18324a; font-size:1.9rem; font-weight:850; margin-top:5px; }
.card {
    background:#fff; border:1px solid var(--line); border-radius:18px; padding:20px;
    box-shadow:0 7px 24px rgba(38,73,105,.04);
}
.pill { display:inline-block; padding:6px 11px; border-radius:999px; background:#eef6ff; color:#2369a8; font-weight:750; font-size:.78rem; }
.small { color:#607589; font-size:.88rem; line-height:1.55; }
div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; }
.stButton>button { border-radius:11px; border:1px solid #cbdbe8; font-weight:750; }
</style>
""", unsafe_allow_html=True)

if "df" not in st.session_state:
    st.session_state.df = load_data()
    st.session_state.scored, st.session_state.details = score_dataframe(st.session_state.df)

st.sidebar.markdown("### 🧭 SafeSignal Local")
st.sidebar.caption("School cyberbullying early-support workspace")
page = st.sidebar.radio("Workspace", ["Overview", "Report Review", "Support Queue", "Data Lab", "Methodology"])

st.sidebar.markdown("---")
st.sidebar.markdown("**Privacy mode**")
st.sidebar.info("100% local processing. No external APIs. Use anonymized or authorized records only.")

st.markdown("""
<div class="hero">
<div class="eyebrow">LOCAL-FIRST · HUMAN REVIEW · EXPLAINABLE</div>
<div class="hero-title">🧭 SafeSignal Local</div>
<div class="hero-copy">
A privacy-conscious early-support workspace that screens anonymized school reports for
potential cyberbullying patterns and helps route cases toward trained human support.
The system identifies signals for review; it does not diagnose bullying, determine fault,
or replace counselors or safeguarding procedures.
</div>
</div>
""", unsafe_allow_html=True)
st.write("")

if page == "Overview":
    scored = st.session_state.scored
    if scored.empty:
        st.warning("No local records are available yet. Add a CSV from Data Lab.")
    else:
        total = len(scored)
        high = int((scored["support_screen_score"] >= 50).sum())
        safety = int(scored["safety_concern"].apply(as_bool).sum())
        supported = int((scored["counselor_status"].astype(str).str.lower() == "reviewed").sum())

        cols = st.columns(4)
        metrics = [("Reports screened", total), ("Priority review", high), ("Safety signals", safety), ("Human-reviewed", supported)]
        for c,(label,val) in zip(cols, metrics):
            c.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{val}</div></div>', unsafe_allow_html=True)

        st.write("")
        st.markdown('<div class="notice">⚠️ Screening support only: a higher score means more signals are present for human review. It does not establish that bullying occurred or identify a responsible person.</div>', unsafe_allow_html=True)
        st.write("")

        left,right = st.columns([1.15,.85])
        with left:
            st.markdown("### Review landscape")
            fig = px.histogram(scored, x="support_screen_score", nbins=10, title="Distribution of support-screen scores")
            fig.update_layout(height=340, margin=dict(l=10,r=10,t=50,b=10), paper_bgcolor="white", plot_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        with right:
            st.markdown("### Review levels")
            counts = scored["review_level"].value_counts().reset_index()
            counts.columns = ["review_level","count"]
            fig2 = px.bar(counts, x="review_level", y="count", title="Cases by review level")
            fig2.update_layout(height=340, margin=dict(l=10,r=10,t=50,b=10), paper_bgcolor="white", plot_bgcolor="white")
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("### Priority queue preview")
        preview = scored.sort_values("support_screen_score", ascending=False)[
            ["report_id","age_band","channel","support_screen_score","review_level","support_requested","counselor_status"]
        ].head(8)
        st.dataframe(preview, use_container_width=True, hide_index=True)

elif page == "Report Review":
    st.markdown("## Report Review")
    st.caption("Review one anonymized report at a time. Keep decisions with trained human staff.")
    scored = st.session_state.scored
    if scored.empty:
        st.info("Add a dataset in Data Lab first.")
    else:
        ids = scored["report_id"].astype(str).tolist()
        selected = st.selectbox("Select report", ids)
        row = scored[scored["report_id"].astype(str) == selected].iloc[0]
        score, level, contrib = score_row(row)

        a,b,c = st.columns(3)
        a.markdown(f'<div class="metric"><div class="metric-label">Screen score</div><div class="metric-value">{score:.1f}/100</div></div>', unsafe_allow_html=True)
        b.markdown(f'<div class="metric"><div class="metric-label">Review level</div><div class="metric-value" style="font-size:1.35rem">{level}</div></div>', unsafe_allow_html=True)
        c.markdown(f'<div class="metric"><div class="metric-label">Channel</div><div class="metric-value" style="font-size:1.35rem">{row["channel"]}</div></div>', unsafe_allow_html=True)

        st.write("")
        left,right = st.columns([1.05,.95])
        with left:
            st.markdown("### Anonymized report")
            st.markdown(f'<div class="card"><div class="small">{str(row["report_text"])}</div></div>', unsafe_allow_html=True)
            kws = keyword_screen(row["report_text"])
            if kws:
                st.markdown("**Local text signals:** " + " · ".join(kws))
            else:
                st.caption("No demonstration keywords were detected by the local text screen.")
        with right:
            st.markdown("### Why it was flagged")
            active = [(LABELS[k],v) for k,v in contrib.items() if v > 0 and k in LABELS]
            if active:
                for name,val in sorted(active, key=lambda x:x[1], reverse=True):
                    st.progress(min(val/15,1.0), text=f"{name} · {val:.1f} points")
            else:
                st.info("No configured risk/support signal was active.")
            st.markdown("### Suggested next step")
            st.markdown(f'<div class="card"><div class="small">{action_for(level, as_bool(row["safety_concern"]))}</div></div>', unsafe_allow_html=True)

        st.write("")
        st.markdown("### Human-review checklist")
        checklist = [
            "Confirm the report was received and the student has a safe way to communicate.",
            "Check for immediate safety concerns using the school's established safeguarding process.",
            "Avoid treating the score as proof; review context, repetition, impact, and corroborating information.",
            "Document only what is necessary and follow the school's privacy and retention rules.",
            "Offer supportive resources and follow the school's counselor / safeguarding workflow."
        ]
        for item in checklist:
            st.checkbox(item, key=f"check_{selected}_{item[:8]}")

elif page == "Support Queue":
    st.markdown("## Human Support Queue")
    st.caption("A triage view for trained school staff. This queue is not an automated disciplinary system.")
    scored = st.session_state.scored
    if scored.empty:
        st.info("No records.")
    else:
        threshold = st.slider("Show reports at or above this screening score", 0, 100, 50)
        q = scored[scored["support_screen_score"] >= threshold].sort_values("support_screen_score", ascending=False)
        st.write(f"**{len(q)} report(s)** meet the selected review threshold.")
        st.dataframe(q[
            ["report_id","age_band","channel","support_screen_score","review_level",
             "safety_concern","support_requested","counselor_status"]
        ], use_container_width=True, hide_index=True)
        if not q.empty:
            export = q.to_csv(index=False).encode("utf-8")
            st.download_button("Download local support-queue CSV", export, "support_queue.csv", "text/csv")

elif page == "Data Lab":
    st.markdown("## Local Data Lab")
    st.caption("CSV files are processed locally in this application.")
    st.markdown(f"**Required columns:** `{', '.join(REQUIRED_COLUMNS)}`")
    upload = st.file_uploader("Replace local anonymized report dataset", type=["csv"])
    if upload is not None:
        try:
            new_df = load_data(upload)
            missing = [c for c in REQUIRED_COLUMNS if c not in pd.read_csv(upload, nrows=0).columns]
            if missing:
                st.error("Missing required columns: " + ", ".join(missing))
            else:
                st.session_state.df = new_df
                st.session_state.scored, st.session_state.details = score_dataframe(new_df)
                st.success(f"Loaded {len(new_df)} local report(s).")
        except Exception as e:
            st.error(f"Could not load CSV: {e}")

    st.markdown("### Current dataset")
    st.dataframe(st.session_state.df.head(20), use_container_width=True, hide_index=True)
    if not st.session_state.scored.empty:
        st.download_button(
            "Export scored dataset",
            st.session_state.scored.to_csv(index=False).encode("utf-8"),
            "safesignal_scored_reports.csv",
            "text/csv"
        )

elif page == "Methodology":
    st.markdown("## Methodology & Responsible Use")
    st.markdown("""
### What the score means
The 0–100 score is a transparent screening index built from configured signals such as
threats, repeated contact, humiliation, image-sharing concerns, distress, attendance impact,
and safety concerns.

### What it does not mean
A score does **not** establish that cyberbullying occurred, identify a perpetrator,
determine intent, or predict future harm. It should never be used as the sole basis for
discipline, punishment, labeling, or exclusion.

### Routing principle
The product is designed to help a trained human notice potentially important reports and
decide whether additional supportive review is appropriate.

### Privacy
Use anonymized or appropriately authorized records. Avoid names, phone numbers, addresses,
student IDs, private account credentials, or unnecessary conversation content.

### Safety
If a report indicates immediate danger, follow the school's established safeguarding and
emergency procedures. This application does not replace those procedures.
""")
