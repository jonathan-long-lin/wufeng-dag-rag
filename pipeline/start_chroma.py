#!/usr/bin/env python3
"""
Start ChromaDB server for the pipeline.
"""
import chromadb
from chromadb.config import Settings

def start_server():
    """Start ChromaDB server."""
    print("Starting ChromaDB server on localhost:8000...")
    
    # Use persistent client for development
    client = chromadb.PersistentClient(
        path="./chroma_db",
        settings=Settings(
            allow_reset=True,
            anonymized_telemetry=False
        )
    )
    
    print("ChromaDB client created successfully!")
    print("Note: This creates a persistent client. For HTTP server, use Docker or FastAPI.")
    print("Collections available:")
    
    try:
        collections = client.list_collections()
        if collections:
            for collection in collections:
                print(f"  - {collection.name}")
        else:
            print("  No collections found.")
    except Exception as e:
        print(f"  Error listing collections: {e}")
    
    return client

if __name__ == "__main__":
    client = start_server()
