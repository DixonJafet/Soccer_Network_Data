import os
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv(Path(__file__).with_name(".env"))


def required_env(name):
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


# ==========================================
# 1. CONFIGURATION
# ==========================================
PROJECT_ID = required_env("PROJECT_ID")
DATASET_ID = required_env("DATASET_ID")
SQL_TEMPLATE_PATH = Path(__file__).with_name("game_cluster_template.sql")

TRANSFORMATIONS = [
    {
        "label": "CAP vs SP",
        "source_table_ref": f"{PROJECT_ID}.{DATASET_ID}.cape_verde_vs_spain_events",
        "destination_table_ref": f"{PROJECT_ID}.{DATASET_ID}.game_CAPvsSP_clustered",
    },
    {
        "label": "CAP vs ARG",
        "source_table_ref": f"{PROJECT_ID}.{DATASET_ID}.cape_verde_vs_argentina_events",
        "destination_table_ref": f"{PROJECT_ID}.{DATASET_ID}.game_CAPvsARG_clustered",
    },
]


# ==========================================
# 2. HELPERS
# ==========================================
def load_sql_template(path):
    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def build_query(template, source_table_ref, destination_table_ref):
    return template.format(
        source_table=source_table_ref,
        destination_table=destination_table_ref,
    )


def run_cluster_job(client, sql_template, source_table_ref, destination_table_ref, label):
    query = build_query(sql_template, source_table_ref, destination_table_ref)
    print(f"Running {label} clustering job...")
    query_job = client.query(query)
    query_job.result()
    print(f"✅ {label}: table created at {destination_table_ref}")


# ==========================================
# 3. MAIN
# ==========================================
def main():
    client = bigquery.Client(project=PROJECT_ID)
    sql_template = load_sql_template(SQL_TEMPLATE_PATH)

    for transformation in TRANSFORMATIONS:
        run_cluster_job(
            client=client,
            sql_template=sql_template,
            source_table_ref=transformation["source_table_ref"],
            destination_table_ref=transformation["destination_table_ref"],
            label=transformation["label"],
        )

    print("Transformation complete! New clustered tables were created successfully.")


if __name__ == "__main__":
    main()
