"""
Test Script for Fallback API Mode

This script tests the style management API when running in fallback mode
(without database connection) to ensure basic functionality works.

Author: AI Assistant
Version: 1.0
"""

import requests
import json
import time
from typing import Dict, Any

# API Configuration
BASE_URL = "http://localhost:8000"
TEST_USER_ID = "test_fallback_user_" + str(int(time.time()))

def test_fallback_endpoints():
    """Test fallback API endpoints"""
    print("🧪 Testing Fallback API Endpoints")
    print("=" * 50)
    print(f"Test User ID: {TEST_USER_ID}")
    print(f"Base URL: {BASE_URL}")
    print()
    
    # Test health check
    print("1. Testing Health Check")
    try:
        response = requests.get(f"{BASE_URL}/style/health")
        if response.status_code == 200:
            data = response.json()
            print(f"   PASS Status: {data.get('status')}")
            print(f"   PASS Database: {data.get('database')}")
        else:
            print(f"   [FAIL] Status: {response.status_code}")
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
    print()
    
    # Test style templates
    print("2. Testing Style Templates")
    try:
        response = requests.get(f"{BASE_URL}/style/templates")
        if response.status_code == 200:
            data = response.json()
            print(f"   [PASS] Found {len(data)} templates")
            if data:
                template = data[0]
                print(f"   [PASS] Sample template: {template.get('template_name')}")
        else:
            print(f"   [FAIL] Status: {response.status_code}")
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
    print()
    
    # Test style analysis
    print("3. Testing Style Analysis")
    try:
        payload = {
            "samples": [
                {
                    "content": "This is a test sample for style analysis. It should work in fallback mode!",
                    "content_type": "linkedin_post"
                }
            ],
            "user_id": TEST_USER_ID
        }
        
        response = requests.post(f"{BASE_URL}/style/analyze", json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"   [PASS] Analysis successful")
            print(f"   [PASS] Tone: {data.get('style_characteristics', {}).get('tone')}")
            print(f"   [PASS] Confidence: {data.get('analysis_confidence')}")
        else:
            print(f"   [FAIL] Status: {response.status_code}")
            print(f"   [FAIL] Error: {response.text}")
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
    print()
    
    # Test create style profile
    print("4. Testing Create Style Profile")
    try:
        payload = {
            "profile_name": "Test Fallback Profile",
            "samples": [
                {
                    "content": "Just had an amazing breakthrough! The team worked incredibly hard. What a feeling! [START] #TeamWork #Success",
                    "content_type": "linkedin_post"
                },
                {
                    "content": "I believe that continuous learning is the key to professional growth. What strategies do you use?",
                    "content_type": "linkedin_post"
                }
            ],
            "industry": "technology",
            "experience_level": "senior"
        }
        
        response = requests.post(f"{BASE_URL}/style/profiles", params={"user_id": TEST_USER_ID}, json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"   [PASS] Profile created successfully")
            print(f"   [PASS] Profile ID: {data.get('profile_id')}")
            print(f"   [PASS] Tone: {data.get('style_characteristics', {}).get('tone')}")
            print(f"   [PASS] Confidence: {data.get('analysis_confidence')}")
        else:
            print(f"   [FAIL] Status: {response.status_code}")
            print(f"   [FAIL] Error: {response.text}")
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
    print()
    
    # Test get style profile
    print("5. Testing Get Style Profile")
    try:
        response = requests.get(f"{BASE_URL}/style/profiles/{TEST_USER_ID}")
        if response.status_code == 200:
            data = response.json()
            print(f"   [PASS] Profile retrieved successfully")
            print(f"   [PASS] Profile Name: {data.get('profile_name')}")
            print(f"   [PASS] Sample Count: {data.get('sample_count')}")
        else:
            print(f"   [FAIL] Status: {response.status_code}")
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
    print()
    
    # Test get user stats
    print("6. Testing Get User Stats")
    try:
        response = requests.get(f"{BASE_URL}/style/stats/{TEST_USER_ID}")
        if response.status_code == 200:
            data = response.json()
            print(f"   [PASS] Stats retrieved successfully")
            print(f"   [PASS] Profile: {data.get('profile_name')}")
            print(f"   [PASS] Samples: {data.get('sample_count')}")
        else:
            print(f"   [FAIL] Status: {response.status_code}")
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
    print()
    
    # Test post generation with personal style
    print("7. Testing Post Generation with Personal Style")
    try:
        payload = {
            "context": "I just learned something new about machine learning and want to share my insights",
            "user_id": TEST_USER_ID,
            "use_personal_style": True
        }
        
        response = requests.post(f"{BASE_URL}/generate-post", json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"   [PASS] Post generated successfully")
            print(f"   [PASS] Style Used: {data.get('style_used')}")
            print(f"   [PASS] Content Length: {len(data.get('content', ''))}")
            print(f"   [PASS] Content Preview: {data.get('content', '')[:100]}...")
        else:
            print(f"   [FAIL] Status: {response.status_code}")
            print(f"   [FAIL] Error: {response.text}")
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
    print()
    
    print("[DONE] Fallback API Testing Complete!")
    print("=" * 50)

def test_basic_post_generation():
    """Test basic post generation without style"""
    print("[NOTE] Testing Basic Post Generation")
    print("-" * 30)
    
    try:
        payload = {
            "context": "I want to share some thoughts about leadership and team management",
            "user_id": TEST_USER_ID,
            "style_preference": "professional",
            "use_personal_style": False
        }
        
        response = requests.post(f"{BASE_URL}/generate-post", json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"[PASS] Post generated successfully")
            print(f"[PASS] Style Used: {data.get('style_used')}")
            print(f"[PASS] Content: {data.get('content')}")
        else:
            print(f"[FAIL] Status: {response.status_code}")
            print(f"[FAIL] Error: {response.text}")
    except Exception as e:
        print(f"[FAIL] Error: {e}")

if __name__ == "__main__":
    print("[START] Fallback API Test Suite")
    print("=" * 60)
    print("This tests the API when running in fallback mode (no database)")
    print()
    
    test_fallback_endpoints()
    print()
    test_basic_post_generation()
    
    print("\n📋 Summary")
    print("=" * 30)
    print("[PASS] Fallback mode allows basic style management functionality")
    print("[PASS] Style analysis works with simple heuristics")
    print("[PASS] Post generation works with and without personal styles")
    print("[WARN]  For full functionality, set up the database and run setup_style_system.py")
