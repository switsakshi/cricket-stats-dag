# Cricket Statistics Data Pipeline

This project implements a data pipeline to fetch ICC ODI Batsman rankings from the Cricbuzz API, store them in Google Cloud Storage (GCS), and load them into Google BigQuery using Google Cloud Dataflow.

## Architecture

1.  **Orchestration**: Apache Airflow schedules the data extraction job daily.
2.  **Extraction**: A Python script fetches data from the RapidAPI (Cricbuzz), converts it to CSV, and uploads it to a GCS bucket.
3.  **Event Trigger**: A Google Cloud Function is triggered by the file upload event in GCS.
4.  **Transformation & Load**: The Cloud Function initiates a Dataflow job (using the "GCS Text to BigQuery" template) to load the CSV data into a BigQuery table.

## Project Structure

*   `dag.py`: The Airflow DAG definition (`fetch_cricket_stats`) which runs daily.
*   `extract_and_push_gcs.py`: The script executed by the DAG. It fetches data, creates a CSV, and uploads it to GCS.
*   `main.py`: The Google Cloud Function source code. It listens for GCS events and triggers the Dataflow job.
*   `extract_data.py`: A local utility script to test data fetching and CSV creation without GCS upload.
*   `function.py`: A standalone script containing logic similar to the Cloud Function, likely for local testing or manual triggering.

## Prerequisites

*   **Google Cloud Platform (GCP)** account with billing enabled.
*   **Apache Airflow** environment (e.g., Cloud Composer or local setup).
*   **RapidAPI Account** with subscription to the Cricbuzz API.
*   **GCP Services Enabled**:
    *   Cloud Storage
    *   Cloud Functions
    *   Dataflow
    *   BigQuery

## Configuration

### Environment Variables / Hardcoded Values
*Note: The current code uses hardcoded values which should ideally be moved to environment variables or Airflow Variables.*

*   **RapidAPI Key**: Located in `extract_and_push_gcs.py` and `extract_data.py`.
*   **GCS Buckets**:
    *   Data Bucket: `bkt-ranking-data9` (Target for CSV upload).
    *   Metadata Bucket: `bkt-dataflow-metadata9` (Stores `udf.js`, `bq.json`, and temp files).
*   **BigQuery Table**: `absolute-gantry-484714-r7.cricket_dataset.icc_odi_batsman_ranking`.
*   **Project ID**: `absolute-gantry-484714-r7`.

## Deployment

### 1. Airflow DAG
Deploy `dag.py` and `extract_and_push_gcs.py` to your Airflow DAGs folder. Ensure the path in `dag.py` matches the location of the script:
`python /home/airflow/gcs/dags/scripts/extract_and_push_gcs.py`

### 2. Cloud Function
Deploy `main.py` as a Google Cloud Function with a GCS trigger on the bucket `bkt-ranking-data9`.
*   **Entry Point**: `trigger_df_job`
*   **Runtime**: Python 3.x
*   **Trigger**: Cloud Storage (Finalize/Create) on bucket `bkt-ranking-data9`.

### 3. Dataflow Resources
Ensure the following exist in `gs://bkt-dataflow-metadata9/`:
*   `udf.js`: JavaScript UDF for the Dataflow template (referenced in `main.py`).
*   `bq.json`: BigQuery schema JSON file (referenced in `main.py`).

## Usage

Once deployed, the Airflow DAG will run daily (or can be triggered manually). It will upload a file named `batsmen_rankings.csv` to GCS. This upload will automatically trigger the Cloud Function, which launches the Dataflow job to populate the BigQuery table.