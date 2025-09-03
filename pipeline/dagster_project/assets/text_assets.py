"""Text processing assets for the Dagster project."""

import os
import json
from typing import List, Dict, Any
from dataclasses import dataclass

from dagster import asset
import pandas as pd
from sentence_transformers import SentenceTransformer


# Module-level constants for text processing
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "data")
TEXT_FILE_PATH_ZH = os.path.join(DATA_DIR, "wufeng_lin_family.txt")
TEXT_FILE_PATH_EN = os.path.join(DATA_DIR, "wufeng_lin_family_en.txt")
TEXT_FILE_PATH_JA = os.path.join(DATA_DIR, "wufeng_lin_family_ja.txt")
CHUNK_SIZE = 500
OVERLAP = 50

# Initialize sentence transformer models for different languages
# Using multilingual models that work well for Chinese, English, and Japanese
MODEL_MULTILINGUAL = "paraphrase-multilingual-MiniLM-L12-v2"
MODEL_ENGLISH = "all-MiniLM-L6-v2"

# Global model cache
_model_cache = {}

def get_sentence_transformer(model_name: str) -> SentenceTransformer:
    """Get or create a cached sentence transformer model."""
    if model_name not in _model_cache:
        _model_cache[model_name] = SentenceTransformer(model_name)
    return _model_cache[model_name]

def sentence_embedding(text: str, language: str = "multilingual") -> List[float]:
    """Create sentence embeddings using sentence-transformers."""
    # Choose appropriate model based on language
    if language == "en":
        model = get_sentence_transformer(MODEL_ENGLISH)
    else:
        # Use multilingual model for Chinese, Japanese, and mixed content
        model = get_sentence_transformer(MODEL_MULTILINGUAL)
    
    # Generate embedding
    embedding = model.encode(text, convert_to_tensor=False)
    return embedding.tolist()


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
    """Split text into chunks that are more sentence-aware."""
    import re
    
    # Define sentence splitting patterns for different languages
    if lang == "en":
        # English sentence boundaries
        sentence_pattern = r'(?<=[.!?])\s+'
    elif lang == "ja":
        # Japanese sentence boundaries (including Japanese punctuation)
        sentence_pattern = r'(?<=[。！？])\s*'
    else:  # Chinese and other languages
        # Chinese sentence boundaries
        sentence_pattern = r'(?<=[。！？；])\s*'
    
    # Split into sentences first
    sentences = re.split(sentence_pattern, text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    chunks = []
    current_chunk = ""
    current_start = 0
    chunk_index = 0
    
    for sentence in sentences:
        # If adding this sentence would exceed chunk size, finalize current chunk
        if len(current_chunk) + len(sentence) > CHUNK_SIZE and current_chunk:
            chunks.append({
                'chunk_id': f"chunk_{lang}_{chunk_index}",
                'content': current_chunk.strip(),
                'start_position': current_start,
                'end_position': current_start + len(current_chunk)
            })
            chunk_index += 1
            
            # Start new chunk with overlap consideration
            if len(current_chunk) > OVERLAP:
                # Find a good place to start the new chunk with overlap
                overlap_start = max(0, len(current_chunk) - OVERLAP)
                overlap_text = current_chunk[overlap_start:]
                current_chunk = overlap_text + " " + sentence
                current_start = current_start + overlap_start
            else:
                current_chunk = sentence
                current_start = current_start + len(current_chunk) - len(sentence)
        else:
            # Add sentence to current chunk
            if current_chunk:
                current_chunk += " " + sentence
            else:
                current_chunk = sentence
    
    # Add the last chunk if it exists
    if current_chunk.strip():
        chunks.append({
            'chunk_id': f"chunk_{lang}_{chunk_index}",
            'content': current_chunk.strip(),
            'start_position': current_start,
            'end_position': current_start + len(current_chunk)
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


def _make_embeddings(text_chunks: pd.DataFrame, language: str = "multilingual") -> pd.DataFrame:
    """Generate sentence embeddings for text chunks using sentence-transformers."""
    result_df = text_chunks.copy()
    embeddings = []
    
    # Choose model based on language
    if language == "en":
        model_name = MODEL_ENGLISH
    else:
        model_name = MODEL_MULTILINGUAL
    
    for text in text_chunks['content']:
        embedding = sentence_embedding(text, language)
        embeddings.append(embedding)
    
    result_df['embedding'] = embeddings
    result_df['embedding_model'] = model_name
    result_df['embedding_dimension'] = len(embeddings[0]) if embeddings else 0
    return result_df

@asset
def text_embeddings(text_chunks: pd.DataFrame) -> pd.DataFrame:
    """Generate embeddings for Chinese text chunks using multilingual sentence transformer."""
    return _make_embeddings(text_chunks, language="zh")

@asset
def text_embeddings_en(text_chunks_en: pd.DataFrame) -> pd.DataFrame:
    """Generate embeddings for English text chunks using English sentence transformer."""
    return _make_embeddings(text_chunks_en, language="en")

@asset
def text_embeddings_ja(text_chunks_ja: pd.DataFrame) -> pd.DataFrame:
    """Generate embeddings for Japanese text chunks using multilingual sentence transformer."""
    return _make_embeddings(text_chunks_ja, language="ja")


def _create_chroma_collection(collection_name: str, description: str) -> Dict[str, Any]:
    import chromadb
    from chromadb.config import Settings
    import os
    
    # Use persistent client instead of HTTP client for development
    # Use shared ChromaDB path accessible to both pipeline and backend
    chroma_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "shared", "chroma_db")
    client = chromadb.PersistentClient(
        path=chroma_path,
        settings=Settings(
            allow_reset=True,
            anonymized_telemetry=False
        )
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
    import os
    
    # Use persistent client instead of HTTP client for development
    # Use shared ChromaDB path accessible to both pipeline and backend
    chroma_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "shared", "chroma_db")
    client = chromadb.PersistentClient(
        path=chroma_path,
        settings=Settings(
            allow_reset=True,
            anonymized_telemetry=False
        )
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
