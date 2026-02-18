#!/usr/bin/env python3

import requests
import json
import sys
import uuid
from datetime import datetime
from typing import Dict, Any, Optional

class Prompt2UIAPITester:
    def __init__(self, base_url="https://ui-from-prompt.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.session_id = str(uuid.uuid4())
        self.tests_run = 0
        self.tests_passed = 0
        self.results = []
        self.project_id = None

    def log_result(self, test_name: str, passed: bool, details: str = "", response_data: Any = None):
        """Log test result"""
        self.tests_run += 1
        if passed:
            self.tests_passed += 1
            
        result = {
            "test": test_name,
            "passed": passed,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        if response_data:
            result["response_data"] = response_data
            
        self.results.append(result)
        
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"\n{status} - {test_name}")
        if details:
            print(f"   Details: {details}")
        if response_data and isinstance(response_data, dict):
            print(f"   Response keys: {list(response_data.keys())}")

    def make_request(self, method: str, endpoint: str, data: Any = None, params: Dict = None) -> tuple:
        """Make API request and return success status and response data"""
        url = f"{self.base_url}{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method.upper() == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method.upper() == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=30)
            else:
                return False, f"Unsupported method: {method}"
            
            # Try to parse JSON response
            try:
                response_data = response.json()
            except:
                response_data = {"raw_response": response.text}
            
            return response.status_code, response_data
            
        except requests.exceptions.Timeout:
            return 408, {"error": "Request timeout"}
        except requests.exceptions.ConnectionError:
            return 500, {"error": "Connection error"}
        except Exception as e:
            return 500, {"error": str(e)}

    def test_health_check(self):
        """Test GET /api/ endpoint"""
        status_code, data = self.make_request("GET", "/")
        
        if status_code == 200:
            expected_message = "Prompt2UI Web API"
            if isinstance(data, dict) and data.get("message") == expected_message:
                self.log_result("Health Check", True, "API is responding correctly", data)
                return True
            else:
                self.log_result("Health Check", False, f"Unexpected response format: {data}")
                return False
        else:
            self.log_result("Health Check", False, f"Status code: {status_code}, Response: {data}")
            return False

    def test_generate_variants(self):
        """Test POST /api/generate endpoint"""
        test_data = {
            "prompt": "A modern SaaS landing page with hero section, feature cards, and pricing table",
            "device": "desktop",
            "preset": "landing_page",
            "brand": {
                "primaryColor": "#6366F1",
                "secondaryColor": "#A855F7", 
                "font": "Inter",
                "name": "TestBrand"
            }
        }
        
        status_code, data = self.make_request("POST", "/generate", test_data)
        
        if status_code == 200:
            # Check response structure
            required_keys = ["project_id", "variants", "quality_results"]
            if all(key in data for key in required_keys):
                variants = data.get("variants", [])
                if len(variants) == 3:
                    # Store project_id for later tests
                    self.project_id = data["project_id"]
                    self.log_result("Generate Variants", True, f"Generated {len(variants)} variants", {
                        "project_id": self.project_id,
                        "variant_count": len(variants),
                        "quality_results_count": len(data.get("quality_results", []))
                    })
                    return True
                else:
                    self.log_result("Generate Variants", False, f"Expected 3 variants, got {len(variants)}")
                    return False
            else:
                missing_keys = [k for k in required_keys if k not in data]
                self.log_result("Generate Variants", False, f"Missing keys: {missing_keys}")
                return False
        else:
            self.log_result("Generate Variants", False, f"Status code: {status_code}, Response: {data}")
            return False

    def test_list_projects(self):
        """Test GET /api/projects endpoint"""
        status_code, data = self.make_request("GET", "/projects")
        
        if status_code == 200:
            if isinstance(data, dict) and "projects" in data:
                projects = data["projects"]
                if isinstance(projects, list):
                    self.log_result("List Projects", True, f"Retrieved {len(projects)} projects", {
                        "project_count": len(projects)
                    })
                    return True
                else:
                    self.log_result("List Projects", False, "Projects is not a list")
                    return False
            else:
                self.log_result("List Projects", False, "Missing 'projects' key in response")
                return False
        else:
            self.log_result("List Projects", False, f"Status code: {status_code}, Response: {data}")
            return False

    def test_get_specific_project(self):
        """Test GET /api/projects/{id} endpoint"""
        # Use the test project ID mentioned in the review request
        test_project_id = "637d94d8-ccf7-4b8d-81ea-e960b986d660"
        
        # Also test with newly created project if available
        project_ids_to_test = [test_project_id]
        if self.project_id:
            project_ids_to_test.append(self.project_id)
        
        for pid in project_ids_to_test:
            status_code, data = self.make_request("GET", f"/projects/{pid}")
            
            if status_code == 200:
                required_keys = ["id", "prompt", "device", "preset", "variants"]
                if all(key in data for key in required_keys):
                    self.log_result(f"Get Project {pid[:8]}...", True, "Project retrieved successfully", {
                        "project_id": data["id"],
                        "variant_count": len(data.get("variants", [])),
                        "device": data.get("device"),
                        "preset": data.get("preset")
                    })
                    return True
                else:
                    missing_keys = [k for k in required_keys if k not in data]
                    self.log_result(f"Get Project {pid[:8]}...", False, f"Missing keys: {missing_keys}")
            else:
                self.log_result(f"Get Project {pid[:8]}...", False, f"Status code: {status_code}")
        
        return False

    def test_figma_auth(self):
        """Test GET /api/figma/auth endpoint with updated scope and encoding"""
        params = {
            "session_id": self.session_id,
            "redirect_url": "https://ui-from-prompt.preview.emergentagent.com"
        }
        
        status_code, data = self.make_request("GET", "/figma/auth", params=params)
        
        if status_code == 200:
            if isinstance(data, dict) and "auth_url" in data:
                auth_url = data["auth_url"]
                callback_url = data.get("callback_url", "")
                
                # Check required components
                checks = {
                    "figma_oauth_base": "figma.com/oauth" in auth_url,
                    "client_id_present": "client_id=" in auth_url,
                    "correct_scope": "scope=file_content%3Aread" in auth_url,  # URL encoded
                    "callback_url_present": callback_url and "/api/figma/callback" in callback_url,
                    "state_parameter": "state=" in auth_url,
                    "response_type": "response_type=code" in auth_url
                }
                
                all_passed = all(checks.values())
                
                if all_passed:
                    self.log_result("Figma Auth", True, "Figma OAuth URL with correct scope and encoding", {
                        "auth_url_valid": True,
                        "callback_url": callback_url,
                        "scope_correct": "file_content:read" in auth_url or "file_content%3Aread" in auth_url,
                        "checks": checks
                    })
                    return True
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_result("Figma Auth", False, f"Failed checks: {failed_checks}. Auth URL: {auth_url}")
                    return False
            else:
                self.log_result("Figma Auth", False, "Missing 'auth_url' in response")
                return False
        else:
            self.log_result("Figma Auth", False, f"Status code: {status_code}, Response: {data}")
            return False

    def test_figma_setup_info(self):
        """Test GET /api/figma/setup-info endpoint"""
        params = {
            "origin": "https://ui-from-prompt.preview.emergentagent.com"
        }
        
        status_code, data = self.make_request("GET", "/figma/setup-info", params=params)
        
        if status_code == 200:
            required_keys = ["callback_url", "client_id", "setup_steps"]
            if all(key in data for key in required_keys):
                callback_url = data["callback_url"]
                client_id = data["client_id"]
                setup_steps = data["setup_steps"]
                
                # Validate callback URL format
                callback_valid = "/api/figma/callback" in callback_url and "ui-from-prompt.preview.emergentagent.com" in callback_url
                
                # Validate client ID is present
                client_id_valid = bool(client_id and len(client_id) > 10)
                
                # Validate setup steps
                steps_valid = isinstance(setup_steps, list) and len(setup_steps) >= 4
                
                if callback_valid and client_id_valid and steps_valid:
                    self.log_result("Figma Setup Info", True, "Setup info returned correctly", {
                        "callback_url": callback_url,
                        "client_id_length": len(client_id) if client_id else 0,
                        "setup_steps_count": len(setup_steps),
                        "callback_url_valid": callback_valid
                    })
                    return True
                else:
                    self.log_result("Figma Setup Info", False, f"Invalid setup info - callback_valid: {callback_valid}, client_id_valid: {client_id_valid}, steps_valid: {steps_valid}")
                    return False
            else:
                missing_keys = [k for k in required_keys if k not in data]
                self.log_result("Figma Setup Info", False, f"Missing keys: {missing_keys}")
                return False
        else:
            self.log_result("Figma Setup Info", False, f"Status code: {status_code}, Response: {data}")
            return False

    def test_figma_status(self):
        """Test GET /api/figma/status/{session_id} endpoint"""
        status_code, data = self.make_request("GET", f"/figma/status/{self.session_id}")
        
        if status_code == 200:
            if isinstance(data, dict) and "connected" in data:
                connected = data["connected"]
                self.log_result("Figma Status", True, f"Figma connection status: {connected}", {
                    "connected": connected,
                    "user_name": data.get("user_name", ""),
                    "user_email": data.get("user_email", "")
                })
                return True
            else:
                self.log_result("Figma Status", False, "Missing 'connected' in response")
                return False
        else:
            self.log_result("Figma Status", False, f"Status code: {status_code}, Response: {data}")
            return False

    def test_figma_disconnect(self):
        """Test POST /api/figma/disconnect/{session_id} endpoint"""
        status_code, data = self.make_request("POST", f"/figma/disconnect/{self.session_id}")
        
        if status_code == 200:
            if isinstance(data, dict) and "disconnected" in data:
                disconnected = data["disconnected"]
                self.log_result("Figma Disconnect", True, f"Figma disconnect: {disconnected}", data)
                return True
            else:
                self.log_result("Figma Disconnect", False, "Missing 'disconnected' in response")
                return False
        else:
            self.log_result("Figma Disconnect", False, f"Status code: {status_code}, Response: {data}")
            return False

    def test_export_to_figma(self):
        """Test POST /api/export-to-figma endpoint"""
        # Use existing test project or newly created project
        test_project_id = self.project_id or "637d94d8-ccf7-4b8d-81ea-e960b986d660"
        
        export_data = {
            "project_id": test_project_id,
            "variant_index": 0,
            "session_id": self.session_id
        }
        
        status_code, data = self.make_request("POST", "/export-to-figma", export_data)
        
        if status_code == 200:
            required_keys = ["figma_node_tree", "svg_content", "quality_checks"]
            if all(key in data for key in required_keys):
                self.log_result("Export to Figma", True, "Export data generated successfully", {
                    "figma_connected": data.get("figma_connected", False),
                    "has_figma_node_tree": bool(data.get("figma_node_tree")),
                    "has_svg_content": bool(data.get("svg_content")),
                    "variant_name": data.get("variant_name", "")
                })
                return True
            else:
                missing_keys = [k for k in required_keys if k not in data]
                self.log_result("Export to Figma", False, f"Missing keys: {missing_keys}")
                return False
        elif status_code == 404:
            self.log_result("Export to Figma", False, f"Project not found: {test_project_id}")
            return False
        else:
            self.log_result("Export to Figma", False, f"Status code: {status_code}, Response: {data}")
            return False

    def run_all_tests(self):
        """Run all backend tests"""
        print(f"🚀 Starting Prompt2UI Web API Tests")
        print(f"📍 Base URL: {self.base_url}")
        print(f"🔑 Session ID: {self.session_id}")
        print("=" * 60)
        
        # Run tests in logical order
        test_methods = [
            self.test_health_check,
            self.test_generate_variants,  # This creates a project_id for later tests
            self.test_list_projects,
            self.test_get_specific_project,
            self.test_figma_auth,
            self.test_figma_setup_info,  # New endpoint test
            self.test_figma_status,
            self.test_figma_disconnect,
            self.test_export_to_figma,
        ]
        
        for test_method in test_methods:
            try:
                test_method()
            except Exception as e:
                self.log_result(test_method.__name__, False, f"Test threw exception: {str(e)}")
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        print(f"✅ Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%")
        
        return self.tests_passed, self.tests_run, self.results

def main():
    """Main test execution"""
    tester = Prompt2UIAPITester()
    passed, total, results = tester.run_all_tests()
    
    # Save detailed results
    results_file = "/app/test_reports/backend_test_results.json"
    with open(results_file, "w") as f:
        json.dump({
            "summary": {
                "tests_passed": passed,
                "tests_total": total,
                "success_rate": f"{(passed/total*100):.1f}%" if total > 0 else "0%",
                "test_timestamp": datetime.now().isoformat()
            },
            "detailed_results": results
        }, f, indent=2)
    
    print(f"\n📄 Detailed results saved to: {results_file}")
    
    # Return appropriate exit code
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())