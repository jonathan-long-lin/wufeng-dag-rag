from dagster import AssetSelection, define_asset_job


# Define a job that runs all BigQuery and ChromaDB assets in sequence
etl_job = define_asset_job(
    name="etl_job",
    selection=AssetSelection.keys([
        "bigquery_data",
        "processed_bigquery_data", 
        "chroma_collection",
        "insert_data_to_chroma"
    ]),
    description="ETL job that extracts data from BigQuery and loads it into ChromaDB"
)