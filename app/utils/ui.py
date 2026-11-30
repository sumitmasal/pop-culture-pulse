
from html import escape

import streamlit as st


def apply_global_styles():
    st.markdown(
        """
        <style>
        /* Main layout */
        .block-container {
            max-width: 1450px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        /* Typography */
        h1 {
            font-weight: 800 !important;
            letter-spacing: -1.5px;
        }

        h2, h3 {
            font-weight: 700 !important;
            letter-spacing: -0.5px;
        }

        p, label {
            line-height: 1.6;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            border-right: 1px solid rgba(255,255,255,0.08);
        }

        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: #aaa9bb;
        }

        /* Metrics */
        div[data-testid="stMetric"] {
            background: linear-gradient(
                135deg,
                rgba(167,139,250,0.12),
                rgba(34,211,238,0.04)
            );
            border: 1px solid rgba(167,139,250,0.22);
            border-radius: 14px;
            padding: 18px;
            box-shadow: 0 8px 22px rgba(0,0,0,0.14);
        }

        div[data-testid="stMetricLabel"] {
            color: #aaa9bb;
        }

        div[data-testid="stMetricValue"] {
            font-weight: 750;
        }

        /* Cards and expanders */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 16px;
            border-color: rgba(167,139,250,0.22);
            background: linear-gradient(
                150deg,
                rgba(36,31,62,0.80),
                rgba(19,23,38,0.78)
            );
            box-shadow: 0 12px 30px rgba(0,0,0,0.16);
        }

        div[data-testid="stExpander"] {
            border-radius: 12px;
            border-color: rgba(255,255,255,0.10);
        }

        /* Buttons */
        .stButton > button {
            border-radius: 10px;
            font-weight: 650;
            min-height: 42px;
            transition: all 0.2s ease;
        }

        .stButton > button:hover {
            border-color: #a78bfa;
            color: #c4b5fd;
        }

        /* Inputs */
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div {
            border-radius: 10px;
        }

        /* Dividers */
        hr {
            border-color: rgba(255,255,255,0.10);
        }

        /* Images */
        [data-testid="stImage"] img {
            border-radius: 12px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.28);
        }

        [data-testid="stImage"] {
            margin-bottom: 0.65rem;
        }

        .title-cover {
            width: 100%;
            height: 265px;
            object-fit: cover;
            object-position: center;
            display: block;
            border-radius: 12px;
            border: 1px solid rgba(196,181,253,0.25);
            box-shadow: 0 14px 30px rgba(0,0,0,0.30);
            margin: 0.25rem 0 0.85rem;
        }

        .title-chip {
            display: inline-block;
            color: #c4b5fd;
            background: rgba(139,92,246,0.16);
            border: 1px solid rgba(196,181,253,0.28);
            border-radius: 999px;
            font-size: 0.70rem;
            font-weight: 750;
            letter-spacing: 0.08em;
            padding: 0.22rem 0.55rem;
            text-transform: uppercase;
        }

        .hype-hero {
            padding: 30px;
            border: 1px solid rgba(34,211,238,0.25);
            border-radius: 18px;
            background: radial-gradient(
                circle at top right,
                rgba(34,211,238,0.16),
                transparent 38%
            ), linear-gradient(135deg, #211c3d, #121827 65%);
            box-shadow: 0 16px 36px rgba(0,0,0,0.22);
            margin-bottom: 1.25rem;
        }

        .hype-hero h1 {
            margin: 0.35rem 0;
            color: #f5f3ff;
        }

        .hype-kicker {
            color: #67e8f9;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.16em;
            text-transform: uppercase;
        }

        .hype-result {
            border-left: 4px solid #22d3ee;
            border-radius: 12px;
            background: rgba(34,211,238,0.08);
            padding: 16px 18px;
            margin: 0.5rem 0 1rem;
        }

        .sim-stage {
            padding: 32px;
            border: 1px solid rgba(34,211,238,0.24);
            border-radius: 20px;
            background: radial-gradient(circle at 15% 20%, rgba(236,72,153,0.16), transparent 28%), radial-gradient(circle at 85% 0%, rgba(34,211,238,0.18), transparent 30%), linear-gradient(135deg, #17132d, #111827 62%);
            box-shadow: 0 18px 42px rgba(0,0,0,0.28);
            margin-bottom: 1.25rem;
        }

        .sim-kicker {
            color: #67e8f9;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.18em;
            text-transform: uppercase;
        }

        .sim-versus {
            color: #f5f3ff;
            font-size: clamp(1.8rem, 4vw, 3.4rem);
            font-weight: 850;
            letter-spacing: -0.06em;
            line-height: 1.05;
            margin: 0.55rem 0;
        }

        .sim-versus span {
            color: #f472b6;
            font-size: 0.48em;
            letter-spacing: 0.12em;
            vertical-align: middle;
        }

        /* Footer */
        .pulse-footer {
            text-align: center;
            color: #777789;
            font-size: 11px;
            letter-spacing: 2px;
            padding: 30px 0 10px;
        }

        .pulse-eyebrow {
            color: #a78bfa;
            font-size: 11px;
            font-weight: 750;
            letter-spacing: 2px;
            text-transform: uppercase;
        }

        .pulse-muted {
            color: #aaa9bb;
        }

        .creator-credit {
            display: flex;
            align-items: center;
            justify-content: flex-end;
            gap: 0.4rem;
            color: #9998ad;
            font-size: 0.76rem;
            letter-spacing: 0.02em;
            padding: 0.6rem 0 0.2rem;
        }

        .creator-credit strong {
            color: #d8b4fe;
            font-weight: 700;
        }

        .creator-credit a {
            color: #67e8f9;
            text-decoration: none;
        }

        .creator-credit a:hover {
            text-decoration: underline;
        }

        @media (max-width: 640px) {
            .creator-credit {
                justify-content: center;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand():
    with st.sidebar:
        st.markdown("## 🎬 POP CULTURE")
        st.markdown("### PULSE")
        st.caption("Entertainment intelligence")
        st.divider()
        st.caption("TRACKING THE INTERNET'S ATTENTION")


def render_title_cover(image_url: str, alt_text: str):
    """Render consistently cropped cover artwork in title cards."""

    st.markdown(
        (
            f'<img class="title-cover" src="{escape(image_url, quote=True)}" '
            f'alt="{escape(alt_text, quote=True)} cover art">'
        ),
        unsafe_allow_html=True,
    )
