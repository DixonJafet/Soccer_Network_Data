import os
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import storage, bigquery

load_dotenv(Path(__file__).with_name(".env"))


def required_env(name):
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


# Data from: https://github.com/nlbair/wc2026-events
# Reference raw files:
# https://github.com/nlbair/wc2026-events/tree/main/data/raw

# ==========================================
# 1. CONFIGURATION VARIABLES
# ==========================================
PROJECT_ID = required_env("PROJECT_ID")
BUCKET_NAME = required_env("BUCKET_NAME")
DATASET_ID = required_env("DATASET_ID")
RAW_DATA_DIR = Path(__file__).resolve().parent.parent / "CSVrawData"

DATA_SOURCES = [
    {
        "table_id": "cape_verde_vs_spain_events",
        "local_csv_path": RAW_DATA_DIR / "wc2026_spain_vs_cabo_verde_2026-06-15_events.csv",
        "gcs_file_path": "raw/cape_verde_vs_spain.csv",
    },
    {
        "table_id": "cape_verde_vs_argentina_events",
        "local_csv_path": RAW_DATA_DIR / "wc2026_argentina_vs_cabo_verde_2026-07-03_events.csv",
        "gcs_file_path": "raw/cape_verde_vs_argentina.csv",
    },
]


# ==========================================
# 2. HELPERS
# ==========================================

def ensure_bucket(storage_client):
    bucket = storage_client.bucket(BUCKET_NAME)
    if not bucket.exists():
        print(f"Creating bucket gs://{BUCKET_NAME}...")
        bucket = storage_client.create_bucket(BUCKET_NAME, location="US")
    else:
        print(f"Bucket gs://{BUCKET_NAME} already exists.")
    return bucket


def ensure_dataset(bq_client):
    dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"
    dataset = bigquery.Dataset(dataset_ref)
    dataset.location = "US"
    dataset = bq_client.create_dataset(dataset, exists_ok=True)
    print(f"Dataset {dataset_ref} is ready.")
    return dataset


def upload_sources_to_gcs(bucket):
    uploaded_files = []
    for source in DATA_SOURCES:
        local_path = source["local_csv_path"]
        gcs_path = source["gcs_file_path"]

        print(f"Uploading {local_path} to Cloud Storage...")
        blob = bucket.blob(gcs_path)
        blob.upload_from_filename(local_path)

        gcs_uri = f"gs://{BUCKET_NAME}/{gcs_path}"
        uploaded_files.append({
            "table_id": source["table_id"],
            "gcs_uri": gcs_uri,
            "local_csv_path": local_path,
        })
        print(f"File uploaded successfully to {gcs_uri}")

    return uploaded_files


def load_sources_to_bigquery(bq_client, uploaded_files):
    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        autodetect=True,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )

    created_tables = []
    for item in uploaded_files:
        table_ref = f"{PROJECT_ID}.{DATASET_ID}.{item['table_id']}"

        print(f"Loading data from Cloud Storage into BigQuery table {table_ref}...")
        load_job = bq_client.load_table_from_uri(item["gcs_uri"], table_ref, job_config=job_config)
        load_job.result()

        table = bq_client.get_table(table_ref)
        created_tables.append({
            "table_id": item["table_id"],
            "num_rows": table.num_rows,
        })
        print(f"✅ Success! Created table {table_ref} with {table.num_rows} rows.")

    return created_tables


# ==========================================
# 3. MAIN PIPELINE
# ==========================================
def run_pipeline():
    print("Initializing clients...")
    storage_client = storage.Client(project=PROJECT_ID)
    bq_client = bigquery.Client(project=PROJECT_ID)

    bucket = ensure_bucket(storage_client)
    ensure_dataset(bq_client)

    uploaded_files = upload_sources_to_gcs(bucket)
    load_sources_to_bigquery(bq_client, uploaded_files)


if __name__ == "__main__":
    run_pipeline()
