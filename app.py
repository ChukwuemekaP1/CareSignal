"""CareSignal — Regional Healthcare Pressure & Recovery Intelligence.

Application shell (no analytical modules yet). All performance data is synthetic.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"

EXPECTED_FILES = {
    "country.csv": {"table": "country", "expected_rows": 32},
    "date.csv": {"table": "date", "expected_rows": 28},
    "health_system.csv": {"table": "health_system", "expected_rows": 212},
    "fact_health_performance.csv": {"table": "health_performance", "expected_rows": 5936},
    "workforce.csv": {"table": "workforce", "expected_rows": 1484},
}

SYNTHETIC_NOTICE = (
    "All performance, workforce and spending figures are synthetic. "
    "Simulated for a training challenge — do not cite as real-world evidence."
)

st.set_page_config(
    page_title="CareSignal — Healthcare Pressure Intelligence",
    page_icon="💚",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root { --ink: #16323a; --teal: #0e7c7b; --mist: #eef5f4; }
    html, body, [class*="css"] { font-family: "Segoe UI", system-ui, sans-serif; }
    .hero { background: linear-gradient(135deg, #0e3b43 0%, #0e7c7b 100%);
            color: white; border-radius: 14px; padding: 2rem 2.2rem; margin-bottom: 1.2rem; }
    .hero h1 { margin: 0 0 .4rem 0; font-size: 2rem; }
    .hero p { margin: 0; opacity: .92; font-size: 1.05rem; }
    .notice { background: #fff7e6; border-left: 5px solid #e8a838; border-radius: 8px;
              padding: .8rem 1rem; margin: 1rem 0; color: #5b430a; }
    .card { background: white; border: 1px solid #e2e8ea; border-radius: 12px;
            padding: 1rem 1.2rem; margin-bottom: .8rem; }
    .metric-label { font-size: .8rem; color: #5b6b70; text-transform: uppercase;
                    letter-spacing: .04em; }
    .metric-value { font-size: 1.5rem; font-weight: 700; color: var(--ink); }
    section[data-testid="stSidebar"] { background-color: #f4f8f7; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def dataset_status() -> list[dict]:
    """Inspect raw CSVs on disk. Returns real file metadata only."""
    rows = []
    for filename, meta in EXPECTED_FILES.items():
        path = RAW_DIR / filename
        if not path.exists():
            rows.append({**meta, "file": filename, "found": False, "rows": None})
            continue
        try:
            with open(path, "r", encoding="utf-8-sig") as handle:
                line_count = sum(1 for _ in handle) - 1  # exclude header
            rows.append({**meta, "file": filename, "found": True, "rows": line_count})
        except OSError:
            rows.append({**meta, "file": filename, "found": False, "rows": None})
    return rows


def synthetic_banner() -> None:
    st.markdown(f'<div class="notice">⚠️ Synthetic data — {SYNTHETIC_NOTICE}</div>', unsafe_allow_html=True)


def setup_message(missing: list[str]) -> None:
    st.error(
        "Dataset not ready. Missing from `data/raw/`: " + ", ".join(f"`{name}`" for name in missing)
        + ". Place the five challenge CSVs there and reload — no results are shown until then."
    )


def page_overview(status: list[dict]) -> None:
    st.markdown(
        """
        <div class="hero">
          <h1>💚 CareSignal</h1>
          <p>Regional Healthcare Pressure &amp; Recovery Intelligence — 10Alytics Global Goals Hackathon 2026, Track 1: Health.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    synthetic_banner()
    missing = [item["file"] for item in status if not item["found"]]
    if missing:
        setup_message(missing)
        return

    st.subheader("Dataset at a glance")
    cols = st.columns(len(status))
    for col, item in zip(cols, status):
        col.markdown(
            f'<div class="card"><div class="metric-label">{item["table"]}</div>'
            f'<div class="metric-value">{item["rows"]:,}</div>'
            f'<div class="metric-label">rows on disk</div></div>',
            unsafe_allow_html=True,
        )

    chart_df = pd.DataFrame([{"table": item["table"], "rows": item["rows"]} for item in status])
    fig = px.bar(
        chart_df,
        x="table",
        y="rows",
        title="Rows per table (file inventory — synthetic data)",
        labels={"table": "Table", "rows": "Rows"},
    )
    fig.update_layout(height=360, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Pandemic phases")
    st.table(
        pd.DataFrame(
            [
                {"Phase": "Pre-Pandemic", "Quarters": "2018 Q1 – 2020 Q1"},
                {"Phase": "Acute Pandemic", "Quarters": "2020 Q2 – 2021 Q3"},
                {"Phase": "Recovery", "Quarters": "2021 Q4 – 2022 Q4"},
                {"Phase": "Post-Pandemic", "Quarters": "2023 Q1 – 2024 Q4"},
            ]
        )
    )


def page_radar(status: list[dict]) -> None:
    st.header("📡 Regional Pressure Radar")
    synthetic_banner()
    st.write(
        "The radar flags regions where ICU strain, ED pressure, elective waiting lists and "
        "workforce pressure overlap in the same quarter. Every cutoff below is transparent "
        "and adjustable — there is no hidden composite or AI score."
    )
    missing = [item["file"] for item in status if not item["found"]]
    if missing:
        setup_message(missing)
        return

    st.subheader("Scenario thresholds")
    left, right = st.columns(2)
    with left:
        icu = st.slider("ICU occupancy at or above (%)", 50, 100, 90)
        elective = st.slider("Elective wait at or above (weeks)", 0, 30, 12)
        burnout = st.slider("Burnout index at or above (0–100)", 0, 100, 60)
    with right:
        ed = st.slider("ED 4-hour performance at or below (%)", 0, 100, 75)
        vacancy = st.slider("Vacancy rate at or above (%)", 0, 30, 10)
        min_fronts = st.slider("Minimum fronts breached to flag a region", 2, 4, 2)

    st.markdown(
        f"""
        <div class="card">
          <b>Active scenario:</b> ICU ≥ {icu}% · ED ≤ {ed}% · elective ≥ {elective} wks ·
          vacancy ≥ {vacancy}% or burnout ≥ {burnout} · flag when ≥ {min_fronts} of 4 fronts breach.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.info(
        "Analytical module not built yet — no regions are flagged in this shell stage. "
        "Thresholds above are the agreed defaults from `docs/METHODOLOGY.md`."
    )


def page_methodology() -> None:
    st.header("📐 Methodology")
    synthetic_banner()
    st.write(
        "Full detail lives in `docs/METHODOLOGY.md`. In short: simple threshold rules over "
        "named columns, an overlap rule across the four fronts, and sensitivity runs under "
        "stricter and looser scenarios. Workforce rows are annual (Q4 survey) and are marked "
        "as such when joined to quarterly performance."
    )
    st.table(
        pd.DataFrame(
            [
                {"Signal": "ICU strain", "Column": "icu_occupancy_pct", "Default": "≥ 90%"},
                {"Signal": "ED pressure", "Column": "ed_4hr_pct", "Default": "≤ 75%"},
                {"Signal": "Elective backlog", "Column": "elective_wait_weeks", "Default": "≥ 12 wks"},
                {"Signal": "Staff vacancies", "Column": "vacancy_rate_pct", "Default": "≥ 10%"},
                {"Signal": "Staff burnout", "Column": "burnout_index", "Default": "≥ 60"},
            ]
        )
    )


def page_data(status: list[dict]) -> None:
    st.header("🗂️ Data & Setup")
    synthetic_banner()
    df = pd.DataFrame(
        [
            {
                "File": item["file"],
                "Found": "✅" if item["found"] else "❌",
                "Rows on disk": item["rows"] if item["rows"] is not None else "—",
                "Expected": item["expected_rows"],
            }
            for item in status
        ]
    )
    st.table(df)
    missing = [item["file"] for item in status if not item["found"]]
    if missing:
        setup_message(missing)
    else:
        st.success("All five CSVs are present. Analytical modules land next.")


status = dataset_status()
found_count = sum(1 for item in status if item["found"])

with st.sidebar:
    st.title("💚 CareSignal")
    st.caption("Healthcare Pressure Intelligence")
    page = st.radio(
        "Navigate",
        ["Overview", "Regional Pressure Radar", "Methodology", "Data & Setup"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption(f"Dataset: {found_count}/5 files found")
    st.caption("⚠️ Synthetic data — not real-world evidence.")

if page == "Overview":
    page_overview(status)
elif page == "Regional Pressure Radar":
    page_radar(status)
elif page == "Methodology":
    page_methodology()
else:
    page_data(status)

st.divider()
st.caption("CareSignal · 10Alytics Hackathon 2026 · Synthetic training data throughout.")
