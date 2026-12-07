# Soccer Network Data

Soccer Network Data explores international match event data through team passing networks and an interactive match timeline. The repository includes Python analysis tools, an optional Google Cloud data pipeline, match timeline data, and a static website for browsing match events alongside team visualizations.

## Features

- Analyze successful passes and create directed team passing networks for match sections.
- Upload match event CSVs to Google Cloud Storage and load them into BigQuery.
- Create section identifiers in BigQuery around key match events such as starts, goals, and substitutions.
- Browse match timelines and compare each team's section visualization in a browser.

## Data

The raw event CSVs are in [`CSVrawData/`](CSVrawData/). The data source referenced by the pipeline is [wc2026-events](https://github.com/nlbair/wc2026-events).

Generated match timeline JSON and team section images are organized by match:

- `CaboVerde_Argentina/` — Cabo Verde vs Argentina
- `CaboVerde_Spain/` — Cabo Verde vs Spain

## Project Structure

| Path | Description |
|---|---|
| `index.html`, `WebSite/` | Static match timeline viewer |
| `CSVrawData/` | Source match event CSV files |
| `Scripts/soccer_network.ipynb` | Notebook for preparing match sections, generating timeline data, and analyzing passing networks |
| `Scripts/google-cloud-setup.py` | Uploads the CSVs to Cloud Storage and loads them into BigQuery |
| `Scripts/cluster-game.py` | Runs the BigQuery section-clustering transformations |
| `Scripts/game_cluster_template.sql` | SQL template used by the clustering script |
| `CaboVerde_Argentina/`, `CaboVerde_Spain/` | Match timeline JSON and generated team images |

## Requirements

- Python 3
- Packages listed in [`requirements.txt`](requirements.txt)
- For the cloud pipeline: a Google Cloud project, permissions for Cloud Storage and BigQuery, and Google Cloud Application Default Credentials

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

## Google Cloud Pipeline

The cloud scripts read configuration from `Scripts/.env`. Create that file with your own project, bucket, and dataset values:

```dotenv
PROJECT_ID=your-google-cloud-project
BUCKET_NAME=your-cloud-storage-bucket
DATASET_ID=your-bigquery-dataset
```
running the scripts. For example, with the Google Cloud CLI installed:

```bash
gcloud auth application-default login
```

From the repository root, run:

```bash
python Scripts/google-cloud-setup.py
python Scripts/cluster-game.py
```

The setup script creates the bucket and dataset if needed, uploads both CSV files, and loads them into BigQuery. The CSV load uses `WRITE_TRUNCATE`, so rerunning it replaces the corresponding source tables. The clustering script creates or replaces the clustered tables defined in `Scripts/game_cluster_template.sql`.


## Run the Website Locally

The viewer is static and needs no build step. From the repository root, start a local web server:

```bash
python -m http.server 8000
```

Then open [http://localhost:8000](http://localhost:8000) and choose a match. The viewer fetches the timeline JSON and its image URLs from this repository's `main` branch on GitHub, so an internet connection is required.

---
