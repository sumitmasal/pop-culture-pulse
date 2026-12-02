# Pop Culture Pulse 

An interactive entertainment-intelligence app that turns Wikipedia attention data into title matchups, prediction games, and momentum analysis.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-Analytics-FFF000?logo=duckdb&logoColor=222)

## What it does

- Tracks daily Wikipedia pageviews for six entertainment titles.
- Lets visitors choose a matchup and compare attention in **Battle Arena**.
- Runs a customizable, game-like **What Happens Next?** simulator.
- Stores local prediction-board entries and evaluates them when later data is available.
- Shows title metadata, artwork, rankings, momentum, and historical attention trends.

## Experience flow

1. **Home** — discover the featured clash and pick two contenders.
2. **Battle Arena** — compare the contenders with pageviews, trends, and context.
3. **What Happens Next?** — tune the scoring rules and lock a prediction.
4. **Movie Explorer** — browse the title catalogue and metadata.
5. **Pulse Analyst** — investigate spikes, consistency, leaders, and historical patterns.

## Tech stack

- Streamlit and Plotly for the interactive app
- DuckDB for the local analytics layer
- Wikimedia Pageviews API for attention data
- TMDB for movie metadata and artwork
- GDELT for optional news enrichment
- dbt for the transformation layer

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app/Home.py
```

The app includes a compact demo DuckDB database so it can run immediately. To refresh data, create a `.env` file from `.env.example`, then run the applicable ingestion, transformation, load, and dbt steps.

## Data refresh

```powershell
python ingestion/wikimedia.py
python ingestion/transform_wikimedia.py
python ingestion/load_wikimedia_to_duckdb.py

cd dbt
dbt run --select stg_wikimedia_pageviews mart_daily_interest
cd ..
```

TMDB and GDELT ingestion require the relevant network/API setup. Generated raw files, caches, logs, and secrets are intentionally excluded from version control.

## Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. In Streamlit Community Cloud, choose **Create app**.
3. Select the repository, `main` branch, and `app/Home.py` as the entry point.
4. Deploy.

No runtime secret is required to use the included demo app. Add `TMDB_READ_ACCESS_TOKEN` in Streamlit secrets only if you plan to run TMDB ingestion in the deployed environment.

## Notes

Wikipedia pageviews measure attention to specific articles. They are not a measure of box-office performance, sales, or total audience size.
