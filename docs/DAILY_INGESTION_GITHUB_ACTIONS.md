# Daily ingestion with GitHub Actions

The `Daily Pop Culture Pulse Pipeline` workflow refreshes the app's tracked
DuckDB database once per day. It runs at 00:30 UTC, which is 06:00 IST.
It may also be started manually from the **Actions** tab.

## What the workflow runs

1. `ingestion/wikimedia.py` fetches the previous 30 days of pageviews for all
   six enabled titles in `config/titles.json` (through yesterday; the window
   can be changed with `WIKIMEDIA_DAYS_BACK`).
2. `ingestion/tmdb.py` fetches the five enabled TMDB-backed movies by their
   exact configured `metadata_id` values.
3. The Wikimedia and TMDB transform scripts create Parquet files.
4. The two DuckDB loader scripts replace `raw_wikimedia_pageviews` and
   `raw_tmdb_titles` in `data/processed/pop_culture_pulse.duckdb`.
5. dbt builds and tests `stg_wikimedia_pageviews` and `mart_daily_interest`.
6. If the tracked database changed, the workflow commits that file to the
   branch that triggered it. Streamlit Community Cloud can then deploy the
   updated repository revision.

Raw API responses and Parquet files remain ignored; only the existing tracked
DuckDB database is published.

## Required GitHub setup

1. In the repository, go to **Settings** > **Secrets and variables** >
   **Actions** > **New repository secret**.
2. Name it `TMDB_READ_ACCESS_TOKEN` and paste your TMDB API Read Access Token.
   Do not place the token in a repository file or Streamlit configuration.
3. Go to **Settings** > **Actions** > **General**. Under **Workflow
   permissions**, select **Read and write permissions**, then save.
4. If `main` is protected, allow GitHub Actions to push to it, or change the
   publish step to open a pull request instead. The workflow cannot bypass a
   branch protection rule or ruleset that blocks `github-actions[bot]`.
5. Open **Actions**, choose **Daily Pop Culture Pulse Pipeline**, click
   **Run workflow**, select `main`, then click **Run workflow** again.

The workflow prints the first and latest Wikimedia dates after loading. The
latest date should normally be yesterday, not the current calendar day.

## dbt profile

The workflow deliberately creates a temporary `profiles.yml` on the GitHub
runner. Its DuckDB path points at the checked-out database, so no machine-
specific profile or secret needs to be committed. For local dbt commands,
create a local profile outside the repository (normally `~/.dbt/profiles.yml`)
with the same `pop_culture_pulse` profile name and a `duckdb` output whose
`path` points to `data/processed/pop_culture_pulse.duckdb`.
