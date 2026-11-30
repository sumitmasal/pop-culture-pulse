
from html import escape

import streamlit as st
import pandas as pd
import plotly.express as px

from utils.database import (
    get_daily_interest,
    get_movie_metadata,
    get_tracked_titles,
)

st.set_page_config(
    page_title="Pop Culture Pulse",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)
from utils.ui import (
    apply_global_styles,
    render_sidebar_brand,
    render_title_cover,
)

apply_global_styles()
render_sidebar_brand()
# ---------- Styling ----------

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 34px;
        border-radius: 18px;
        background: radial-gradient(circle at 88% 12%, rgba(244,114,182,0.22), transparent 24%), radial-gradient(circle at 76% 86%, rgba(34,211,238,0.15), transparent 28%), linear-gradient(115deg, #171b2e, #29203c, #171b2e);
        border: 1px solid rgba(196,181,253,0.26);
        margin-bottom: 25px;
        box-shadow: 0 18px 42px rgba(0,0,0,0.20);
    }

    .hero-label {
        display: inline-block;
        color: #d8b4fe;
        background: rgba(168,85,247,0.16);
        border: 1px solid rgba(216,180,254,0.25);
        border-radius: 999px;
        padding: 5px 10px;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    .hero-title {
        font-size: clamp(38px, 5.4vw, 62px);
        font-weight: 900;
        line-height: 1.08;
        margin: 12px 0;
        color: white;
        letter-spacing: -0.06em;
    }

    .hero-title span {
        background: linear-gradient(90deg, #f9a8d4, #c4b5fd, #67e8f9);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
    }

    .hero-subtitle {
        color: #c6c4d3;
        font-size: 16px;
        max-width: 650px;
    }

    .movie-card {
        padding: 16px;
        border-radius: 14px;
        background: #171923;
        border: 1px solid rgba(255,255,255,0.10);
        height: 100%;
    }

    .section-label {
        color: #a99af5;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.035);
        padding: 15px;
        border-radius: 12px;
        border: 1px solid rgba(255,255,255,0.08);
    }

    .footer-note {
        color: #92929e;
        font-size: 12px;
        text-align: center;
        padding-top: 25px;
    }

    .battle-stage {
        position: relative;
        overflow: hidden;
        min-height: 600px;
        height: calc(100vh - 255px);
        max-height: 760px;
        margin: 22px 0 16px;
        border: 1px solid rgba(196,181,253,0.30);
        border-radius: 24px;
        background: radial-gradient(circle at 50% 44%, rgba(244,114,182,0.18), transparent 18%), radial-gradient(circle at 50% 44%, rgba(34,211,238,0.14), transparent 32%), linear-gradient(135deg, #18122e, #0d1424 55%, #1d1534);
        box-shadow: 0 24px 55px rgba(0,0,0,0.34);
    }

    .battle-stage::before {
        content: "";
        position: absolute;
        inset: 0;
        opacity: 0.35;
        background: repeating-linear-gradient(115deg, transparent 0, transparent 26px, rgba(255,255,255,0.025) 27px, transparent 29px);
    }

    .battle-hot {
        position: absolute;
        z-index: 4;
        top: 30px;
        left: 50%;
        transform: translateX(-50%);
        color: #fb7185;
        font-size: 0.72rem;
        font-weight: 900;
        letter-spacing: 0.22em;
        text-transform: uppercase;
        text-shadow: 0 0 18px rgba(251,113,133,0.80);
    }

    .battle-title {
        position: absolute;
        z-index: 4;
        top: 58px;
        left: 50%;
        width: min(92%, 820px);
        transform: translateX(-50%);
        color: #f8fafc;
        font-size: clamp(1.6rem, 4vw, 3.5rem);
        font-weight: 900;
        letter-spacing: -0.06em;
        line-height: 0.96;
        text-align: center;
        text-shadow: 0 5px 30px rgba(0,0,0,0.60);
    }

    .battle-title span { color: #f472b6; font-size: 0.58em; letter-spacing: 0.12em; vertical-align: middle; }

    .battle-fighter {
        position: absolute;
        z-index: 2;
        top: 145px;
        width: min(40%, 430px);
        height: min(58%, 440px);
        object-fit: cover;
        border-radius: 20px;
        border: 1px solid rgba(255,255,255,0.20);
        box-shadow: 0 20px 42px rgba(0,0,0,0.48);
    }

    .battle-fighter.left { left: 7%; transform: rotate(-5deg); animation: leftCharge 4.2s ease-in-out infinite; }
    .battle-fighter.right { right: 7%; transform: rotate(5deg); animation: rightCharge 4.2s ease-in-out infinite; }

    .battle-impact {
        position: absolute;
        z-index: 3;
        top: 45%;
        left: 50%;
        width: 92px;
        height: 92px;
        transform: translate(-50%, -50%);
        display: grid;
        place-items: center;
        border: 2px solid rgba(255,255,255,0.68);
        border-radius: 50%;
        background: radial-gradient(circle, #fdf2f8 0, #fb7185 25%, #a855f7 55%, transparent 68%);
        color: #111827;
        font-size: 1.25rem;
        font-weight: 950;
        box-shadow: 0 0 38px rgba(244,114,182,0.90);
        animation: impactPulse 1.35s ease-in-out infinite;
    }

    .battle-impact::before, .battle-impact::after {
        content: "";
        position: absolute;
        border: 1px solid rgba(103,232,249,0.72);
        border-radius: 50%;
        animation: impactRing 1.7s ease-out infinite;
    }
    .battle-impact::before { inset: -22px; }
    .battle-impact::after { inset: -48px; animation-delay: 0.55s; }

    .battle-copy {
        position: absolute;
        z-index: 4;
        right: 5%;
        bottom: 34px;
        width: min(41%, 390px);
        padding: 18px 20px;
        border-left: 3px solid #22d3ee;
        border-radius: 12px;
        background: rgba(8,15,30,0.78);
        box-shadow: 0 12px 28px rgba(0,0,0,0.30);
        color: #dbeafe;
        line-height: 1.5;
    }
    .battle-copy strong { color: #67e8f9; }

    .arena-launch-note {
        color: #a5b4fc;
        font-size: 0.78rem;
        font-weight: 750;
        letter-spacing: 0.12em;
        text-align: center;
        text-transform: uppercase;
    }

    .arena-launch div[data-testid="stButton"] button {
        min-height: 52px;
        border: 1px solid rgba(103,232,249,0.60);
        background: linear-gradient(100deg, #7c3aed, #db2777);
        box-shadow: 0 10px 28px rgba(147,51,234,0.35);
        font-size: 1rem;
        letter-spacing: 0.02em;
    }

    .arena-launch div[data-testid="stButton"] button:hover {
        border-color: #e0f2fe;
        color: white;
        transform: translateY(-2px);
    }

    .battle-previous {
        position: absolute;
        z-index: 4;
        left: 5%;
        bottom: 38px;
        color: #c4b5fd;
        font-size: 0.74rem;
        font-weight: 750;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }

    @keyframes leftCharge {
        0%, 100% { transform: translateX(0) rotate(-5deg); }
        42% { transform: translateX(3vw) rotate(-1deg); }
        50% { transform: translateX(7vw) rotate(2deg) scale(1.03); }
        58% { transform: translateX(3vw) rotate(-1deg); }
    }
    @keyframes rightCharge {
        0%, 100% { transform: translateX(0) rotate(5deg); }
        42% { transform: translateX(-3vw) rotate(1deg); }
        50% { transform: translateX(-7vw) rotate(-2deg) scale(1.03); }
        58% { transform: translateX(-3vw) rotate(1deg); }
    }
    @keyframes impactPulse { 0%, 100% { transform: translate(-50%, -50%) scale(0.92); } 50% { transform: translate(-50%, -50%) scale(1.12); } }
    @keyframes impactRing { 0% { transform: scale(0.55); opacity: 0.95; } 100% { transform: scale(1.45); opacity: 0; } }

    @media (max-width: 760px) {
        .battle-stage { min-height: 650px; height: 650px; }
        .battle-fighter { top: 175px; width: 43%; height: 310px; }
        .battle-fighter.left { left: 3%; }
        .battle-fighter.right { right: 3%; }
        .battle-copy { left: 5%; right: 5%; bottom: 25px; width: auto; }
        .battle-previous { bottom: 146px; }
    }
</style>
""", unsafe_allow_html=True)

# ---------- Load data ----------

try:
    daily = get_daily_interest()
    movies = get_movie_metadata()
    catalogue = {
        title["title"]: title
        for title in get_tracked_titles()
    }
except Exception as error:
    st.error(f"Unable to load project data: {error}")
    st.stop()

if daily.empty:
    st.warning("Project data is not available yet.")
    st.stop()

daily["pageview_date"] = pd.to_datetime(daily["pageview_date"])

latest_date = daily["pageview_date"].max()
first_date = daily["pageview_date"].min()


def cover_url(title: str) -> str | None:
    """Return the best available artwork URL for a featured matchup."""

    movie_rows = movies[movies["title"] == title]
    if not movie_rows.empty:
        poster_path = movie_rows.iloc[0]["poster_path"]
        if pd.notna(poster_path) and poster_path:
            return "https://image.tmdb.org/t/p/w500" + str(poster_path)
    return catalogue.get(title, {}).get("image_url")


def battle_stage_markup() -> str:
    """Create a full-screen animated Hot Now matchup scene."""

    avengers = escape(cover_url("Avengers: Doomsday") or "", quote=True)
    dune = escape(cover_url("Dune: Part Three") or "", quote=True)
    return (
        "<section class='battle-stage'>"
        "<div class='battle-hot'>🔥 Hot now · featured clash</div>"
        "<div class='battle-title'>Avengers: Doomsday <span>VS</span> Dune: Part Three</div>"
        f"<img class='battle-fighter left' src='{avengers}' alt='Avengers Doomsday'>"
        f"<img class='battle-fighter right' src='{dune}' alt='Dune Part Three'>"
        "<div class='battle-impact'>VS</div>"
        "<div class='battle-previous'>Previous clash · GTA VI <span style='color:#f472b6'>VS</span> Avengers</div>"
        "<div class='battle-copy'><strong>Read the battle. Call the next move.</strong><br>Pop Culture Pulse turns live attention into head-to-head matchups—then lets you make a prediction before next week’s data lands.</div>"
        "</section>"
    )

# ---------- Hero ----------

st.markdown("""
<div class="hero">
    <div class="hero-label">Live culture scoreboard</div>
    <div class="hero-title">Attention has<br><span>entered the arena.</span></div>
    <div class="hero-subtitle">
        Track the clashes, momentum and attention signals behind
        entertainment's biggest moments.
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown(battle_stage_markup(), unsafe_allow_html=True)

launch_left, launch_center, launch_right = st.columns([1, 1.15, 1])
with launch_center:
    st.markdown("<div class='arena-launch-note'>Ready to choose a winner?</div>", unsafe_allow_html=True)
    st.markdown("<div class='arena-launch'>", unsafe_allow_html=True)
    if st.button("⚔️ Enter the Arena", type="primary", width="stretch"):
        st.session_state["arena_title_a"] = "Avengers: Doomsday"
        st.session_state["arena_title_b"] = "Dune: Part Three"
        st.switch_page("pages/1_Battle_Arena.py")
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown(
    f"<div class='section-label'>CURRENTLY TRACKING · "
    f"{daily['article_title'].nunique()} TITLES · DATA THROUGH {latest_date:%d %b %Y}</div>",
    unsafe_allow_html=True,
)

st.write("")

# ---------- Tracked-title cards ----------

tracked_titles = sorted(daily["article_title"].unique())

for card_start in range(0, len(tracked_titles), 2):
    for column, title in zip(
        st.columns(2),
        tracked_titles[card_start:card_start + 2],
    ):
        movie_rows = movies[movies["title"] == title]
        title_data = daily[daily["article_title"] == title]
        catalogue_title = catalogue.get(title, {})

        with column:
            with st.container(border=True, height=590):
                st.subheader(title)

                category = catalogue_title.get("category", "title")
                st.markdown(
                    f"<span class='title-chip'>{category}</span>",
                    unsafe_allow_html=True,
                )

                if not movie_rows.empty:
                    movie = movie_rows.iloc[0]

                    if pd.notna(movie["poster_path"]):
                        poster_url = (
                            "https://image.tmdb.org/t/p/w500"
                            + movie["poster_path"]
                        )
                        render_title_cover(poster_url, title)

                    if pd.notna(movie["overview"]) and movie["overview"]:
                        with st.expander("Read synopsis"):
                            st.write(movie["overview"])

                    if pd.notna(movie["release_date"]):
                        st.caption(
                            f"Release date: {movie['release_date']}"
                        )
                else:
                    image_url = catalogue_title.get("image_url")
                    if image_url:
                        render_title_cover(image_url, title)
                    st.caption(
                        "Wikipedia attention data "
                        "• Metadata refresh pending"
                    )

                total = int(title_data["daily_views"].sum())
                latest_views = int(
                    title_data.loc[
                        title_data["pageview_date"] == latest_date,
                        "daily_views",
                    ].sum()
                )

                st.metric(
                    "Total Wikipedia pageviews",
                    f"{total:,}",
                )

                st.caption(
                    f"{latest_views:,} views on {latest_date:%d %b %Y}"
                )

# ---------- Overall metrics ----------

st.write("")
st.markdown("### The attention snapshot")

total_views = int(daily["daily_views"].sum())
total_days = daily["pageview_date"].nunique()
total_titles = daily["article_title"].nunique()

latest_total = int(
    daily.loc[daily["pageview_date"] == latest_date, "daily_views"].sum()
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total pageviews", f"{total_views:,}")
c2.metric("Titles tracked", total_titles)
c3.metric("Days of data", total_days)
c4.metric("Latest daily views", f"{latest_total:,}")

st.caption(
    f"Historical window: {first_date:%d %b %Y} – "
    f"{latest_date:%d %b %Y}"
)

# ---------- Attention chart ----------

st.write("")
st.markdown("### Attention over time")

fig = px.area(
    daily,
    x="pageview_date",
    y="daily_views",
    color="article_title",
    markers=True,
    labels={
        "pageview_date": "Date",
        "daily_views": "Daily pageviews",
        "article_title": "Title",
    },
    template="plotly_dark",
)

fig.update_layout(
    hovermode="x unified",
    legend_title_text="Tracked title",
    margin=dict(t=20, b=20),
)

st.plotly_chart(fig, width="stretch")

# ---------- Leading title ----------

totals = (
    daily.groupby("article_title")["daily_views"]
    .sum()
    .sort_values(ascending=False)
)

leader = totals.index[0]
leader_views = int(totals.iloc[0])

st.write("")
st.markdown("### Who is leading the attention race?")

st.markdown(
    f"**{leader}** leads the tracked Wikipedia pageviews "
    f"with **{leader_views:,} views** across this dataset."
)

st.caption(
    "Wikipedia pageviews measure attention to specific articles, "
    "not total audience interest or movie popularity."
)

st.write("")
st.divider()
st.markdown("### Start a clash")
st.caption("Choose the contenders here, then take them into Battle Arena.")

clash_left, clash_right, clash_action = st.columns([1, 1, 0.8])
home_titles = sorted(daily["article_title"].unique())
with clash_left:
    home_title_a = st.selectbox("First title", home_titles, key="home_title_a")
with clash_right:
    home_title_b = st.selectbox("Second title", home_titles, index=1 if len(home_titles) > 1 else 0, key="home_title_b")
with clash_action:
    st.write("")
    st.write("")
    if st.button("Start the clash", type="primary", width="stretch"):
        if home_title_a == home_title_b:
            st.warning("Choose two different titles to start a clash.")
        else:
            st.session_state["arena_title_a"] = home_title_a
            st.session_state["arena_title_b"] = home_title_b
            st.switch_page("pages/1_Battle_Arena.py")

# ---------- Navigation ----------

st.write("")
st.divider()

st.markdown("### Explore Pop Culture Pulse")

left, centre, right = st.columns(3)

with left:
    st.markdown("**⚔️ Battle Arena**")
    st.write(
        "Compare titles, explore daily trends, "
        "and investigate attention shifts."
    )
    if st.button("Enter Battle Arena", width="stretch"):
        st.switch_page("pages/1_Battle_Arena.py")

with centre:
    st.markdown("**⚡ What Happens Next?**")
    st.write(
        "Set your own scoring rules, make predictions, "
        "and replay the attention race."
    )
    if st.button("Open the simulator", width="stretch"):
        st.switch_page("pages/2_What_Happens_Next.py")

with right:
    st.markdown("**🎬 Movie Explorer**")
    st.write(
        "Explore tracked films, metadata, "
        "release information and popularity."
    )
    if st.button("Explore movies", width="stretch"):
        st.switch_page("pages/3_Movie_Explorer.py")

st.markdown(
    "<div class='footer-note'>"
    "POP CULTURE PULSE · DATA-DRIVEN ENTERTAINMENT INTELLIGENCE"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    "<div class='creator-credit'>"
    "Crafted by <strong>Sumit Masal</strong> · "
    "<a href='mailto:sumitmasal70@gmail.com'>sumitmasal70@gmail.com</a>"
    "</div>",
    unsafe_allow_html=True,
)
