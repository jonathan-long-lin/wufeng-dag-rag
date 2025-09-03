#!/usr/bin/env python3
"""
Script to inspect ChromaDB collections and validate pipeline results.
"""

import chromadb
from chromadb.config import Settings

def main():
    print("🔍 Inspecting ChromaDB...")
    
    try:
        # Connect to ChromaDB
        client = chromadb.HttpClient(
            host="localhost",
            port=8000,
            settings=Settings(allow_reset=True)
        )
        
        # Check heartbeat
        print("📡 Testing connection...")
        try:
            client.heartbeat()
            print("✅ ChromaDB connection successful")
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return
        
        # List collections
        print("\n📚 Listing collections...")
        collections = client.list_collections()
        
        if not collections:
            print("❌ No collections found!")
            print("   This suggests the pipeline hasn't run successfully yet.")
            return
        
        print(f"✅ Found {len(collections)} collections:")
        
        # Inspect each collection
        for collection in collections:
            print(f"\n📄 Collection: {collection.name}")
            print(f"   Metadata: {collection.metadata}")
            
            # Get collection details
            try:
                count = collection.count()
                print(f"   Document count: {count}")
                
                if count > 0:
                    # Get a sample document
                    sample = collection.get(limit=1, include=['documents', 'metadatas'])
                    if sample['documents']:
                        doc_preview = sample['documents'][0][:100] + "..." if len(sample['documents'][0]) > 100 else sample['documents'][0]
                        print(f"   Sample document: {doc_preview}")
                        print(f"   Sample metadata: {sample['metadatas'][0] if sample['metadatas'] else 'None'}")
                else:
                    print("   (Empty collection)")
                    
            except Exception as e:
                print(f"   ❌ Error inspecting collection: {e}")
    
    except Exception as e:
        print(f"❌ Failed to connect to ChromaDB: {e}")
        print("   Make sure ChromaDB is running on localhost:8000")
        print("   Try: docker-compose up chromadb -d")

    print("\n" + "="*60)
    print("🎯 Expected collections from pipeline:")
    expected = [
        "wufeng_lin_family_text",
        "wufeng_lin_family_text_en", 
        "wufeng_lin_family_text_ja"
    ]
    for name in expected:
        print(f"   • {name}")
    
    print("\n💡 If collections are missing:")
    print("   1. Check Dagster UI at http://localhost:3000")
    print("   2. Materialize the text processing assets")
    print("   3. Look for error logs in the Dagster runs")

if __name__ == "__main__":
    main()
