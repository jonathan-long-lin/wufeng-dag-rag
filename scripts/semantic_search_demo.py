#!/usr/bin/env python3
"""
Semantic search demo for Wufeng Lin Family collections across Chinese, English, and Japanese.
"""

import chromadb
from chromadb.config import Settings
import hashlib
from typing import List, Dict, Any


def simple_text_embedding(text: str, dimension: int = 384) -> List[float]:
    """Create a simple hash-based embedding (same as in pipeline)."""
    hash_object = hashlib.md5(text.encode())
    hash_hex = hash_object.hexdigest()
    
    embedding = []
    for i in range(0, len(hash_hex), 2):
        val = int(hash_hex[i:i+2], 16) / 255.0
        embedding.append(val)
    
    while len(embedding) < dimension:
        embedding.extend(embedding[:min(len(embedding), dimension - len(embedding))])
    
    return embedding[:dimension]


def search_collection(client, collection_name: str, query: str, n_results: int = 3) -> Dict[str, Any]:
    """Search a specific collection for relevant documents."""
    try:
        collection = client.get_collection(collection_name)
        query_embedding = simple_text_embedding(query)
        
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=['documents', 'metadatas', 'distances']
        )
        
        return {
            "collection": collection_name,
            "query": query,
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
            lang = collection_name.split("_")[-1] if "_" in collection_name else "zh"
            if lang == "text":
                lang = "zh"
            
            print(f"\n📚 Collection: {collection_name} ({lang.upper()})")
            
            result = search_collection(client, collection_name, query, n_results=2)
            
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
