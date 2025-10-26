"""
Frontend Integration Test

This script tests the integration between the frontend and backend
for the style management features.

Author: AI Assistant
Version: 1.0
"""

import requests
import json
import time

def test_frontend_backend_integration():
    """Test that frontend can communicate with backend style management API"""
    
    print("🧪 Testing Frontend-Backend Integration")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    test_user_id = "test_frontend_integration"
    
    # Test 1: Check if backend is running
    print("\n1. Testing Backend Availability...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("[PASS] Backend is running")
        else:
            print(f"[FAIL] Backend returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Backend not accessible: {e}")
        return False
    
    # Test 2: Check style health endpoint
    print("\n2. Testing Style Management Health...")
    try:
        response = requests.get(f"{base_url}/style/health")
        if response.status_code == 200:
            print("[PASS] Style management API is healthy")
        else:
            print(f"[FAIL] Style management API returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Style management API error: {e}")
        return False
    
    # Test 3: Test style profile creation (simulating frontend request)
    print("\n3. Testing Style Profile Creation...")
    try:
        profile_data = {
            "profile_name": "Frontend Test Profile",
            "samples": [
                {
                    "content": "Just finished an amazing project! The team collaboration was incredible and we learned so much. #teamwork #success",
                    "content_type": "linkedin_post",
                    "title": "Project Success",
                    "context": "Celebrating team achievement"
                },
                {
                    "content": "Excited to share some insights from our latest product launch. The market response has been overwhelming!",
                    "content_type": "linkedin_post",
                    "title": "Product Launch",
                    "context": "Product announcement"
                }
            ],
            "industry": "technology",
            "experience_level": "senior"
        }
        
        response = requests.post(
            f"{base_url}/style/profiles",
            json=profile_data,
            params={"user_id": test_user_id}
        )
        
        if response.status_code == 200:
            profile = response.json()
            print(f"[PASS] Style profile created: {profile['profile_name']}")
            print(f"   Confidence: {(profile['analysis_confidence'] * 100):.1f}%")
            print(f"   Tone: {profile['style_characteristics']['tone']}")
        else:
            print(f"[FAIL] Style profile creation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"[FAIL] Style profile creation error: {e}")
        return False
    
    # Test 4: Test style templates endpoint
    print("\n4. Testing Style Templates...")
    try:
        response = requests.get(f"{base_url}/style/templates?featured_only=true")
        if response.status_code == 200:
            templates = response.json()
            print(f"[PASS] Found {len(templates)} style templates")
            for template in templates[:2]:  # Show first 2
                print(f"   - {template['template_name']} ({template['category']})")
        else:
            print(f"[FAIL] Style templates failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Style templates error: {e}")
        return False
    
    # Test 5: Test style analysis endpoint
    print("\n5. Testing Style Analysis...")
    try:
        analysis_data = {
            "samples": [
                {
                    "content": "This is a test sample for style analysis. It should help us understand the writing patterns and characteristics.",
                    "content_type": "linkedin_post",
                    "title": "Test Sample",
                    "context": "Testing"
                }
            ],
            "user_id": test_user_id
        }
        
        response = requests.post(f"{base_url}/style/analyze", json=analysis_data)
        if response.status_code == 200:
            analysis = response.json()
            print(f"[PASS] Style analysis completed")
            print(f"   Tone: {analysis['style_characteristics']['tone']}")
            print(f"   Confidence: {(analysis['analysis_confidence'] * 100):.1f}%")
        else:
            print(f"[FAIL] Style analysis failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Style analysis error: {e}")
        return False
    
    # Test 6: Test post generation with personal style
    print("\n6. Testing Post Generation with Personal Style...")
    try:
        post_data = {
            "context": "I want to share my thoughts on the future of AI in software development",
            "user_id": test_user_id,
            "style_preference": "professional",
            "use_personal_style": True
        }
        
        response = requests.post(f"{base_url}/generate-post", json=post_data)
        if response.status_code == 200:
            post = response.json()
            print(f"[PASS] Post generated with personal style")
            print(f"   Style Used: {post.get('style_used', 'N/A')}")
            print(f"   Style Confidence: {post.get('style_confidence', 'N/A')}")
            print(f"   Content Preview: {post['content'][:100]}...")
        else:
            print(f"[FAIL] Post generation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"[FAIL] Post generation error: {e}")
        return False
    
    print("\n[DONE] All Frontend-Backend Integration Tests Passed!")
    print("\nThe style management system is ready for frontend use.")
    print("\nNext steps:")
    print("1. Open http://localhost:3000 in your browser")
    print("2. Click 'Manage My Style' to access the style manager")
    print("3. Create your personal style profile")
    print("4. Generate posts with your unique writing style!")
    
    return True

def test_react_server():
    """Test if React development server is running"""
    print("\n[WEB] Testing React Development Server...")
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("[PASS] React development server is running")
            return True
        else:
            print(f"[FAIL] React server returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] React server not accessible: {e}")
        print("   Make sure to run 'npm start' in the project directory")
        return False

def main():
    """Main test function"""
    print("[START] Frontend Integration Test Suite")
    print("=" * 50)
    
    # Test React server
    react_running = test_react_server()
    
    # Test backend integration
    backend_working = test_frontend_backend_integration()
    
    # Summary
    print("\n[CHART] Test Summary")
    print("=" * 30)
    print(f"React Server: {'[PASS] Running' if react_running else '[FAIL] Not Running'}")
    print(f"Backend Integration: {'[PASS] Working' if backend_working else '[FAIL] Failed'}")
    
    if react_running and backend_working:
        print("\n[DONE] Everything is working perfectly!")
        print("You can now use the full style management system.")
    else:
        print("\n[WARN]  Some issues detected. Please check the errors above.")
        
        if not react_running:
            print("\nTo start React server:")
            print("1. Open a new terminal")
            print("2. Navigate to the project directory")
            print("3. Run: npm start")
        
        if not backend_working:
            print("\nTo start backend server:")
            print("1. Open a new terminal")
            print("2. Navigate to the project directory")
            print("3. Run: python main.py")

if __name__ == "__main__":
    main()
