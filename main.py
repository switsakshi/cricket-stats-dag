import functions_framework
from googleapiclient.discovery import build

@functions_framework.cloud_event
def trigger_df_job(cloud_event):
    # Extract bucket and object info from event
    data = cloud_event.data
    bucket = data["bucket"]
    name = data["name"]

    print(f"Triggered by file: {name} in bucket: {bucket}")

    # Build Dataflow client
    service = build('dataflow', 'v1b3')
    project = "absolute-gantry-484714-r7"

    # Path to Dataflow template
    template_path = "gs://dataflow-templates-us-central1/latest/GCS_Text_to_BigQuery"

    # Template parameters
    template_body = {
        "jobName": f"bq-load-{name.replace('.', '-')}",  # unique job name
        "parameters": {
            "javascriptTextTransformGcsPath": "gs://bkt-dataflow-metadata9/udf.js",
            "JSONPath": "gs://bkt-dataflow-metadata9/bq.json",
            "javascriptTextTransformFunctionName": "transform",
            "outputTable": "absolute-gantry-484714-r7.cricket_dataset.icc_odi_batsman_ranking",
            "inputFilePattern": f"gs://{bucket}/{name}",
            "bigQueryLoadingTemporaryDirectory": "gs://bkt-dataflow-metadata9",
        }
    }

    # Launch Dataflow job
    request = service.projects().templates().launch(
        projectId=project,
        gcsPath=template_path,
        body=template_body
    )
    response = request.execute()
    print(response)