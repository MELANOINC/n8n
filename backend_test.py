#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Idea Logger App
Tests all CRUD operations, search functionality, and metadata endpoints
"""

import requests
import json
import time
from typing import Dict, List, Any

# Use the production URL from frontend/.env
BASE_URL = "https://e20d89f2-3a56-4c18-8e54-8510e6eaca23.preview.emergentagent.com/api"

class IdeaLoggerAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.created_ideas = []  # Track created ideas for cleanup
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details
        })
        print(f"{status} {test_name}")
        if details:
            print(f"   Details: {details}")
    
    def test_basic_endpoint(self):
        """Test GET /api/ - Basic endpoint"""
        try:
            response = requests.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                if data.get("message") == "Idea Logger API":
                    self.log_test("Basic API Endpoint", True, "API is responding correctly")
                    return True
                else:
                    self.log_test("Basic API Endpoint", False, f"Unexpected response: {data}")
                    return False
            else:
                self.log_test("Basic API Endpoint", False, f"Status code: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Basic API Endpoint", False, f"Exception: {str(e)}")
            return False
    
    def test_create_idea(self, idea_data: Dict[str, Any]) -> str:
        """Test POST /api/ideas - Create new idea"""
        try:
            response = requests.post(f"{self.base_url}/ideas", json=idea_data)
            if response.status_code == 200:
                data = response.json()
                idea_id = data.get("id")
                if idea_id:
                    self.created_ideas.append(idea_id)
                    self.log_test(f"Create Idea: {idea_data['title']}", True, f"Created with ID: {idea_id}")
                    return idea_id
                else:
                    self.log_test(f"Create Idea: {idea_data['title']}", False, "No ID returned")
                    return None
            else:
                self.log_test(f"Create Idea: {idea_data['title']}", False, f"Status: {response.status_code}, Response: {response.text}")
                return None
        except Exception as e:
            self.log_test(f"Create Idea: {idea_data['title']}", False, f"Exception: {str(e)}")
            return None
    
    def test_get_all_ideas(self):
        """Test GET /api/ideas - Get all ideas"""
        try:
            response = requests.get(f"{self.base_url}/ideas")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Get All Ideas", True, f"Retrieved {len(data)} ideas")
                    return data
                else:
                    self.log_test("Get All Ideas", False, "Response is not a list")
                    return None
            else:
                self.log_test("Get All Ideas", False, f"Status code: {response.status_code}")
                return None
        except Exception as e:
            self.log_test("Get All Ideas", False, f"Exception: {str(e)}")
            return None
    
    def test_get_idea_by_id(self, idea_id: str):
        """Test GET /api/ideas/{idea_id} - Get specific idea"""
        try:
            response = requests.get(f"{self.base_url}/ideas/{idea_id}")
            if response.status_code == 200:
                data = response.json()
                if data.get("id") == idea_id:
                    self.log_test(f"Get Idea by ID: {idea_id}", True, f"Retrieved idea: {data.get('title')}")
                    return data
                else:
                    self.log_test(f"Get Idea by ID: {idea_id}", False, "ID mismatch in response")
                    return None
            else:
                self.log_test(f"Get Idea by ID: {idea_id}", False, f"Status code: {response.status_code}")
                return None
        except Exception as e:
            self.log_test(f"Get Idea by ID: {idea_id}", False, f"Exception: {str(e)}")
            return None
    
    def test_update_idea(self, idea_id: str, update_data: Dict[str, Any]):
        """Test PUT /api/ideas/{idea_id} - Update idea"""
        try:
            response = requests.put(f"{self.base_url}/ideas/{idea_id}", json=update_data)
            if response.status_code == 200:
                data = response.json()
                self.log_test(f"Update Idea: {idea_id}", True, f"Updated successfully")
                return data
            else:
                self.log_test(f"Update Idea: {idea_id}", False, f"Status: {response.status_code}, Response: {response.text}")
                return None
        except Exception as e:
            self.log_test(f"Update Idea: {idea_id}", False, f"Exception: {str(e)}")
            return None
    
    def test_archive_idea(self, idea_id: str):
        """Test DELETE /api/ideas/{idea_id} - Archive idea"""
        try:
            response = requests.delete(f"{self.base_url}/ideas/{idea_id}")
            if response.status_code == 200:
                data = response.json()
                self.log_test(f"Archive Idea: {idea_id}", True, "Archived successfully")
                return True
            else:
                self.log_test(f"Archive Idea: {idea_id}", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test(f"Archive Idea: {idea_id}", False, f"Exception: {str(e)}")
            return False
    
    def test_unarchive_idea(self, idea_id: str):
        """Test POST /api/ideas/{idea_id}/unarchive - Unarchive idea"""
        try:
            response = requests.post(f"{self.base_url}/ideas/{idea_id}/unarchive")
            if response.status_code == 200:
                data = response.json()
                self.log_test(f"Unarchive Idea: {idea_id}", True, "Unarchived successfully")
                return True
            else:
                self.log_test(f"Unarchive Idea: {idea_id}", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test(f"Unarchive Idea: {idea_id}", False, f"Exception: {str(e)}")
            return False
    
    def test_search_ideas(self, query: str):
        """Test GET /api/ideas/search?q=query - Search ideas"""
        try:
            response = requests.get(f"{self.base_url}/ideas/search", params={"q": query})
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test(f"Search Ideas: '{query}'", True, f"Found {len(data)} results")
                    return data
                else:
                    self.log_test(f"Search Ideas: '{query}'", False, "Response is not a list")
                    return None
            else:
                self.log_test(f"Search Ideas: '{query}'", False, f"Status code: {response.status_code}")
                return None
        except Exception as e:
            self.log_test(f"Search Ideas: '{query}'", False, f"Exception: {str(e)}")
            return None
    
    def test_get_tags(self):
        """Test GET /api/tags - Get all tags"""
        try:
            response = requests.get(f"{self.base_url}/tags")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Get All Tags", True, f"Retrieved {len(data)} tags")
                    return data
                else:
                    self.log_test("Get All Tags", False, "Response is not a list")
                    return None
            else:
                self.log_test("Get All Tags", False, f"Status code: {response.status_code}")
                return None
        except Exception as e:
            self.log_test("Get All Tags", False, f"Exception: {str(e)}")
            return None
    
    def test_get_categories(self):
        """Test GET /api/categories - Get all categories"""
        try:
            response = requests.get(f"{self.base_url}/categories")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Get All Categories", True, f"Retrieved {len(data)} categories")
                    return data
                else:
                    self.log_test("Get All Categories", False, "Response is not a list")
                    return None
            else:
                self.log_test("Get All Categories", False, f"Status code: {response.status_code}")
                return None
        except Exception as e:
            self.log_test("Get All Categories", False, f"Exception: {str(e)}")
            return None
    
    def test_filtering(self):
        """Test filtering functionality"""
        # Test category filtering
        try:
            response = requests.get(f"{self.base_url}/ideas", params={"category": "Business"})
            if response.status_code == 200:
                data = response.json()
                self.log_test("Filter by Category", True, f"Found {len(data)} business ideas")
            else:
                self.log_test("Filter by Category", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Filter by Category", False, f"Exception: {str(e)}")
        
        # Test tag filtering
        try:
            response = requests.get(f"{self.base_url}/ideas", params={"tag": "innovation"})
            if response.status_code == 200:
                data = response.json()
                self.log_test("Filter by Tag", True, f"Found {len(data)} ideas with 'innovation' tag")
            else:
                self.log_test("Filter by Tag", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Filter by Tag", False, f"Exception: {str(e)}")
        
        # Test archived filtering
        try:
            response = requests.get(f"{self.base_url}/ideas", params={"archived": True})
            if response.status_code == 200:
                data = response.json()
                self.log_test("Filter Archived Ideas", True, f"Found {len(data)} archived ideas")
            else:
                self.log_test("Filter Archived Ideas", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Filter Archived Ideas", False, f"Exception: {str(e)}")
    
    def test_edge_cases(self):
        """Test edge cases and error handling"""
        # Test non-existent idea ID
        try:
            response = requests.get(f"{self.base_url}/ideas/non-existent-id")
            if response.status_code == 404:
                self.log_test("Non-existent ID Error Handling", True, "Correctly returned 404")
            else:
                self.log_test("Non-existent ID Error Handling", False, f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_test("Non-existent ID Error Handling", False, f"Exception: {str(e)}")
        
        # Test empty search
        try:
            response = requests.get(f"{self.base_url}/ideas/search", params={"q": ""})
            if response.status_code in [200, 400]:  # Either should work
                self.log_test("Empty Search Handling", True, f"Status: {response.status_code}")
            else:
                self.log_test("Empty Search Handling", False, f"Unexpected status: {response.status_code}")
        except Exception as e:
            self.log_test("Empty Search Handling", False, f"Exception: {str(e)}")
    
    def run_comprehensive_test(self):
        """Run all tests in sequence"""
        print("=" * 60)
        print("IDEA LOGGER API COMPREHENSIVE TEST")
        print("=" * 60)
        
        # Test 1: Basic endpoint
        if not self.test_basic_endpoint():
            print("❌ Basic endpoint failed - stopping tests")
            return False
        
        # Test 2: Create several test ideas
        test_ideas = [
            {
                "title": "Revolutionary AI Assistant",
                "content": "An AI assistant that can understand context and provide personalized help across multiple domains including coding, writing, and research.",
                "category": "Technology",
                "tags": ["ai", "innovation", "productivity"]
            },
            {
                "title": "Sustainable Urban Farming",
                "content": "Vertical farming solutions for urban environments using hydroponic systems and renewable energy sources.",
                "category": "Environment",
                "tags": ["sustainability", "agriculture", "urban-planning"]
            },
            {
                "title": "Mobile App for Local Businesses",
                "content": "A platform connecting local businesses with customers through location-based services and community features.",
                "category": "Business",
                "tags": ["mobile", "local-business", "community"]
            },
            {
                "title": "Educational VR Platform",
                "content": "Virtual reality platform for immersive educational experiences in history, science, and arts.",
                "category": "Education",
                "tags": ["vr", "education", "immersive"]
            }
        ]
        
        created_ids = []
        for idea in test_ideas:
            idea_id = self.test_create_idea(idea)
            if idea_id:
                created_ids.append(idea_id)
        
        if not created_ids:
            print("❌ No ideas created successfully - stopping tests")
            return False
        
        # Test 3: Get all ideas
        all_ideas = self.test_get_all_ideas()
        
        # Test 4: Get specific ideas by ID
        for idea_id in created_ids[:2]:  # Test first 2 ideas
            self.test_get_idea_by_id(idea_id)
        
        # Test 5: Update an idea
        if created_ids:
            update_data = {
                "title": "Updated Revolutionary AI Assistant",
                "content": "Updated content with more details about the AI capabilities.",
                "tags": ["ai", "innovation", "productivity", "updated"]
            }
            self.test_update_idea(created_ids[0], update_data)
        
        # Test 6: Search functionality
        search_queries = ["AI", "sustainable", "business", "education", "innovation"]
        for query in search_queries:
            self.test_search_ideas(query)
        
        # Test 7: Archive and unarchive
        if len(created_ids) >= 2:
            # Archive an idea
            self.test_archive_idea(created_ids[1])
            # Unarchive it
            self.test_unarchive_idea(created_ids[1])
        
        # Test 8: Get tags and categories
        self.test_get_tags()
        self.test_get_categories()
        
        # Test 9: Filtering
        self.test_filtering()
        
        # Test 10: Edge cases
        self.test_edge_cases()
        
        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if total - passed > 0:
            print("\nFailed Tests:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"❌ {result['test']}: {result['details']}")
        
        return passed == total

if __name__ == "__main__":
    tester = IdeaLoggerAPITester()
    success = tester.run_comprehensive_test()
    
    if success:
        print("\n🎉 All tests passed! The API is working correctly.")
    else:
        print("\n⚠️  Some tests failed. Check the details above.")