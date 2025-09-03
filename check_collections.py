#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

import chromadb

# Initialize ChromaDB client
client = chromadb.PersistentClient(path="pipeline/chroma_db")

# List all collections
collections = client.list_collections()
print(f"Found {len(collections)} collections:")
for collection in collections:
    print(f"  - {collection.name} (id: {collection.id})")
    # Get some info about the collection
    count = collection.count()
    print(f"    Documents: {count}")
    if count > 0:
        # Get a sample document
        results = collection.peek(limit=1)
        if results['documents']:
            print(f"    Sample document: {results['documents'][0][:100]}...")
    print()
