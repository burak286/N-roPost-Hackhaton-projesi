from __future__ import annotations

import streamlit as st

from domain.models import AnalysisMode


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: #101216;
            color: #f5f7fb;
        }
        .np-header {
            padding: 1.2rem 0 0.6rem;
            border-bottom: 1px solid rgba(255,255,255,0.08);
            margin-bottom: 1.2rem;
        }
        .np-title {
            font-size: 2.3rem;
            font-weight: 800;
            letter-spacing: 0;
            margin: 0;
        }
        .np-subtitle {
            color: #aeb7c8;
            margin-top: 0.2rem;
            font-size: 1.05rem;
        }
        .np-panel {
            border: 1px solid rgba(255,255,255,0.1);
            background: #171a21;
            border-radius: 8px;
            padding: 1rem;
        }
        .np-badge {
            display: inline-block;
            padding: 0.25rem 0.55rem;
            border-radius: 999px;
            background: rgba(93, 214, 183, 0.12);
            color: #75e0c1;
            border: 1px solid rgba(117,224,193,0.35);
            font-size: 0.82rem;
            margin-bottom: 0.5rem;
        }
        div[data-testid="stMetric"] {
            background: #171a21;
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 8px;
            padding: 0.8rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        """
        <div class="np-header">
          <div class="np-badge">Yapay zeka destekli sosyal medya analiz sistemi</div>
          <h1 class="np-title">NöroPost</h1>
          <div class="np-subtitle">Paylaşmadan önce beynine sor</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def mode_selector() -> AnalysisMode:
    option = st.radio(
        "Analiz modu",
        options=[
            AnalysisMode.OWN_POST,
            AnalysisMode.COMPETITOR,
        ],
        format_func=lambda mode: mode.label,
        horizontal=True,
    )
    if option is AnalysisMode.OWN_POST:
        st.caption("Kendi gönderini paylaşmadan önce dikkat, beyin aktivasyonu ve iyileştirme açısından test et.")
    else:
        st.caption("Rakip veya ilham aldığın gönderinin neden etkili olabileceğini tersine mühendislikle incele.")
    return option


def render_progress_placeholder() -> tuple[object, object]:
    status = st.empty()
    progress = st.progress(0)
    return status, progress


def update_progress(status: object, progress: object, message: str, value: int) -> None:
    status.info(message)
    progress.progress(value)

