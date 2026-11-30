"""Shared design system and data access for CareSignal pages.

All numbers on screen come from ``src/`` engine functions; this module only
hosts styling, layout helpers and cached data handles. No analysis lives here.
"""

import streamlit as st

from src.data_loader import load_all
from src.panel import quarterly_panel, workforce_panel
from src.radar import build_regional_ranking
from src.thresholds import DEFAULT_THRESHOLDS

CSS = """
<style>
:root { --ink: #16323a; --teal: #0e7c7b; --red: #c0392b; --amber: #b7791f;
        --green: #1e8449; --mist: #eef5f4; }
html, body, [class*="css"] { font-family: "Segoe UI", system-ui, sans-serif; }
.hero { background: linear-gradient(135deg, #0e3b43 0%, #0e7c7b 100%);
        color: white; border-radius: 14px; padding: 1.6rem 1.8rem;
        margin-bottom: 1.1rem; }
.hero h1 { margin: 0 0 .3rem 0; font-size: 1.7rem; }
.hero p { margin: 0; opacity: .92; }
.notice { background: #fff7e6; border-left: 5px solid #e8a838; border-radius: 8px;
          padding: .7rem 1rem; margin: .9rem 0; color: #5b430a; }
.card { background: white; border: 1px solid #e2e8ea; border-radius: 12px;
        padding: 1rem 1.2rem; margin-bottom: .8rem; }
.kpi-label { font-size: .78rem; color: #5b6b70; text-transform: uppercase;
             letter-spacing: .04em; }
.kpi-value { font-size: 1.6rem; font-weight: 700; color: var(--ink); }
.kpi-sub { font-size: .85rem; color: #5b6b70; }
.pill { display: inline-block; border-radius: 999px; padding: .1rem .7rem;
        font-size: .8rem; font-weight: 600; color: white; margin: .1rem; }
.pill-red { background: var(--red); } .pill-amber { background: var(--amber); }
.pill-green { background: var(--green); } .pill-grey { background: #7f8c8d; }
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div:first-child,
div[data-testid="stSidebarContent"] { background-color: #dbe9e6; }
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span { color: #16323a; }
</style>
"""

SYNTHETIC = ("Synthetic data — all performance, workforce and spending figures "
             "are simulated for a training challenge, not real-world evidence.")


def apply_design() -> None:
    """Inject global CSS and the sidebar disclaimer. Call once per page."""
    st.markdown(CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.caption("💚 CareSignal · Healthcare Pressure Intelligence")
        st.caption("⚠️ " + SYNTHETIC)


def hero(title: str, subtitle: str) -> None:
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
                unsafe_allow_html=True)


def synthetic_banner() -> None:
    st.markdown(f'<div class="notice">⚠️ {SYNTHETIC}</div>', unsafe_allow_html=True)


def footer() -> None:
    st.divider()
    st.caption("CareSignal · 10Alytics Hackathon 2026 · Synthetic training data throughout.")


def kpi_card(label: str, value: str, sub: str = "") -> None:
    st.markdown(f'<div class="card"><div class="kpi-label">{label}</div>'
                f'<div class="kpi-value">{value}</div>'
                f'<div class="kpi-sub">{sub}</div></div>', unsafe_allow_html=True)


def pill(level: str, text: str) -> str:
    colour = {"red": "pill-red", "amber": "pill-amber", "green": "pill-green"}.get(
        level, "pill-grey")
    return f'<span class="pill {colour}">{text}</span>'


@st.cache_data(show_spinner="Loading validated datasets…")
def _load_cached() -> dict:
    """Tables, analysis panels and the regional ranking, computed once."""
    tables = load_all()
    quarterly = quarterly_panel(tables)
    workforce = workforce_panel(tables)
    ranking = build_regional_ranking(quarterly, workforce, DEFAULT_THRESHOLDS)
    return {"tables": tables, "quarterly": quarterly, "workforce": workforce,
            "ranking": ranking, "thresholds": DEFAULT_THRESHOLDS}


def get_data() -> dict:
    """Shared data handle. Missing or unreadable data shows a setup message
    instead of results — never a traceback, never placeholder numbers."""
    try:
        return _load_cached()
    except (FileNotFoundError, ValueError, OSError) as exc:
        st.error("Dataset not ready. " + str(exc) +
                 " Place the five challenge CSVs in `data/raw/` and reload — "
                 "no results are shown until then.")
        st.stop()
