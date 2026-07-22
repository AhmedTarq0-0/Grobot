import os
import re
import json
from typing import List, Dict, Any, Tuple
from google import genai
from pydantic import BaseModel

class EvaluationResult(BaseModel):
    passed: bool
    errors: List[str]

class EvaluatorAgent:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.prompt_path = os.path.join(self.base_dir, "prompts", "evaluator.txt")
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.client = None
        
        if self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"Warning: Failed to init GenAI client in Evaluator: {e}")

        self.allowed_actions = {
            'ENRICH_PROFILE',
            'SEND_CONNECTION_REQUEST',
            'SEND_MESSAGE',
            'SEND_INMAIL',
            'SEND_EMAIL',
            'POST_AI_COMMENT',
            'PERFORM_ACTION'
        }
        self.allowed_tags = {'{first_name}', '{company_name}', '{location}'}

    def run(self, campaign: Dict[str, Any]) -> Dict[str, Any]:
        print("[Quality Evaluator Agent] Reviewing generated campaign copy and sequence...")
        
        errors = []
        
        # 1. Run Local Code Checks (Deterministic assertions)
        local_errors = self._run_local_checks(campaign)
        errors.extend(local_errors)

        # 2. Run LLM Checks (if API key is available)
        if self.client:
            try:
                # Load prompt template
                with open(self.prompt_path, 'r', encoding='utf-8') as f:
                    prompt_template = f.read()
                    
                prompt = prompt_template.format(
                    generated_campaign=json.dumps(campaign, indent=2)
                )
                
                response = self.client.models.generate_content(
                    model='gemini-flash-latest',
                    contents=prompt,
                    config=genai.types.GenerateContentConfig(
                        response_mime_type="application/json",
                    ),
                )
                
                llm_res = json.loads(response.text)
                errors.extend(llm_res.get("errors", []))
                
            except Exception as e:
                print(f"[Quality Evaluator Agent] Gemini validation skipped/failed: {e}")

        # Remove duplicate error messages and clean
        unique_errors = list(set(errors))
        
        return {
            "passed": len(unique_errors) == 0,
            "errors": unique_errors
        }

    def _run_local_checks(self, campaign: Dict[str, Any]) -> List[str]:
        errors = []
        steps = campaign.get("steps", [])
        
        if not steps:
            errors.append("Campaign must contain at least one step.")
            return errors

        for idx, step in enumerate(steps):
            step_num = step.get("step_number")
            step_type = step.get("step_type")
            wait_time = step.get("wait_time_string")
            content = step.get("content")

            # Check step types
            if step_type not in self.allowed_actions:
                errors.append(f"Step {step_num}: Invalid step_type '{step_type}'. Must be one of {self.allowed_actions}.")

            # Validate connection request character length
            if step_type == "SEND_CONNECTION_REQUEST" and content:
                body = content.get("body", "")
                if len(body) > 200:
                    errors.append(f"Step {step_num} (SEND_CONNECTION_REQUEST) exceeds character limit. Current: {len(body)} chars, Max: 200 chars.")

            # Validate text variables / merge tags
            if content and content.get("body"):
                body = content.get("body", "")
                # Find all {tags}
                tags_found = re.findall(r'\{[a-zA-Z_0-9\s\\]+?\}', body)
                for tag in tags_found:
                    # Clean escaped underscores if any
                    clean_tag = tag.replace('\\_', '_')
                    if clean_tag not in self.allowed_tags:
                        errors.append(f"Step {step_num}: Forbidden merge tag '{tag}' detected. Only {self.allowed_tags} are allowed.")

            # Validate placeholders (e.g. "[Insert Product Name]" or "XYZ")
            if content and content.get("body"):
                body = content.get("body", "")
                placeholders = ["[insert", "[your", "xyz company", "insert_name", "your_product", "{{"]
                for p in placeholders:
                    if p in body.lower():
                        errors.append(f"Step {step_num}: Unresolved placeholder tag matching '{p}' found in body.")

            # Validate wait times
            if not wait_time:
                errors.append(f"Step {step_num}: Missing wait_time_string.")
            elif not any(unit in wait_time for unit in ["d wait", "h wait", "wait", "m wait"]):
                errors.append(f"Step {step_num}: Invalid wait_time_string format '{wait_time}'. Must include units (e.g. '2d wait').")

        return errors

if __name__ == "__main__":
    evaluator = EvaluatorAgent()
    # Test valid
    test_camp = {
        "steps": [
            {
                "step_number": 1,
                "step_type": "SEND_CONNECTION_REQUEST",
                "wait_time_string": "0d wait",
                "content": {"body": "Hi {first_name}, let's connect."}
            }
        ]
    }
    print(evaluator.run(test_camp))
