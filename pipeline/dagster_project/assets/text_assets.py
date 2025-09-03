"""Text processing assets for the Dagster project."""

import os
import hashlib
import json
from typing import List, Dict, Any
from dataclasses import dataclass

from dagster import asset
import pandas as pd


# Module-level constants for text processing
TEXT_FILE_PATH_ZH = "/Users/jo-lin/dag2rag/dagster-chroma-bigquery/data/wufeng_lin_family.txt"
TEXT_FILE_PATH_EN = "/Users/jo-lin/dag2rag/dagster-chroma-bigquery/data/wufeng_lin_family_en.txt"
TEXT_FILE_PATH_JA = "/Users/jo-lin/dag2rag/dagster-chroma-bigquery/data/wufeng_lin_family_ja.txt"
CHUNK_SIZE = 500
OVERLAP = 50


def simple_text_embedding(text: str, dimension: int = 384) -> List[float]:
    """Create a simple hash-based embedding for demonstration purposes."""
    # Create a simple hash-based embedding
    hash_object = hashlib.md5(text.encode())
    hash_hex = hash_object.hexdigest()
    
    # Convert hash to a list of floats
    embedding = []
    for i in range(0, len(hash_hex), 2):
        val = int(hash_hex[i:i+2], 16) / 255.0  # Normalize to 0-1
        embedding.append(val)
    
    # Pad or truncate to desired dimension
    while len(embedding) < dimension:
        embedding.extend(embedding[:min(len(embedding), dimension - len(embedding))])
    
    return embedding[:dimension]


@asset
def text_data() -> str:
    """Load the Chinese text data from file."""
    if not os.path.exists(TEXT_FILE_PATH_ZH):
        raise FileNotFoundError(f"Text file not found: {TEXT_FILE_PATH_ZH}")
    with open(TEXT_FILE_PATH_ZH, 'r', encoding='utf-8') as f:
        content = f.read()
    return content

@asset
def text_data_en() -> str:
    """Load the English text data from file."""
    if not os.path.exists(TEXT_FILE_PATH_EN):
        raise FileNotFoundError(f"Text file not found: {TEXT_FILE_PATH_EN}")
    with open(TEXT_FILE_PATH_EN, 'r', encoding='utf-8') as f:
        content = f.read()
    return content

@asset
def text_data_ja() -> str:
    """Load the Japanese text data from file."""
    if not os.path.exists(TEXT_FILE_PATH_JA):
        raise FileNotFoundError(f"Text file not found: {TEXT_FILE_PATH_JA}")
    with open(TEXT_FILE_PATH_JA, 'r', encoding='utf-8') as f:
        content = f.read()
    return content


def _split_text_chunks(text: str, lang: str) -> pd.DataFrame:
    chunks = []
    for i in range(0, len(text), CHUNK_SIZE - OVERLAP):
        chunk = text[i:i + CHUNK_SIZE]
        if chunk.strip():
            chunks.append({
                'chunk_id': f"chunk_{lang}_{i}",
                'content': chunk.strip(),
                'start_position': i,
                'end_position': min(i + CHUNK_SIZE, len(text))
            })
    return pd.DataFrame(chunks)

@asset
def text_chunks(text_data: str) -> pd.DataFrame:
    """Split Chinese text into chunks."""
    return _split_text_chunks(text_data, lang="zh")

@asset
def text_chunks_en(text_data_en: str) -> pd.DataFrame:
    """Split English text into chunks."""
    return _split_text_chunks(text_data_en, lang="en")

@asset
def text_chunks_ja(text_data_ja: str) -> pd.DataFrame:
    """Split Japanese text into chunks."""
    return _split_text_chunks(text_data_ja, lang="ja")


def _make_embeddings(text_chunks: pd.DataFrame) -> pd.DataFrame:
    result_df = text_chunks.copy()
    embeddings = []
    for text in text_chunks['content']:
        embedding = simple_text_embedding(text)
        embeddings.append(embedding)
    result_df['embedding'] = embeddings
    result_df['embedding_model'] = 'simple_hash_embedding'
    result_df['embedding_dimension'] = len(embeddings[0]) if embeddings else 0
    return result_df

@asset
def text_embeddings(text_chunks: pd.DataFrame) -> pd.DataFrame:
    """Generate embeddings for Chinese text chunks."""
    return _make_embeddings(text_chunks)

@asset
def text_embeddings_en(text_chunks_en: pd.DataFrame) -> pd.DataFrame:
    """Generate embeddings for English text chunks."""
    return _make_embeddings(text_chunks_en)

@asset
def text_embeddings_ja(text_chunks_ja: pd.DataFrame) -> pd.DataFrame:
    """Generate embeddings for Japanese text chunks."""
    return _make_embeddings(text_chunks_ja)


def _create_chroma_collection(collection_name: str, description: str) -> Dict[str, Any]:
    import chromadb
    from chromadb.config import Settings
    client = chromadb.HttpClient(
        host="localhost",
        port=8000,
        settings=Settings(allow_reset=True)
    )
    try:
        client.delete_collection(collection_name)
    except:
        pass
    collection = client.create_collection(
        name=collection_name,
        metadata={"description": description}
    )
    return {
        "collection_name": collection_name,
        "status": "created",
        "host": "localhost",
        "port": 8000
    }

@asset(deps=[text_embeddings])
def wufeng_text_collection() -> Dict[str, Any]:
    """Create a ChromaDB collection for the Chinese Wufeng Lin Family text data."""
    return _create_chroma_collection("wufeng_lin_family_text", "Wufeng Lin Family historical text data (Chinese)")

@asset(deps=[text_embeddings_en])
def wufeng_text_collection_en() -> Dict[str, Any]:
    """Create a ChromaDB collection for the English Wufeng Lin Family text data."""
    return _create_chroma_collection("wufeng_lin_family_text_en", "Wufeng Lin Family historical text data (English)")

@asset(deps=[text_embeddings_ja])
def wufeng_text_collection_ja() -> Dict[str, Any]:
    """Create a ChromaDB collection for the Japanese Wufeng Lin Family text data."""
    return _create_chroma_collection("wufeng_lin_family_text_ja", "Wufeng Lin Family historical text data (Japanese)")


def _insert_embeddings_to_chroma(
    text_embeddings: pd.DataFrame,
    wufeng_text_collection: Dict[str, Any],
    source_file: str
) -> Dict[str, Any]:
    import chromadb
    from chromadb.config import Settings
    client = chromadb.HttpClient(
        host="localhost",
        port=8000,
        settings=Settings(allow_reset=True)
    )
    collection = client.get_collection(wufeng_text_collection["collection_name"])
    ids = text_embeddings['chunk_id'].tolist()
    documents = text_embeddings['content'].tolist()
    embeddings = text_embeddings['embedding'].tolist()
    metadatas = []
    for _, row in text_embeddings.iterrows():
        metadata = {
            "start_position": int(row['start_position']),
            "end_position": int(row['end_position']),
            "embedding_model": row['embedding_model'],
            "embedding_dimension": int(row['embedding_dimension']),
            "source": source_file
        }
        metadatas.append(metadata)
    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )
    return {
        "collection_name": wufeng_text_collection["collection_name"],
        "documents_inserted": len(ids),
        "status": "success"
    }

@asset(deps=[text_embeddings, wufeng_text_collection])
def insert_text_embeddings_to_chroma(
    text_embeddings: pd.DataFrame,
    wufeng_text_collection: Dict[str, Any]
) -> Dict[str, Any]:
    """Insert Chinese text embeddings into ChromaDB."""
    return _insert_embeddings_to_chroma(text_embeddings, wufeng_text_collection, source_file="wufeng_lin_family.txt")

@asset(deps=[text_embeddings_en, wufeng_text_collection_en])
def insert_text_embeddings_to_chroma_en(
    text_embeddings_en: pd.DataFrame,
    wufeng_text_collection_en: Dict[str, Any]
) -> Dict[str, Any]:
    """Insert English text embeddings into ChromaDB."""
    return _insert_embeddings_to_chroma(text_embeddings_en, wufeng_text_collection_en, source_file="wufeng_lin_family_en.txt")

@asset(deps=[text_embeddings_ja, wufeng_text_collection_ja])
def insert_text_embeddings_to_chroma_ja(
    text_embeddings_ja: pd.DataFrame,
    wufeng_text_collection_ja: Dict[str, Any]
) -> Dict[str, Any]:
    """Insert Japanese text embeddings into ChromaDB."""
    return _insert_embeddings_to_chroma(text_embeddings_ja, wufeng_text_collection_ja, source_file="wufeng_lin_family_ja.txt")
