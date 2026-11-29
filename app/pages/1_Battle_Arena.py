
import streamlit as st
import pandas as pd
import plotly.express as px

from utils.database import (
    get_daily_interest,
    get_movie_metadata,
    get_tracked_titles,
)

st.set_page_config(
    page_title="Battle Arena | Pop Culture Pulse",
    page_icon="⚔️",
    layout="wide",
)
from utils.ui import (
    apply_global_styles,
    render_sidebar_brand,
    render_title_cover,
)

apply_global_styles()
render_sidebar_brand()
st.title("⚔️ Battle Arena")
st.caption(
    "Two entertainment giants. One attention battlefield. "
    "Explore what the internet is watching."
)

# Load data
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
    st.warning("No data available yet.")
    st.stop()

daily["pageview_date"] = pd.to_datetime(daily["pageview_date"])

# Title selection
available_titles = sorted(daily["article_title"].unique())

col1, col2 = st.columns(2)

with col1:
    default_a = st.session_state.get("arena_title_a", "Dune: Part Three")
    title_a = st.selectbox(
        "First contender",
        available_titles,
        index=available_titles.index(default_a) if default_a in available_titles else 0,
        key="arena_title_a",
    )

with col2:
    default_b_title = st.session_state.get("arena_title_b", "Avengers: Doomsday")
    default_b = (
        available_titles.index(default_b_title)
        if default_b_title in available_titles else 1
    )

    title_b = st.selectbox(
        "Second contender",
        available_titles,
        index=default_b,
        key="arena_title_b",
    )

if title_a == title_b:
    st.warning("Select two different titles to compare.")
    st.stop()

# Date filter
min_date = daily["pageview_date"].min().date()
max_date = daily["pageview_date"].max().date()

date_range = st.date_input(
    "Explore date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.info("Select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range

if start_date > end_date:
    st.warning("Start date must be before end date.")
    st.stop()

filtered = daily[
    (daily["pageview_date"].dt.date >= start_date)
    & (daily["pageview_date"].dt.date <= end_date)
    & (daily["article_title"].isin([title_a, title_b]))
].copy()

if filtered.empty:
    st.warning("No data available for this date range.")
    st.stop()

# Calculate metrics from filtered daily records
totals = (
    filtered.groupby("article_title")["daily_views"]
    .sum()
    .to_dict()
)

views_a = int(totals.get(title_a, 0))
views_b = int(totals.get(title_b, 0))

winner = title_a if views_a >= views_b else title_b
difference = abs(views_a - views_b)

total_views = views_a + views_b

share_a = views_a / total_views * 100 if total_views else 0
share_b = views_b / total_views * 100 if total_views else 0

st.divider()

# Head-to-head metrics
st.subheader("The attention scoreboard")

metric1, metric2, metric3 = st.columns(3)

metric1.metric(title_a, f"{views_a:,}", f"{share_a:.1f}% of views")
metric2.metric(title_b, f"{views_b:,}", f"{share_b:.1f}% of views")
metric3.metric(
    "Attention leader",
    winner,
    f"{difference:,} more views",
)

st.caption(
    "Metrics represent English Wikipedia daily pageviews, "
    "not total audience size or overall popularity."
)

if st.button("Make your call in What Happens Next?", type="primary", width="stretch"):
    st.switch_page("pages/2_What_Happens_Next.py")

st.divider()

# Movie cards
st.subheader("Meet the contenders")

movie_cols = st.columns(2)

for column, title in zip(movie_cols, [title_a, title_b]):
    movie = movies[movies["title"] == title]
    title_total = int(
        filtered.loc[
            filtered["article_title"] == title,
            "daily_views",
        ].sum()
    )

    with column:
        with st.container(border=True, height=620):
            if not movie.empty:
                metadata = movie.iloc[0]

                if pd.notna(metadata["poster_path"]):
                    render_title_cover(
                        "https://image.tmdb.org/t/p/w500"
                        + metadata["poster_path"],
                        title,
                    )

                st.markdown(f"### {title}")
                category = catalogue.get(title, {}).get("category", "title")
                st.markdown(
                    f"<span class='title-chip'>{category}</span>",
                    unsafe_allow_html=True,
                )

                if pd.notna(metadata["overview"]) and metadata["overview"]:
                    st.write(metadata["overview"])

                st.caption(
                    f"Release date: {metadata['release_date']} "
                    f"| TMDB rating: {metadata['vote_average']}"
                )
            else:
                image_url = catalogue.get(title, {}).get("image_url")
                if image_url:
                    render_title_cover(image_url, title)

                st.markdown(f"### {title}")
                st.markdown("<span class='title-chip'>game</span>", unsafe_allow_html=True)
                st.caption(
                    "Wikipedia attention data is available. "
                    "TMDB metadata is not available yet."
                )

            st.metric("Wikipedia pageviews in selected range", f"{title_total:,}")

st.divider()

# Daily trend
st.subheader("Daily attention")

fig = px.line(
    filtered,
    x="pageview_date",
    y="daily_views",
    color="article_title",
    markers=True,
    labels={
        "pageview_date": "Date",
        "daily_views": "Wikipedia pageviews",
        "article_title": "Title",
    },
    template="plotly_dark",
)

fig.update_layout(
    hovermode="x unified",
    legend_title_text="Contender",
)

st.plotly_chart(fig, width="stretch")

# Rolling average
st.subheader("Sustained attention — 7-day rolling average")

rolling_fig = px.line(
    filtered,
    x="pageview_date",
    y="rolling_7_day_avg",
    color="article_title",
    markers=True,
    labels={
        "pageview_date": "Date",
        "rolling_7_day_avg": "Average daily pageviews",
        "article_title": "Title",
    },
    template="plotly_dark",
)

rolling_fig.update_layout(hovermode="x unified")

st.plotly_chart(rolling_fig, width="stretch")

# Cumulative attention
st.subheader("Cumulative attention")

cumulative_fig = px.line(
    filtered.sort_values("pageview_date"),
    x="pageview_date",
    y="cumulative_views",
    color="article_title",
    labels={
        "pageview_date": "Date",
        "cumulative_views": "Cumulative pageviews",
        "article_title": "Title",
    },
    template="plotly_dark",
)

cumulative_fig.update_layout(hovermode="x unified")

st.plotly_chart(cumulative_fig, width="stretch")

# Detailed records
with st.expander("Explore daily data"):
    st.dataframe(
        filtered[
            [
                "pageview_date",
                "article_title",
                "daily_views",
                "rolling_7_day_avg",
                "cumulative_views",
                "daily_rank",
            ]
        ].sort_values("pageview_date", ascending=False),
        width="stretch",
        hide_index=True,
    )

st.caption(
    "Data: Wikimedia Pageviews API and TMDB. "
    "Movie metadata provided by TMDB."
)
