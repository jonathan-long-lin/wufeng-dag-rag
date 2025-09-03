#!/usr/bin/env python3
"""
Test script to verify the root redirect works
"""
import requests
import time

def test_redirect():
    """Test that root path redirects to /docs"""
    try:
        # Test the redirect
        response = requests.get("http://localhost:8080/", allow_redirects=False)
        
        if response.status_code == 307:  # FastAPI RedirectResponse default status
            print(f"✅ Root path redirect working! Status: {response.status_code}")
            print(f"📍 Location header: {response.headers.get('location')}")
            return True
        else:
            print(f"❌ Expected redirect (307), got: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Is it running on port 8080?")
        return False
    except Exception as e:
        print(f"❌ Error testing redirect: {e}")
        return False

def test_docs_endpoint():
    """Test that /docs endpoint is accessible"""
    try:
        response = requests.get("http://localhost:8080/docs")
        if response.status_code == 200:
            print("✅ /docs endpoint accessible!")
            return True
        else:
            print(f"❌ /docs returned status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error accessing /docs: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Backend Root Redirect...")
    print("=" * 40)
    
    # Wait a moment for server to be ready
    print("⏳ Waiting for server...")
    time.sleep(2)
    
    redirect_ok = test_redirect()
    docs_ok = test_docs_endpoint()
    
    print("=" * 40)
    if redirect_ok and docs_ok:
        print("🎉 All tests passed!")
    else:
        print("💥 Some tests failed!")
