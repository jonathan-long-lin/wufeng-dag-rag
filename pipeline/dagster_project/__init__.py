from dagster import Definitions
from .assets.text_assets import (
    text_data,
    text_chunks,
    text_embeddings,
    wufeng_text_collection,
    insert_text_embeddings_to_chroma,
    text_data_en,
    text_chunks_en,
    text_embeddings_en,
    wufeng_text_collection_en,
    insert_text_embeddings_to_chroma_en,
    text_data_ja,
    text_chunks_ja,
    text_embeddings_ja,
    wufeng_text_collection_ja,
    insert_text_embeddings_to_chroma_ja
)
from .jobs.text_job import wufeng_text_pipeline_job


defs = Definitions(
    assets=[
        text_data,
        text_chunks,
        text_embeddings,
        wufeng_text_collection,
        insert_text_embeddings_to_chroma,
        text_data_en,
        text_chunks_en,
        text_embeddings_en,
        wufeng_text_collection_en,
        insert_text_embeddings_to_chroma_en,
        text_data_ja,
        text_chunks_ja,
        text_embeddings_ja,
        wufeng_text_collection_ja,
        insert_text_embeddings_to_chroma_ja,
    ],
    jobs=[
        wufeng_text_pipeline_job,
    ],
)