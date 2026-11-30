
import streamlit as st
import pandas as pd

from utils.database import get_movie_metadata, get_tracked_titles

st.set_page_config(
    page_title="Movie Explorer | Pop Culture Pulse",
    page_icon="🎬",
    layout="wide",
)
from utils.ui import (
    apply_global_styles,
    render_sidebar_brand,
    render_title_cover,
)

apply_global_styles()
render_sidebar_brand()
st.title("🎬 Movie Explorer")
st.caption("Explore the titles shaping entertainment conversations.")

# Load data
try:
    movies = get_movie_metadata().copy()
    tracked_titles = pd.DataFrame(get_tracked_titles())
except Exception as error:
    st.error(f"Unable to load movie data: {error}")
    st.stop()

if tracked_titles.empty:
    st.info("No tracked titles are configured.")
    st.stop()

movies = tracked_titles.merge(movies, on="title", how="left")

# Prepare fields
movies["release_date"] = pd.to_datetime(
    movies["release_date"], errors="coerce"
)

movies["popularity"] = pd.to_numeric(
    movies["popularity"], errors="coerce"
)

movies["vote_average"] = pd.to_numeric(
    movies["vote_average"], errors="coerce"
)

movies["vote_count"] = pd.to_numeric(
    movies["vote_count"], errors="coerce"
)

# TMDB uses a zero rating for titles with no audience votes. Treat zero, no-vote,
# and future-release titles as unrated so they cannot pull the average down.
today = pd.Timestamp.now(tz="UTC").tz_localize(None).normalize()
has_released_rating = (
    movies["release_date"].notna()
    & (movies["release_date"] <= today)
    & (movies["vote_count"].fillna(0) > 0)
    & (movies["vote_average"].fillna(0) > 0)
)
movies.loc[~has_released_rating, "vote_average"] = pd.NA

# Sidebar controls
st.sidebar.header("Explore titles")

search = st.sidebar.text_input(
    "Search titles",
    placeholder="Search by title...",
)

sort_by = st.sidebar.selectbox(
    "Sort titles by",
    [
        "Release date",
        "TMDB popularity",
        "TMDB rating",
        "Title",
    ],
)

# Search filtering
filtered = movies[
    movies["title"].str.contains(
        search,
        case=False,
        na=False,
    )
].copy()

# Sorting
if sort_by == "Release date":
    filtered = filtered.sort_values(
        "release_date",
        ascending=True,
        na_position="last",
    )
elif sort_by == "TMDB popularity":
    filtered = filtered.sort_values(
        "popularity",
        ascending=False,
        na_position="last",
    )
elif sort_by == "TMDB rating":
    filtered = filtered.sort_values(
        "vote_average",
        ascending=False,
        na_position="last",
    )
else:
    filtered = filtered.sort_values("title")

# Summary
col1, col2, col3 = st.columns(3)

col1.metric("Tracked titles", len(filtered))

valid_ratings = filtered["vote_average"].dropna()
average_rating = (
    round(valid_ratings.mean(), 1)
    if not valid_ratings.empty else None
)

col2.metric(
    "Average TMDB rating",
    f"{average_rating}/10" if average_rating is not None else "N/A",
    help="Based only on released titles with at least one TMDB audience vote.",
)

col3.metric(
    "Titles with release dates",
    int(filtered["release_date"].notna().sum()),
)

st.divider()

if filtered.empty:
    st.warning("No titles match your search.")
    st.stop()

# Movie cards
st.subheader(f"Discover titles ({len(filtered)})")

columns = st.columns(2)

for index, (_, movie) in enumerate(filtered.iterrows()):
    with columns[index % 2]:
        with st.container(border=True, height=620):
            poster_path = movie.get("poster_path")

            if pd.notna(poster_path) and poster_path:
                poster_url = (
                    "https://image.tmdb.org/t/p/w500"
                    + str(poster_path)
                )
                render_title_cover(poster_url, movie["title"])
            elif movie.get("image_url"):
                render_title_cover(movie["image_url"], movie["title"])
            else:
                st.info("Poster not available")

            st.subheader(movie["title"])

            st.markdown(
                f"<span class='title-chip'>{movie['category']}</span>",
                unsafe_allow_html=True,
            )

            release = movie["release_date"]
            if pd.notna(release):
                st.caption(f"Release date: {release:%d %b %Y}")
            else:
                st.caption("Release date not available")

            metric1, metric2 = st.columns(2)

            rating = movie.get("vote_average")
            popularity = movie.get("popularity")

            if movie["metadata_provider"] == "tmdb":
                metric1.metric(
                    "TMDB rating",
                    f"{rating:.1f}/10" if pd.notna(rating) else "Pending",
                )

                metric2.metric(
                    "TMDB popularity",
                    f"{popularity:.1f}" if pd.notna(popularity) else "Pending",
                )
            else:
                metric1.metric("Metadata source", "Wikipedia")
                metric2.metric("TMDB metadata", "Not applicable")

            overview = movie.get("overview")

            if pd.notna(overview) and overview:
                with st.expander("Movie details"):
                    st.write(overview)
                    st.caption(
                        f"TMDB ID: {int(movie['tmdb_id'])}"
                    )
            elif movie["metadata_provider"] == "tmdb":
                st.caption("TMDB metadata will appear after the next ingestion run.")

st.divider()

st.caption(
    "Movie metadata and images provided by TMDB. "
    "TMDB popularity and ratings are provider-defined metrics, "
    "not equivalent to Wikipedia pageviews."
)

st.caption(
    "This product uses the TMDB API but is not endorsed or certified by TMDB."
)
