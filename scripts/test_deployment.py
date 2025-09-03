#!/usr/bin/env python3
"""
Simple test script to verify the Dagster-ChromaDB-BigQuery deployment is working.
"""

import requests
import chromadb
import time

def test_dagster():
    """Test if Dagster webserver is accessible."""
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("✅ Dagster webserver is running")
            return True
        else:
            print(f"❌ Dagster returned status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Failed to connect to Dagster: {e}")
        return False

def test_chromadb():
    """Test if ChromaDB is accessible."""
    try:
        client = chromadb.HttpClient(host="localhost", port=8000)
        client.heartbeat()
        print("✅ ChromaDB is running")
        
        # Test creating a collection
        collection = client.get_or_create_collection("test_collection")
        print("✅ ChromaDB collection created successfully")
        
        # Clean up
        try:
            client.delete_collection("test_collection")
            print("✅ ChromaDB collection deleted successfully")
        except:
            pass
        
        return True
    except Exception as e:
        print(f"❌ Failed to connect to ChromaDB: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Testing Dagster-ChromaDB-BigQuery deployment...\n")
    
    # Wait for services to be ready
    print("⏳ Waiting for services to start...")
    time.sleep(10)
    
    tests = [
        ("Dagster", test_dagster),
        ("ChromaDB", test_chromadb),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "="*50)
    print("📊 Test Results:")
    print("="*50)
    
    all_passed = True
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:20} {status}")
        if not result:
            all_passed = False
    
    print("\n" + "="*50)
    if all_passed:
        print("🎉 All tests passed! Your deployment is ready.")
        print("\n📖 Next steps:")
        print("   • Access Dagster UI: http://localhost:3000")
        print("   • ChromaDB API: http://localhost:8000")
        print("   • Configure your BigQuery credentials")
        print("   • Run your ETL job from the Dagster UI")
    else:
        print("💥 Some tests failed. Check the logs above.")
    
    return all_passed

if __name__ == "__main__":
    main()
