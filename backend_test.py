#!/usr/bin/env python3
"""
Backend API Testing for Registration Form App
Tests all endpoints with comprehensive validation
"""

import requests
import json
import uuid
from datetime import datetime

# Get backend URL from environment
BACKEND_URL = "https://android-signup.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.test_results = []
        self.created_user_ids = []
        
    def log_result(self, test_name, success, message, response_data=None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "response_data": response_data
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name} - {message}")
        if response_data and not success:
            print(f"   Response: {response_data}")
    
    def test_health_check(self):
        """Test GET /api/ - Health check"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    self.log_result("Health Check", True, f"API is running: {data['message']}", data)
                else:
                    self.log_result("Health Check", False, "Response missing 'message' field", data)
            else:
                self.log_result("Health Check", False, f"HTTP {response.status_code}", response.text)
        except Exception as e:
            self.log_result("Health Check", False, f"Connection error: {str(e)}")
    
    def test_user_registration_valid(self):
        """Test POST /api/register with valid data"""
        test_data = {
            "name": "Alice Johnson",
            "email": f"alice.{uuid.uuid4().hex[:8]}@example.com",
            "phone": "1234567890",
            "age": 28
        }
        
        try:
            response = requests.post(f"{self.base_url}/register", 
                                   json=test_data, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ["id", "name", "email", "phone", "age", "createdAt"]
                
                if all(field in data for field in required_fields):
                    if data["email"] == test_data["email"] and data["name"] == test_data["name"]:
                        self.created_user_ids.append(data["id"])
                        self.log_result("User Registration (Valid)", True, "User registered successfully", data)
                    else:
                        self.log_result("User Registration (Valid)", False, "Response data doesn't match input", data)
                else:
                    missing = [f for f in required_fields if f not in data]
                    self.log_result("User Registration (Valid)", False, f"Missing fields: {missing}", data)
            else:
                self.log_result("User Registration (Valid)", False, f"HTTP {response.status_code}", response.text)
        except Exception as e:
            self.log_result("User Registration (Valid)", False, f"Request error: {str(e)}")
    
    def test_user_registration_duplicate_email(self):
        """Test POST /api/register with duplicate email"""
        # First, register a user
        test_email = f"duplicate.{uuid.uuid4().hex[:8]}@example.com"
        test_data = {
            "name": "Bob Smith",
            "email": test_email,
            "phone": "9876543210",
            "age": 30
        }
        
        try:
            # First registration
            response1 = requests.post(f"{self.base_url}/register", 
                                    json=test_data, 
                                    timeout=10)
            
            if response1.status_code == 200:
                data1 = response1.json()
                self.created_user_ids.append(data1["id"])
                
                # Second registration with same email
                response2 = requests.post(f"{self.base_url}/register", 
                                        json=test_data, 
                                        timeout=10)
                
                if response2.status_code == 400:
                    error_data = response2.json()
                    if "already registered" in error_data.get("detail", "").lower():
                        self.log_result("Duplicate Email Check", True, "Correctly rejected duplicate email", error_data)
                    else:
                        self.log_result("Duplicate Email Check", False, "Wrong error message for duplicate", error_data)
                else:
                    self.log_result("Duplicate Email Check", False, f"Expected 400, got {response2.status_code}", response2.text)
            else:
                self.log_result("Duplicate Email Check", False, f"Initial registration failed: {response1.status_code}", response1.text)
        except Exception as e:
            self.log_result("Duplicate Email Check", False, f"Request error: {str(e)}")
    
    def test_user_registration_invalid_email(self):
        """Test POST /api/register with invalid email format"""
        test_data = {
            "name": "Charlie Brown",
            "email": "invalid-email-format",
            "phone": "5555555555",
            "age": 25
        }
        
        try:
            response = requests.post(f"{self.base_url}/register", 
                                   json=test_data, 
                                   timeout=10)
            
            if response.status_code == 422:  # Pydantic validation error
                self.log_result("Invalid Email Format", True, "Correctly rejected invalid email format", response.json())
            else:
                self.log_result("Invalid Email Format", False, f"Expected 422, got {response.status_code}", response.text)
        except Exception as e:
            self.log_result("Invalid Email Format", False, f"Request error: {str(e)}")
    
    def test_user_registration_missing_fields(self):
        """Test POST /api/register with missing required fields"""
        test_data = {
            "name": "David Wilson",
            # Missing email, phone, age
        }
        
        try:
            response = requests.post(f"{self.base_url}/register", 
                                   json=test_data, 
                                   timeout=10)
            
            if response.status_code == 422:  # Pydantic validation error
                self.log_result("Missing Required Fields", True, "Correctly rejected missing fields", response.json())
            else:
                self.log_result("Missing Required Fields", False, f"Expected 422, got {response.status_code}", response.text)
        except Exception as e:
            self.log_result("Missing Required Fields", False, f"Request error: {str(e)}")
    
    def test_user_registration_invalid_age(self):
        """Test POST /api/register with invalid age values"""
        test_cases = [
            {"age": -5, "description": "negative age"},
            {"age": 0, "description": "zero age"},
            {"age": 150, "description": "unrealistic age"}
        ]
        
        for case in test_cases:
            test_data = {
                "name": "Eva Martinez",
                "email": f"eva.{uuid.uuid4().hex[:8]}@example.com",
                "phone": "7777777777",
                "age": case["age"]
            }
            
            try:
                response = requests.post(f"{self.base_url}/register", 
                                       json=test_data, 
                                       timeout=10)
                
                # Note: The current implementation doesn't validate age ranges, 
                # so this might pass. We'll report what actually happens.
                if response.status_code == 200:
                    data = response.json()
                    self.created_user_ids.append(data["id"])
                    self.log_result(f"Invalid Age ({case['description']})", False, 
                                  f"Should reject {case['description']} but accepted it", data)
                elif response.status_code == 422:
                    self.log_result(f"Invalid Age ({case['description']})", True, 
                                  f"Correctly rejected {case['description']}", response.json())
                else:
                    self.log_result(f"Invalid Age ({case['description']})", False, 
                                  f"Unexpected status {response.status_code}", response.text)
            except Exception as e:
                self.log_result(f"Invalid Age ({case['description']})", False, f"Request error: {str(e)}")
    
    def test_get_all_users(self):
        """Test GET /api/users - Get all registered users"""
        try:
            response = requests.get(f"{self.base_url}/users", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_result("Get All Users", True, f"Retrieved {len(data)} users", {"count": len(data)})
                else:
                    self.log_result("Get All Users", False, "Response is not a list", data)
            else:
                self.log_result("Get All Users", False, f"HTTP {response.status_code}", response.text)
        except Exception as e:
            self.log_result("Get All Users", False, f"Request error: {str(e)}")
    
    def test_get_specific_user_valid(self):
        """Test GET /api/users/{user_id} with valid user_id"""
        if not self.created_user_ids:
            self.log_result("Get Specific User (Valid)", False, "No users created in previous tests")
            return
        
        user_id = self.created_user_ids[0]
        try:
            response = requests.get(f"{self.base_url}/users/{user_id}", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ["id", "name", "email", "phone", "age", "createdAt"]
                
                if all(field in data for field in required_fields):
                    if data["id"] == user_id:
                        self.log_result("Get Specific User (Valid)", True, "Retrieved user successfully", data)
                    else:
                        self.log_result("Get Specific User (Valid)", False, "Wrong user ID in response", data)
                else:
                    missing = [f for f in required_fields if f not in data]
                    self.log_result("Get Specific User (Valid)", False, f"Missing fields: {missing}", data)
            else:
                self.log_result("Get Specific User (Valid)", False, f"HTTP {response.status_code}", response.text)
        except Exception as e:
            self.log_result("Get Specific User (Valid)", False, f"Request error: {str(e)}")
    
    def test_get_specific_user_invalid(self):
        """Test GET /api/users/{user_id} with invalid user_id"""
        invalid_id = str(uuid.uuid4())
        
        try:
            response = requests.get(f"{self.base_url}/users/{invalid_id}", timeout=10)
            
            if response.status_code == 404:
                error_data = response.json()
                if "not found" in error_data.get("detail", "").lower():
                    self.log_result("Get Specific User (Invalid)", True, "Correctly returned 404 for invalid ID", error_data)
                else:
                    self.log_result("Get Specific User (Invalid)", False, "Wrong error message for 404", error_data)
            else:
                self.log_result("Get Specific User (Invalid)", False, f"Expected 404, got {response.status_code}", response.text)
        except Exception as e:
            self.log_result("Get Specific User (Invalid)", False, f"Request error: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend tests"""
        print(f"🚀 Starting Backend API Tests for: {self.base_url}")
        print("=" * 60)
        
        # Run tests in order
        self.test_health_check()
        self.test_user_registration_valid()
        self.test_user_registration_duplicate_email()
        self.test_user_registration_invalid_email()
        self.test_user_registration_missing_fields()
        self.test_user_registration_invalid_age()
        self.test_get_all_users()
        self.test_get_specific_user_valid()
        self.test_get_specific_user_invalid()
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for r in self.test_results if r["success"])
        failed = len(self.test_results) - passed
        
        print(f"Total Tests: {len(self.test_results)}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        
        if failed > 0:
            print("\n🔍 FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  • {result['test']}: {result['message']}")
        
        return self.test_results

if __name__ == "__main__":
    tester = BackendTester()
    results = tester.run_all_tests()