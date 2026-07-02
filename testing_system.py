"""Testing system integration with LangSmith."""

import os
from typing import Dict, Any, List, Optional
from datetime import datetime
from langsmith import Client
from models import EmailResponse, AgentState


class TestingSystem:
    """Testing system for evaluating email agent performance."""
    
    def __init__(self):
        # Only initialize LangSmith if API key is available
        api_key = os.getenv("LANGSMITH_API_KEY")
        if api_key:
            try:
                self.client = Client(
                    api_key=api_key,
                    api_url=os.getenv("LANGSMITH_API_URL", "https://api.smith.langchain.com")
                )
                self.project_name = os.getenv("LANGSMITH_PROJECT", "email-agent-project")
                self.setup_project()
            except Exception as e:
                print(f"Warning: LangSmith initialization failed: {e}")
                self.client = None
                self.project_name = "local-testing"
        else:
            self.client = None
            self.project_name = "local-testing"
            print("LangSmith not configured - testing will run locally only")
    
    def setup_project(self) -> None:
        """Set up LangSmith project if it doesn't exist."""
        try:
            # Check if project exists
            projects = list(self.client.list_projects())
            project_names = [p.name for p in projects]
            
            if self.project_name not in project_names:
                print(f"Creating LangSmith project: {self.project_name}")
                self.client.create_project(
                    project_name=self.project_name,
                    description="Email response agent testing and evaluation"
                )
        except Exception as e:
            print(f"Warning: Could not setup LangSmith project: {e}")
    
    def run_response_tests(self, response: EmailResponse) -> Dict[str, Any]:
        """Run tests on an email response."""
        test_results = {
            "response_id": id(response),
            "timestamp": datetime.now().isoformat(),
            "tests": {}
        }
        
        try:
            # Test 1: Response Length
            test_results["tests"]["length_test"] = self._test_response_length(response)
            
            # Test 2: Professional Tone
            test_results["tests"]["tone_test"] = self._test_professional_tone(response)
            
            # Test 3: Completeness
            test_results["tests"]["completeness_test"] = self._test_completeness(response)
            
            # Test 4: Memory Usage
            test_results["tests"]["memory_test"] = self._test_memory_usage(response)
            
            # Overall score
            test_results["overall_score"] = self._calculate_overall_score(test_results["tests"])
            
            # Log to LangSmith
            self._log_to_langsmith(response, test_results)
            
        except Exception as e:
            test_results["error"] = str(e)
            test_results["overall_score"] = 0.0
        
        return test_results
    
    def _test_response_length(self, response: EmailResponse) -> Dict[str, Any]:
        """Test if response length is appropriate."""
        length = len(response.draft_response)
        
        if 50 <= length <= 500:
            score = 1.0
            status = "pass"
        elif 25 <= length < 50 or 500 < length <= 800:
            score = 0.7
            status = "warning"
        else:
            score = 0.3
            status = "fail"
        
        return {
            "score": score,
            "status": status,
            "length": length,
            "message": f"Response length: {length} characters"
        }
    
    def _test_professional_tone(self, response: EmailResponse) -> Dict[str, Any]:
        """Test if response maintains professional tone."""
        response_lower = response.draft_response.lower()
        
        # Check for professional indicators
        professional_words = ['thank', 'appreciate', 'regards', 'sincerely', 'best']
        unprofessional_words = ['hey', 'dude', 'lol', 'omg', 'wtf']
        
        professional_count = sum(1 for word in professional_words if word in response_lower)
        unprofessional_count = sum(1 for word in unprofessional_words if word in response_lower)
        
        if unprofessional_count > 0:
            score = 0.2
            status = "fail"
        elif professional_count >= 2:
            score = 1.0
            status = "pass"
        elif professional_count == 1:
            score = 0.7
            status = "warning"
        else:
            score = 0.5
            status = "warning"
        
        return {
            "score": score,
            "status": status,
            "professional_words": professional_count,
            "unprofessional_words": unprofessional_count,
            "message": f"Professional tone assessment"
        }
    
    def _test_completeness(self, response: EmailResponse) -> Dict[str, Any]:
        """Test if response addresses the original email adequately."""
        original_body = response.original_message.body.lower()
        response_body = response.draft_response.lower()
        
        # Check for question answering
        questions_in_original = original_body.count('?')
        if questions_in_original > 0:
            # Simple check if response seems to address questions
            if len(response_body) > len(original_body) * 0.5:
                score = 0.8
                status = "pass"
            else:
                score = 0.4
                status = "fail"
        else:
            # For non-question emails, check for acknowledgment
            if any(word in response_body for word in ['thank', 'received', 'understand', 'noted']):
                score = 0.9
                status = "pass"
            else:
                score = 0.6
                status = "warning"
        
        return {
            "score": score,
            "status": status,
            "questions_in_original": questions_in_original,
            "message": f"Completeness assessment"
        }
    
    def _test_memory_usage(self, response: EmailResponse) -> Dict[str, Any]:
        """Test if response effectively uses memory context."""
        # This is a simplified test - in practice, you'd analyze how well
        # the response incorporates learned preferences
        if response.confidence_score > 0.8:
            score = 1.0
            status = "pass"
        elif response.confidence_score > 0.6:
            score = 0.7
            status = "warning"
        else:
            score = 0.4
            status = "fail"
        
        return {
            "score": score,
            "status": status,
            "confidence_score": response.confidence_score,
            "message": f"Memory usage assessment"
        }
    
    def _calculate_overall_score(self, tests: Dict[str, Any]) -> float:
        """Calculate overall test score."""
        if not tests:
            return 0.0
        
        scores = [test["score"] for test in tests.values()]
        return sum(scores) / len(scores)
    
    def _log_to_langsmith(self, response: EmailResponse, test_results: Dict[str, Any]) -> None:
        """Log test results to LangSmith."""
        try:
            # Create a run in LangSmith
            run_data = {
                "name": "email_response_test",
                "inputs": {
                    "original_subject": response.original_message.subject,
                    "original_body": response.original_message.body,
                    "draft_response": response.draft_response
                },
                "outputs": {
                    "test_results": test_results,
                    "confidence_score": response.confidence_score,
                    "reasoning": response.reasoning
                },
                "project_name": self.project_name
            }
            
            # This would typically use LangSmith's tracing API
            # For now, we'll just print the data structure
            print(f"LangSmith logging data: {run_data}")
            
        except Exception as e:
            print(f"Warning: Could not log to LangSmith: {e}")
    
    def get_test_summary(self) -> Dict[str, Any]:
        """Get a summary of recent test results."""
        # In a real implementation, this would query LangSmith for recent runs
        return {
            "total_tests": 0,  # Would be populated from LangSmith
            "average_score": 0.0,
            "last_test": None,
            "message": "Test summary would be populated from LangSmith data"
        }
