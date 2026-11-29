
import streamlit as st
import pandas as pd

from utils.database import get_daily_interest, get_movie_metadata

st.set_page_config(
    page_title="Pulse Analyst",
    page_icon="🤖",
    layout="wide",
)
from utils.ui import apply_global_styles, render_sidebar_brand

apply_global_styles()
render_sidebar_brand()
st.title("🤖 Pulse Analyst")
st.caption("Ask questions. Explore the evidence. Understand the attention.")

daily = get_daily_interest().copy()
movies = get_movie_metadata().copy()

daily["pageview_date"] = pd.to_datetime(daily["pageview_date"])

titles = sorted(daily["article_title"].unique())

st.info(
    "Pulse Analyst currently uses verified project data and "
    "deterministic analysis. AI-generated explanations will be "
    "added in the next iteration."
)

questions = [
    "Which title is leading overall?",
    "Which title had the highest single-day attention?",
    "Which title has more consistent attention?",
    "What was the biggest attention spike?",
    "Compare the two titles.",
]

question = st.selectbox("What would you like to investigate?", questions)

if st.button("Analyse", type="primary"):
    st.divider()

    totals = (
        daily.groupby("article_title")["daily_views"]
        .sum()
        .sort_values(ascending=False)
    )

    daily_peak = daily.loc[daily["daily_views"].idxmax()]

    if question == "Which title is leading overall?":
        leader = totals.index[0]
        value = int(totals.iloc[0])

        st.subheader(f"{leader} is leading")
        st.metric("Total pageviews", f"{value:,}")

        st.write(
            f"Across the available dataset, {leader} accumulated "
            f"{value:,} Wikipedia pageviews."
        )

    elif question == "Which title had the highest single-day attention?":
        st.subheader("Highest single-day attention")

        st.metric(
            "Peak pageviews",
            f"{int(daily_peak['daily_views']):,}",
        )

        st.write(
            f"{daily_peak['article_title']} recorded its highest "
            f"observed day on "
            f"{daily_peak['pageview_date']:%d %B %Y}."
        )

    elif question == "Which title has more consistent attention?":
        volatility = (
            daily.groupby("article_title")["daily_views"]
            .agg(["mean", "std"])
        )

        volatility["coefficient_of_variation"] = (
            volatility["std"] / volatility["mean"]
        )

        most_consistent = (
            volatility["coefficient_of_variation"].idxmin()
        )

        st.subheader("Attention consistency")

        st.dataframe(
            volatility.round(3),
            width="stretch",
        )

        st.write(
            f"{most_consistent} has the lower coefficient of "
            "variation, indicating more consistent daily pageviews "
            "during the observed period."
        )

    elif question == "What was the biggest attention spike?":
        daily["previous_day_views"] = (
            daily.groupby("article_title")["daily_views"].shift(1)
        )

        daily["change"] = (
            daily["daily_views"] - daily["previous_day_views"]
        )

        spike = daily.loc[daily["change"].idxmax()]

        st.subheader("Largest day-over-day increase")

        st.metric(
            "Increase in pageviews",
            f"+{int(spike['change']):,}",
        )

        st.write(
            f"{spike['article_title']} experienced its largest "
            f"observed daily increase on "
            f"{spike['pageview_date']:%d %B %Y}."
        )

    elif question == "Compare the two titles.":
        comparison = (
            daily.groupby("article_title")
            .agg(
                total_views=("daily_views", "sum"),
                average_daily_views=("daily_views", "mean"),
                maximum_daily_views=("daily_views", "max"),
                active_days=("pageview_date", "nunique"),
            )
            .reset_index()
        )

        st.subheader("Head-to-head comparison")

        st.dataframe(
            comparison,
            width="stretch",
            hide_index=True,
        )

        st.bar_chart(
            comparison.set_index("article_title")["total_views"]
        )

    st.caption(
        "Evidence: Wikimedia Pageviews API. "
        "All figures are calculated from the currently loaded dataset."
    )

st.divider()

st.subheader("Available data")

col1, col2, col3 = st.columns(3)

col1.metric("Tracked titles", len(titles))
col2.metric("Daily records", len(daily))
col3.metric(
    "Observation window",
    f"{daily['pageview_date'].nunique()} days",
)

st.caption(
    "This is an analytical prototype, not yet a conversational LLM agent."
)
