"""
API Endpoints Test Script

This script tests all the style management API endpoints to ensure
they work correctly and return expected responses.

Author: AI Assistant
Version: 1.0
"""

import requests
import json
import time
from typing import Dict, Any

# API Configuration
BASE_URL = "http://localhost:8000"
TEST_USER_ID = "test_user_api_" + str(int(time.time()))

class APITester:
    """Test class for API endpoints"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
    
    def log_test(self, test_name: str, success: bool, message: str = ""):
        """Log test result"""
        status = "PASS" if success else "FAIL"
        print(f"{status} {test_name}")
        if message:
            print(f"   {message}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message
        })
    
    def test_health_check(self):
        """Test API health check"""
        try:
            response = self.session.get(f"{self.base_url}/")
            success = response.status_code == 200
            self.log_test("API Health Check", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("API Health Check", False, f"Error: {str(e)}")
            return False
    
    def test_style_health_check(self):
        """Test style management health check"""
        try:
            response = self.session.get(f"{self.base_url}/style/health")
            success = response.status_code == 200
            data = response.json()
            self.log_test("Style Health Check", success, f"Status: {data.get('status', 'unknown')}")
            return success
        except Exception as e:
            self.log_test("Style Health Check", False, f"Error: {str(e)}")
            return False
    
    def test_create_style_profile(self):
        """Test creating a style profile"""
        try:
            samples = [
                {
                    "content": "Just had an amazing breakthrough in our project! The team worked incredibly hard and we finally cracked the code. What a feeling! [START] #TeamWork #Success #Innovation",
                    "content_type": "linkedin_post",
                    "title": "Project Success",
                    "context": "Celebrating a major milestone"
                },
                {
                    "content": "I believe that continuous learning is the key to professional growth. In my experience, those who invest in their skills and knowledge consistently outperform their peers. What strategies do you use for personal development?",
                    "content_type": "linkedin_post"
                },
                {
                    "content": "The implementation of our new system has been challenging but rewarding. We encountered several technical obstacles, but through collaborative problem-solving, we achieved our objectives ahead of schedule.",
                    "content_type": "email"
                }
            ]
            
            payload = {
                "profile_name": "My Professional Style",
                "samples": samples,
                "industry": "technology",
                "experience_level": "senior"
            }
            
            response = self.session.post(
                f"{self.base_url}/style/profiles",
                params={"user_id": TEST_USER_ID},
                json=payload
            )
            
            success = response.status_code == 200
            if success:
                data = response.json()
                self.log_test("Create Style Profile", success, f"Profile ID: {data.get('profile_id')}, Confidence: {data.get('analysis_confidence')}")
                return data
            else:
                self.log_test("Create Style Profile", success, f"Status: {response.status_code}, Error: {response.text}")
                return None
                
        except Exception as e:
            self.log_test("Create Style Profile", False, f"Error: {str(e)}")
            return None
    
    def test_get_style_profile(self):
        """Test getting a style profile"""
        try:
            response = self.session.get(f"{self.base_url}/style/profiles/{TEST_USER_ID}")
            success = response.status_code == 200
            if success:
                data = response.json()
                self.log_test("Get Style Profile", success, f"Profile: {data.get('profile_name')}, Tone: {data.get('style_characteristics', {}).get('tone')}")
                return data
            else:
                self.log_test("Get Style Profile", success, f"Status: {response.status_code}")
                return None
        except Exception as e:
            self.log_test("Get Style Profile", False, f"Error: {str(e)}")
            return None
    
    def test_add_writing_sample(self):
        """Test adding a writing sample"""
        try:
            params = {
                "user_id": TEST_USER_ID,
                "content": "Another sample of my writing style. This one is more casual and includes some technical terms. What do you think about this approach? #feedback #writing",
                "content_type": "linkedin_post",
                "title": "Casual Technical Post",
                "context": "Testing style adaptation"
            }
            
            response = self.session.post(f"{self.base_url}/style/samples", params=params)
            success = response.status_code == 200
            self.log_test("Add Writing Sample", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Add Writing Sample", False, f"Error: {str(e)}")
            return False
    
    def test_get_writing_samples(self):
        """Test getting writing samples"""
        try:
            response = self.session.get(f"{self.base_url}/style/samples/{TEST_USER_ID}?limit=5")
            success = response.status_code == 200
            if success:
                data = response.json()
                self.log_test("Get Writing Samples", success, f"Found {len(data)} samples")
                return data
            else:
                self.log_test("Get Writing Samples", success, f"Status: {response.status_code}")
                return []
        except Exception as e:
            self.log_test("Get Writing Samples", False, f"Error: {str(e)}")
            return []
    
    def test_get_style_templates(self):
        """Test getting style templates"""
        try:
            response = self.session.get(f"{self.base_url}/style/templates?featured_only=true")
            success = response.status_code == 200
            if success:
                data = response.json()
                self.log_test("Get Style Templates", success, f"Found {len(data)} templates")
                return data
            else:
                self.log_test("Get Style Templates", success, f"Status: {response.status_code}")
                return []
        except Exception as e:
            self.log_test("Get Style Templates", False, f"Error: {str(e)}")
            return []
    
    def test_create_profile_from_template(self):
        """Test creating profile from template"""
        try:
            # First get available templates
            templates = self.test_get_style_templates()
            if not templates:
                self.log_test("Create Profile from Template", False, "No templates available")
                return None
            
            template_id = templates[0]["template_id"]
            
            params = {
                "user_id": f"{TEST_USER_ID}_template",
                "template_id": template_id,
                "profile_name": "Template-Based Style"
            }
            
            response = self.session.post(f"{self.base_url}/style/profiles/from-template", params=params)
            success = response.status_code == 200
            if success:
                data = response.json()
                self.log_test("Create Profile from Template", success, f"Profile ID: {data.get('profile_id')}")
                return data
            else:
                self.log_test("Create Profile from Template", success, f"Status: {response.status_code}")
                return None
        except Exception as e:
            self.log_test("Create Profile from Template", False, f"Error: {str(e)}")
            return None
    
    def test_analyze_writing_style(self):
        """Test analyzing writing style"""
        try:
            payload = {
                "samples": [
                    {
                        "content": "This is a test sample for style analysis. It should demonstrate various writing characteristics and patterns.",
                        "content_type": "linkedin_post"
                    }
                ],
                "user_id": TEST_USER_ID
            }
            
            response = self.session.post(f"{self.base_url}/style/analyze", json=payload)
            success = response.status_code == 200
            if success:
                data = response.json()
                self.log_test("Analyze Writing Style", success, f"Tone: {data.get('style_characteristics', {}).get('tone')}, Confidence: {data.get('analysis_confidence')}")
                return data
            else:
                self.log_test("Analyze Writing Style", success, f"Status: {response.status_code}")
                return None
        except Exception as e:
            self.log_test("Analyze Writing Style", False, f"Error: {str(e)}")
            return None
    
    def test_generate_post_with_personal_style(self):
        """Test generating post with personal style"""
        try:
            payload = {
                "context": "I just learned something new about machine learning and want to share my insights",
                "user_id": TEST_USER_ID,
                "use_personal_style": True
            }
            
            response = self.session.post(f"{self.base_url}/generate-post", json=payload)
            success = response.status_code == 200
            if success:
                data = response.json()
                self.log_test("Generate Post with Personal Style", success, f"Style Used: {data.get('style_used')}, Confidence: {data.get('style_confidence')}")
                return data
            else:
                self.log_test("Generate Post with Personal Style", success, f"Status: {response.status_code}")
                return None
        except Exception as e:
            self.log_test("Generate Post with Personal Style", False, f"Error: {str(e)}")
            return None
    
    def test_generate_post_without_personal_style(self):
        """Test generating post without personal style"""
        try:
            payload = {
                "context": "I want to share some thoughts about leadership and team management",
                "user_id": TEST_USER_ID,
                "style_preference": "professional",
                "use_personal_style": False
            }
            
            response = self.session.post(f"{self.base_url}/generate-post", json=payload)
            success = response.status_code == 200
            if success:
                data = response.json()
                self.log_test("Generate Post without Personal Style", success, f"Style Used: {data.get('style_used')}")
                return data
            else:
                self.log_test("Generate Post without Personal Style", success, f"Status: {response.status_code}")
                return None
        except Exception as e:
            self.log_test("Generate Post without Personal Style", False, f"Error: {str(e)}")
            return None
    
    def test_track_style_usage(self):
        """Test tracking style usage"""
        try:
            # First get user's profile
            profile = self.test_get_style_profile()
            if not profile:
                self.log_test("Track Style Usage", False, "No profile found")
                return False
            
            payload = {
                "post_id": "test_post_" + str(int(time.time())),
                "style_profile_id": profile["profile_id"],
                "generation_parameters": {
                    "temperature": 0.7,
                    "max_tokens": 500,
                    "model": "llama-3.1-8b-instant"
                },
                "style_confidence": 0.85,
                "user_feedback": "positive",
                "user_rating": 5
            }
            
            response = self.session.post(f"{self.base_url}/style/usage/track", params={"user_id": TEST_USER_ID}, json=payload)
            success = response.status_code == 200
            self.log_test("Track Style Usage", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Track Style Usage", False, f"Error: {str(e)}")
            return False
    
    def test_get_user_style_stats(self):
        """Test getting user style stats"""
        try:
            response = self.session.get(f"{self.base_url}/style/stats/{TEST_USER_ID}")
            success = response.status_code == 200
            if success:
                data = response.json()
                self.log_test("Get User Style Stats", success, f"Profile: {data.get('profile_name')}, Samples: {data.get('sample_count')}")
                return data
            else:
                self.log_test("Get User Style Stats", success, f"Status: {response.status_code}")
                return None
        except Exception as e:
            self.log_test("Get User Style Stats", False, f"Error: {str(e)}")
            return None
    
    def test_update_style_profile(self):
        """Test updating style profile"""
        try:
            # First get user's profile
            profile = self.test_get_style_profile()
            if not profile:
                self.log_test("Update Style Profile", False, "No profile found")
                return False
            
            payload = {
                "profile_name": "Updated Professional Style",
                "industry": "consulting",
                "experience_level": "executive"
            }
            
            response = self.session.put(f"{self.base_url}/style/profiles/{profile['profile_id']}", json=payload)
            success = response.status_code == 200
            self.log_test("Update Style Profile", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Update Style Profile", False, f"Error: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all API tests"""
        print("Starting API Endpoints Test Suite")
        print("=" * 60)
        print(f"Test User ID: {TEST_USER_ID}")
        print(f"Base URL: {self.base_url}")
        print()
        
        # Basic health checks
        self.test_health_check()
        self.test_style_health_check()
        print()
        
        # Style profile management
        print("[CHART] Style Profile Management Tests")
        print("-" * 40)
        self.test_create_style_profile()
        self.test_get_style_profile()
        self.test_update_style_profile()
        print()
        
        # Writing sample management
        print("[NOTE] Writing Sample Management Tests")
        print("-" * 40)
        self.test_add_writing_sample()
        self.test_get_writing_samples()
        print()
        
        # Style templates
        print("[ART] Style Template Tests")
        print("-" * 40)
        self.test_get_style_templates()
        self.test_create_profile_from_template()
        print()
        
        # Style analysis
        print("[SEARCH] Style Analysis Tests")
        print("-" * 40)
        self.test_analyze_writing_style()
        print()
        
        # Post generation
        print("[NOTE] Post Generation Tests")
        print("-" * 40)
        self.test_generate_post_with_personal_style()
        self.test_generate_post_without_personal_style()
        print()
        
        # Usage tracking
        print("[UP] Usage Tracking Tests")
        print("-" * 40)
        self.test_track_style_usage()
        self.test_get_user_style_stats()
        print()
        
        # Summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print("Test Summary")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        print()
        
        if failed_tests > 0:
            print("Failed Tests:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  FAIL {result['test']}: {result['message']}")
        
        print()
        print("API Testing Complete!")

def main():
    """Main test function"""
    tester = APITester(BASE_URL)
    tester.run_all_tests()

if __name__ == "__main__":
    main()
