#!/usr/bin/env python3
"""
Semantic search demo for Wufeng Lin Family collections across Chinese, English, and Japanese.
"""

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any


# Initialize sentence transformer models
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


def search_collection(client, collection_name: str, query: str, language: str = "multilingual", n_results: int = 3) -> Dict[str, Any]:
    """Search a specific collection for relevant documents."""
    try:
        collection = client.get_collection(collection_name)
        query_embedding = sentence_embedding(query, language)
        
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=['documents', 'metadatas', 'distances']
        )
        
        return {
            "collection": collection_name,
            "query": query,
            "language": language,
            "results": results,
            "status": "success"
        }
    except Exception as e:
        return {
            "collection": collection_name,
            "query": query,
            "error": str(e),
            "status": "error"
        }


def main():
    print("🔍 Semantic Search Demo: Wufeng Lin Family")
    print("=" * 60)
    
    # Connect to ChromaDB
    client = chromadb.HttpClient(
        host="localhost",
        port=8000,
        settings=Settings(allow_reset=True)
    )
    
    collections = [
        "wufeng_lin_family_text",      # Chinese
        "wufeng_lin_family_text_en",   # English
        "wufeng_lin_family_text_ja"    # Japanese
    ]
    
    # Test queries
    test_queries = [
        "林獻堂",           # Lin Xiantang (Chinese name)
        "education",        # English concept
        "文化",             # Culture (Chinese)
        "Taiwan Cultural Association",  # Historical organization
        "樟脳",             # Camphor (Chinese)
        "family history"    # General topic
    ]
    
    for query in test_queries:
        print(f"\n🔎 Searching for: '{query}'")
        print("-" * 40)
        
        for collection_name in collections:
            # Determine language based on collection name
            if "text_en" in collection_name:
                lang = "en"
            elif "text_ja" in collection_name:
                lang = "ja"
            else:
                lang = "zh"  # Default to Chinese for the base collection
            
            print(f"\n📚 Collection: {collection_name} ({lang.upper()})")
            
            result = search_collection(client, collection_name, query, language=lang, n_results=2)
            
            if result["status"] == "success":
                results = result["results"]
                if results['documents'] and results['documents'][0]:
                    for i, (doc, metadata, distance) in enumerate(zip(
                        results['documents'][0],
                        results['metadatas'][0],
                        results['distances'][0]
                    )):
                        print(f"   Result {i+1} (distance: {distance:.4f}):")
                        preview = doc[:150] + "..." if len(doc) > 150 else doc
                        print(f"   {preview}")
                        print(f"   Source: {metadata.get('source', 'unknown')}")
                        print()
                else:
                    print("   No results found")
            else:
                print(f"   ❌ Error: {result['error']}")
    
    print("\n" + "=" * 60)
    print("🎯 Cross-Language Search Capabilities:")
    print("   • Chinese collection: Traditional Chinese historical text")
    print("   • English collection: English translation and descriptions")
    print("   • Japanese collection: Japanese historical context")
    print("\n💡 Use Cases:")
    print("   • Multi-language historical research")
    print("   • Cross-cultural content discovery")
    print("   • Educational material in multiple languages")
    print("   • RAG systems with language-specific responses")


if __name__ == "__main__":
    main()
