"""
Test Post Generation Fix

This script tests the specific issue with post generation
when using personal style.

Author: AI Assistant
Version: 1.0
"""

import requests
import json

def test_post_generation_scenarios():
    """Test different post generation scenarios"""
    
    print("🧪 Testing Post Generation Scenarios")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    test_user_id = "test_post_generation_fix"
    
    # Test scenarios
    scenarios = [
        {
            "name": "Regular Post Generation (no personal style)",
            "data": {
                "context": "I learned to create my styled prompt today",
                "user_id": test_user_id,
                "style_preference": "professional",
                "use_personal_style": False
            }
        },
        {
            "name": "Personal Style Post Generation (no profile)",
            "data": {
                "context": "I learned to create my styled prompt today",
                "user_id": test_user_id,
                "style_preference": "professional",
                "use_personal_style": True
            }
        },
        {
            "name": "Personal Style Post Generation (with profile)",
            "data": {
                "context": "I learned to create my styled prompt today",
                "user_id": test_user_id,
                "style_preference": "professional",
                "use_personal_style": True
            },
            "setup": True
        }
    ]
    
    # Setup: Create a style profile for the last test
    if scenarios[2].get("setup"):
        print("\n[TOOL] Setting up style profile for test...")
        try:
            profile_data = {
                "profile_name": "Test Profile for Post Generation",
                "samples": [
                    {
                        "content": "Just finished an amazing project! The team collaboration was incredible and we learned so much. #teamwork #success",
                        "content_type": "linkedin_post",
                        "title": "Project Success",
                        "context": "Celebrating team achievement"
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
                print("[PASS] Style profile created successfully")
            else:
                print(f"[FAIL] Style profile creation failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"[FAIL] Style profile setup error: {e}")
            return False
    
    # Test each scenario
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{i}. {scenario['name']}")
        print("-" * 40)
        
        try:
            response = requests.post(
                f"{base_url}/generate-post",
                json=scenario['data']
            )
            
            if response.status_code == 200:
                post_data = response.json()
                print(f"[PASS] Success! Status: {response.status_code}")
                print(f"   Post ID: {post_data.get('post_id', 'N/A')}")
                print(f"   Style Used: {post_data.get('style_used', 'N/A')}")
                print(f"   Style Confidence: {post_data.get('style_confidence', 'N/A')}")
                print(f"   Content Preview: {post_data['content'][:100]}...")
            else:
                print(f"[FAIL] Failed! Status: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"[FAIL] Error: {e}")
            return False
    
    print("\n[DONE] All Post Generation Scenarios Passed!")
    return True

def test_nan_handling():
    """Test NaN handling in style characteristics"""
    
    print("\n[SEARCH] Testing NaN Handling in Style Characteristics")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    test_user_id = "test_nan_handling"
    
    try:
        # Create a profile with minimal content that might cause NaN
        profile_data = {
            "profile_name": "NaN Test Profile",
            "samples": [
                {
                    "content": "Test",
                    "content_type": "linkedin_post",
                    "title": "Minimal Test",
                    "context": "Testing"
                }
            ],
            "industry": "technology",
            "experience_level": "junior"
        }
        
        response = requests.post(
            f"{base_url}/style/profiles",
            json=profile_data,
            params={"user_id": test_user_id}
        )
        
        if response.status_code == 200:
            profile = response.json()
            characteristics = profile.get('style_characteristics', {})
            
            print("[PASS] Profile created successfully")
            print("   Checking for NaN values in characteristics...")
            
            # Check key metrics for NaN
            metrics_to_check = [
                'hashtag_usage', 'emoji_usage', 'formality_level',
                'vocabulary_complexity', 'sentence_length_avg'
            ]
            
            all_good = True
            for metric in metrics_to_check:
                value = characteristics.get(metric, 0)
                if isinstance(value, (int, float)) and not (value != value):  # Check for NaN
                    print(f"   [PASS] {metric}: {value}")
                else:
                    print(f"   [FAIL] {metric}: {value} (NaN or invalid)")
                    all_good = False
            
            if all_good:
                print("[PASS] No NaN values found in style characteristics")
                return True
            else:
                print("[FAIL] NaN values found in style characteristics")
                return False
        else:
            print(f"[FAIL] Profile creation failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"[FAIL] NaN handling test error: {e}")
        return False

def main():
    """Main test function"""
    print("[START] Post Generation Fix Test Suite")
    print("=" * 50)
    
    # Test post generation scenarios
    post_tests_passed = test_post_generation_scenarios()
    
    # Test NaN handling
    nan_tests_passed = test_nan_handling()
    
    # Summary
    print("\n[CHART] Test Summary")
    print("=" * 30)
    print(f"Post Generation: {'[PASS] Working' if post_tests_passed else '[FAIL] Failed'}")
    print(f"NaN Handling: {'[PASS] Working' if nan_tests_passed else '[FAIL] Failed'}")
    
    if post_tests_passed and nan_tests_passed:
        print("\n[DONE] All fixes are working correctly!")
        print("The post generation error should now be resolved.")
    else:
        print("\n[WARN]  Some issues still exist. Please check the errors above.")

if __name__ == "__main__":
    main()
