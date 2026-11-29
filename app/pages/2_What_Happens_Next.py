from datetime import date

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.database import get_daily_interest, get_news_articles
from utils.predictions import load_predictions, resolve_prediction, save_prediction
from utils.ui import apply_global_styles, render_sidebar_brand


st.set_page_config(page_title="What Happens Next? | Pop Culture Pulse", page_icon="⚡", layout="wide")
apply_global_styles()
render_sidebar_brand()


def scale(series: pd.Series) -> pd.Series:
    span = series.max() - series.min()
    return pd.Series(50.0, index=series.index) if span == 0 else 100 * (series - series.min()) / span


def build_scores(data: pd.DataFrame) -> pd.DataFrame:
    data = data.sort_values(["article_title", "pageview_date"])
    grouped = data.groupby("article_title")
    scores = grouped.agg(reach=("daily_views", "sum"), average=("daily_views", "mean"), volatility=("daily_views", "std"))
    first_week = grouped.head(7).groupby("article_title")["daily_views"].mean()
    latest_week = grouped.tail(7).groupby("article_title")["daily_views"].mean()
    scores["momentum"] = (latest_week / first_week).replace([np.inf, -np.inf], np.nan).fillna(1)
    scores["steadiness"] = 1 / (1 + scores["volatility"] / scores["average"])
    scores["reach_score"] = scale(scores["reach"])
    scores["momentum_score"] = scale(scores["momentum"])
    scores["steadiness_score"] = scale(scores["steadiness"])
    scores["underdog_score"] = 100 - scores["reach_score"]
    return scores.reset_index()


daily = get_daily_interest().copy()
if daily.empty:
    st.warning("Run the Wikimedia pipeline before launching the simulator.")
    st.stop()

daily["pageview_date"] = pd.to_datetime(daily["pageview_date"])
scores = build_scores(daily)
titles = scores["article_title"].tolist()
default_a = st.session_state.get("arena_title_a", titles[0])
default_b = st.session_state.get("arena_title_b", titles[1])
if default_a not in titles:
    default_a = titles[0]
if default_b not in titles or default_b == default_a:
    default_b = next(title for title in titles if title != default_a)

st.markdown("""
<div class="sim-stage">
  <div class="sim-kicker">Pop Culture Pulse presents</div>
  <div class="sim-versus">WHAT HAPPENS <span>NEXT?</span></div>
  <div>Pick the clash, tune the crowd, and call the next move before the data does.</div>
</div>
""", unsafe_allow_html=True)

st.markdown("### 1 · Pick the main event")
pick_a, versus, pick_b = st.columns([1, 0.18, 1])
with pick_a:
    contender_a = st.selectbox("Challenger A", titles, index=titles.index(default_a), key="simulator_title_a")
with versus:
    st.markdown("<div style='padding-top:2.4rem;text-align:center;color:#f472b6;font-weight:900'>VS</div>", unsafe_allow_html=True)
with pick_b:
    contender_b = st.selectbox("Challenger B", titles, index=titles.index(default_b), key="simulator_title_b")

if contender_a == contender_b:
    st.warning("A clash needs two different titles.")
    st.stop()

st.session_state["arena_title_a"] = contender_a
st.session_state["arena_title_b"] = contender_b

st.divider()
st.markdown("### 2 · Tune the crowd")
st.caption("These controls reveal the winner according to your version of hype.")
control_a, control_b, control_c, control_d = st.columns(4)
with control_a:
    reach_weight = st.slider("Legacy fanbase", 0, 100, 35, 5)
with control_b:
    momentum_weight = st.slider("Fresh momentum", 0, 100, 40, 5)
with control_c:
    steadiness_weight = st.slider("Staying power", 0, 100, 15, 5)
with control_d:
    underdog_weight = st.slider("Underdog energy", 0, 100, 10, 5)

weight_total = reach_weight + momentum_weight + steadiness_weight + underdog_weight
if weight_total == 0:
    st.info("Turn up at least one crowd-control slider to run the simulation.")
    st.stop()

scores["simulation_score"] = (
    scores["reach_score"] * reach_weight
    + scores["momentum_score"] * momentum_weight
    + scores["steadiness_score"] * steadiness_weight
    + scores["underdog_score"] * underdog_weight
) / weight_total
matchup = scores[scores["article_title"].isin([contender_a, contender_b])].sort_values("simulation_score", ascending=False)
winner, runner_up = matchup.iloc[0], matchup.iloc[1]
winner_share = winner["simulation_score"] / matchup["simulation_score"].sum() * 100

st.divider()
st.markdown("### 3 · Run the next-round simulation")
result_a, result_b, result_c = st.columns(3)
result_a.metric(winner["article_title"], f"{winner['simulation_score']:.1f}", "Projected winner")
result_b.metric(runner_up["article_title"], f"{runner_up['simulation_score']:.1f}", "Challenger")
result_c.metric("Win probability", f"{winner_share:.0f}%", "Your simulation")
st.markdown(f"""
<div class="hype-result"><div class="sim-kicker">Simulation result</div>
<h3>{winner['article_title']} takes this round.</h3>
<div>Your crowd settings give it a {winner_share:.0f}% edge over {runner_up['article_title']}.</div></div>
""", unsafe_allow_html=True)

radar = go.Figure()
for _, contender in matchup.iterrows():
    radar.add_trace(go.Scatterpolar(
        r=[contender["reach_score"], contender["momentum_score"], contender["steadiness_score"], contender["underdog_score"]],
        theta=["Fanbase", "Momentum", "Staying power", "Underdog"], fill="toself", name=contender["article_title"]
    ))
radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])), template="plotly_dark", margin=dict(t=24, b=18, l=30, r=30), legend=dict(orientation="h", y=-0.15))
st.plotly_chart(radar, width="stretch")

st.divider()
prediction_col, replay_col = st.columns([1.05, 0.95])
with prediction_col:
    st.markdown("### Lock your call")
    st.caption("Predictions are kept locally and scored when future data arrives.")
    player_name = st.text_input("Your name", placeholder="e.g. Sumit")
    call_title = st.selectbox("Who are you backing?", [contender_a, contender_b])
    call = st.radio("Your call", ["Rises next week", "Stays steady", "Falls next week"], horizontal=True)
    call_date = st.date_input("Prediction date", value=date.today())
    if st.button("Lock my call", type="primary", width="stretch"):
        if not player_name.strip():
            st.warning("Add your name before locking your call.")
        else:
            save_prediction(player_name, call_title, call, call_date)
            st.success(f"Locked in: {player_name} backs {call_title}.")

with replay_col:
    st.markdown("### Attention replay")
    replay_date = st.slider("Move through the attention race", min_value=daily["pageview_date"].min().date(), max_value=daily["pageview_date"].max().date(), value=daily["pageview_date"].max().date())
    replay = daily[daily["pageview_date"].dt.date <= replay_date]
    replay_totals = replay.groupby("article_title")["daily_views"].sum().sort_values(ascending=False)
    st.bar_chart(replay_totals.head(6))
    st.caption(f"Leader on {replay_date:%d %b %Y}: {replay_totals.index[0]}")

st.divider()
st.markdown("### Prediction board")
prediction_rows = []
for record in load_predictions():
    outcome, summary = resolve_prediction(record, daily)
    prediction_rows.append({"Player": record["name"], "Title": record["title"], "Call": record["prediction"], "Date": record["prediction_date"], "Result": outcome, "Outcome": summary})
if prediction_rows:
    board = pd.DataFrame(prediction_rows)
    score_a, score_b, score_c = st.columns(3)
    score_a.metric("Predictions logged", len(board))
    score_b.metric("Successful calls", int((board["Result"] == "Succeeded").sum()))
    score_c.metric("Waiting for data", int((board["Result"] == "Pending").sum()))
    st.dataframe(board, width="stretch", hide_index=True)
else:
    st.info("No calls on the board yet. Make the first one.")

news = get_news_articles()
if news is not None and not news.empty:
    st.caption(f"News pulse: {len(news)} processed GDELT articles are available for enrichment.")
st.caption("Simulation scores are transparent, user-weighted interpretations of observed Wikipedia pageviews — not commercial forecasts.")
