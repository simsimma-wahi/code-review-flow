"""Main Flow definition for PR Code Review."""

import os
import json
from typing import Literal
from crewai import Flow, LLM
from crewai.flow import start, listen, router, or_
from pydantic import BaseModel

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # dotenv is optional, continue without it
    pass

from code_review_flow.crews.code_review_crew.crew import CodeReviewCrew


# Define the state for the Flow
class ReviewState(BaseModel):
    """State for the PR Code Review Flow."""
    pr_file_path: str = "pr_file.diff"
    pr_content: str = ""
    errors: list[str] = []
    review_result: dict = {}
    crew_needed: bool = False
    tokens_used: dict = {}
    final_answer: str = ""


# Initialize LLM
llm = LLM(
    model="gpt-4o-mini",
    temperature=0.7
)


class PRCodeReviewFlow(Flow):
    """Flow for PR Code Review with intelligent routing."""
    
    def __init__(self, **kwargs):
        # Initialize state as dict for CrewAI 1.3.0
        initial_state = {
            "pr_file_path": "pr_file.diff",
            "pr_content": "",
            "errors": [],
            "review_result": {},
            "crew_needed": False,
            "tokens_used": {},
            "final_answer": ""
        }
        super().__init__(
            **kwargs,
            state=initial_state
        )
    
    @start()
    def read_pr_file(self) -> None:
        """Read the PR file and load its contents."""
        # Ensure state is initialized
        if 'pr_file_path' not in self.state:
            self.state['pr_file_path'] = 'pr_file.diff'
        if 'pr_content' not in self.state:
            self.state['pr_content'] = ''
        if 'errors' not in self.state:
            self.state['errors'] = []
        if 'final_answer' not in self.state:
            self.state['final_answer'] = ''
        
        try:
            # Read the PR file
            pr_path = self.state.get('pr_file_path', 'pr_file.diff')
            if os.path.exists(pr_path):
                with open(pr_path, 'r', encoding='utf-8') as f:
                    self.state['pr_content'] = f.read()
            else:
                error_msg = f"PR file not found: {pr_path}"
                self.state['errors'].append(error_msg)
                self.state['final_answer'] = f"Error: {error_msg}"
        except Exception as e:
            error_msg = f"Error reading PR file: {str(e)}"
            self.state['errors'].append(error_msg)
            self.state['final_answer'] = f"Error: {error_msg}"
    
    @router("read_pr_file")
    def analyze_changes(self) -> Literal["SIMPLE", "COMPLEX", "ERROR"]:
        """Analyze the changes and route to appropriate review path."""
        # Check if there was an error reading the file
        if self.state.get('errors'):
            self.state['final_answer'] = f"Error: {self.state['errors'][0]}"
            return "ERROR"
        
        # If no content was read, return ERROR
        if not self.state.get('pr_content'):
            error_msg = "No PR content available"
            if 'errors' not in self.state:
                self.state['errors'] = []
            self.state['errors'].append(error_msg)
            self.state['final_answer'] = f"Error: {error_msg}"
            return "ERROR"
        
        # Use LLM to determine if changes are simple or complex
        pr_content = self.state.get('pr_content', '')[:2000]
        prompt = f"""Analyze the following code changes from a pull request and determine if they require a full code review or can be handled with a simple review.

Consider:
- Simple changes: typo fixes, formatting, minor refactoring, small bug fixes
- Complex changes: new features, architectural changes, security-sensitive code, large refactorings

PR Changes:
{pr_content}

Respond with only one word: "SIMPLE" or "COMPLEX"
"""
        
        try:
            response = llm.call(prompt)
            decision = (response.content if hasattr(response, 'content') else str(response)).strip().upper()
            
            if "SIMPLE" in decision:
                self.state['crew_needed'] = False
                result = "SIMPLE"
            elif "COMPLEX" in decision:
                self.state['crew_needed'] = True
                result = "COMPLEX"
            else:
                self.state['crew_needed'] = True
                result = "COMPLEX"
            
            # Store result for listeners
            self._last_router_result = result
            return result
        except Exception as e:
            error_msg = f"Error analyzing changes: {str(e)}"
            if 'errors' not in self.state:
                self.state['errors'] = []
            self.state['errors'].append(error_msg)
            self.state['final_answer'] = f"Error: {error_msg}"
            return "ERROR"
    
    @listen("analyze_changes")
    def simple_review(self) -> None:
        """Perform a simple review using LLM."""
        if hasattr(self, '_last_router_result') and self._last_router_result != "SIMPLE":
            return
        prompt = f"""Review the following code changes from a pull request. Provide a concise review focusing on:
- Code quality and correctness
- Potential issues or bugs
- Best practices

PR Changes:
{self.state.get('pr_content', '')}

Provide your review as a JSON object with the following structure:
{{
    "confidence": <integer between 0 and 100>,
    "findings": "<summary of key findings>",
    "recommendations": "<additional recommendations or observations>"
}}
"""
        
        try:
            response = llm.call(prompt)
            content = (response.content if hasattr(response, 'content') else str(response)).strip()
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            self.state['review_result'] = json.loads(content)
        except Exception as e:
            error_msg = f"Error in simple review: {str(e)}"
            if 'errors' not in self.state:
                self.state['errors'] = []
            self.state['errors'].append(error_msg)
            self.state['review_result'] = {
                "confidence": 0,
                "findings": f"Error during review: {error_msg}",
                "recommendations": "Please review manually."
            }
    
    @listen("analyze_changes")
    def full_crew_review(self) -> None:
        """Perform a full crew review."""
        if hasattr(self, '_last_router_result') and self._last_router_result != "COMPLEX":
            return
        try:
            # Instantiate and run the crew
            code_review_crew = CodeReviewCrew().crew()
            result = code_review_crew.kickoff(
                inputs={"pr_content": self.state.get('pr_content', '')}
            )
            
            # Extract the result
            if hasattr(result, 'raw'):
                self.state['review_result'] = result.raw
            elif isinstance(result, dict):
                self.state['review_result'] = result
            else:
                # Try to convert to dict
                self.state['review_result'] = {"result": str(result)}
        except Exception as e:
            error_msg = f"Error running crew review: {str(e)}"
            if 'errors' not in self.state:
                self.state['errors'] = []
            self.state['errors'].append(error_msg)
            self.state['final_answer'] = f"Error: {error_msg}"
            self.state['review_result'] = {
                "confidence": 0,
                "findings": f"Error during crew review: {error_msg}",
                "recommendations": "Please review manually."
            }
    
    @listen("simple_review")
    def make_final_decision_simple(self) -> None:
        """Make the final decision based on simple review."""
        self._make_final_decision()
    
    @listen("full_crew_review")
    def make_final_decision_crew(self) -> None:
        """Make the final decision based on crew review."""
        self._make_final_decision()
    
    def _make_final_decision(self) -> None:
        """Make the final decision based on the review."""
        prompt = f"""Based on the following code review results, provide a final decision and recommendation.

Review Results:
{json.dumps(self.state.get('review_result', {}), indent=2)}

Provide a clear, actionable final decision that includes:
- Whether the PR should be approved, needs changes, or should be rejected
- Key concerns that must be addressed
- Overall assessment

Keep the response concise and professional.
"""
        
        try:
            response = llm.call(prompt)
            self.state['final_answer'] = (response.content if hasattr(response, 'content') else str(response)).strip()
        except Exception as e:
            error_msg = f"Error making final decision: {str(e)}"
            if 'errors' not in self.state:
                self.state['errors'] = []
            self.state['errors'].append(error_msg)
            self.state['final_answer'] = f"Error: {error_msg}"
    
    @listen("make_final_decision_simple")
    def print_result_simple(self) -> None:
        self._print_result()
    
    @listen("make_final_decision_crew")
    def print_result_crew(self) -> None:
        self._print_result()
    
    @listen("analyze_changes")
    def print_result_error(self) -> None:
        """Print result if there was an error."""
        if hasattr(self, '_last_router_result') and self._last_router_result == "ERROR":
            self._print_result()
        elif self.state.get('errors'):
            self._print_result()
    
    def _print_result(self) -> None:
        """Print the final result."""
        print("\n" + "="*80)
        print("PR CODE REVIEW RESULT")
        print("="*80)
        print(f"\n{self.state.get('final_answer', 'No result')}\n")
        print("="*80)
        
        if self.state.get('review_result'):
            print("\nReview Details:")
            print(json.dumps(self.state.get('review_result', {}), indent=2))
        
        if self.state.get('errors'):
            print("\nErrors encountered:")
            for error in self.state.get('errors', []):
                print(f"  - {error}")


def plot():
    """Plot the flow graph."""
    print("Plotting the Flow")
    flow = PRCodeReviewFlow()
    flow.plot()


def kickoff():
    """Kickoff the flow."""
    print("Running the Flow")
    
    pr_code_review_flow = PRCodeReviewFlow()
    result = pr_code_review_flow.kickoff(inputs={"id": "my_code_review_flow"})
    
    return result
