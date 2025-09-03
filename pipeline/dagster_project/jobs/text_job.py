"""Text processing job for transforming text data into vector embeddings."""

from dagster import AssetSelection, define_asset_job


# Define a job that runs all text processing assets in sequence
wufeng_text_pipeline_job = define_asset_job(
    name="wufeng_text_pipeline_job",
    selection=AssetSelection.all(),
    description="Complete pipeline for processing Wufeng Lin Family text data into vector embeddings"
)
