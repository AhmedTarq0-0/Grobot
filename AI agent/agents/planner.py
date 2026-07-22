import os
import json
from typing import List, Dict, Any, Optional
from google import genai
from pydantic import BaseModel, Field

class StepSkeleton(BaseModel):
    step_number: int
    step_type: str
    wait_time_string: str
    action_details: Optional[List[str]] = Field(default_factory=list)
    condition_logic: Optional[Dict[str, Any]] = None

class CampaignSkeleton(BaseModel):
    steps: List[StepSkeleton]

class PlannerAgent:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.prompt_path = os.path.join(self.base_dir, "prompts", "planner.txt")
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.client = None
        
        if self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"Warning: Failed to init GenAI client in Planner: {e}")

    def run(self, campaign_type: str, goal: str, target_audience: str, industry: str, offer: str, tone: str, notes: str, retrieved_examples: List[Dict[str, Any]]) -> Dict[str, Any]:
        print(f"[Planner Agent] Planning structural steps for {campaign_type} campaign...")
        
        # Load prompt template
        with open(self.prompt_path, 'r', encoding='utf-8') as f:
            prompt_template = f.read()

        # Format examples sequences for LLM context
        examples_str = ""
        for idx, camp in enumerate(retrieved_examples):
            examples_str += f"### Example {idx+1}: {camp.get('name')} (Success Score: {camp.get('success_score')})\n"
            examples_str += f"Type: {camp.get('type')}\n"
            for step in camp.get("steps", []):
                action = step.get("step_type")
                wait = step.get("wait_time_string", "0d wait")
                details = f" ({', '.join(step.get('action_details', []))})" if step.get("action_details") else ""
                examples_str += f"- Step {step.get('step_number')}: {action}{details} [{wait}]\n"
            examples_str += "\n"

        prompt = prompt_template.format(
            campaign_type=campaign_type,
            goal=goal,
            target_audience=target_audience,
            industry=industry,
            offer=offer,
            tone=tone,
            notes=notes,
            examples_sequence=examples_str or "No historical examples found."
        )

        if self.client:
            try:
                response = self.client.models.generate_content(
                    model='gemini-flash-latest',
                    contents=prompt,
                    config=genai.types.GenerateContentConfig(
                        response_mime_type="application/json",
                    ),
                )
                return json.loads(response.text)
            except Exception as e:
                print(f"[Planner Agent] Gemini API failed: {e}. Falling back to default campaign structure.")
                
        # Heuristic fallback structure if API key is not present or failed
        return self._generate_fallback_plan(campaign_type)

    def _generate_fallback_plan(self, campaign_type: str) -> Dict[str, Any]:
        """Generates standard sequence skeletons for offline mode."""
        if campaign_type.lower() == "smart":
            return {
                "steps": [
                    {
                        "step_number": 1,
                        "step_type": "ENRICH_PROFILE",
                        "wait_time_string": "0d wait",
                        "action_details": [],
                        "condition_logic": None
                    },
                    {
                        "step_number": 2,
                        "step_type": "SEND_CONNECTION_REQUEST",
                        "wait_time_string": "0d 1h wait",
                        "action_details": [],
                        "condition_logic": None
                    },
                    {
                        "step_number": 3,
                        "step_type": "PERFORM_ACTION",
                        "wait_time_string": "0d 2h wait",
                        "action_details": ["View profile page", "Follow profile"],
                        "condition_logic": None
                    },
                    {
                        "step_number": 4,
                        "step_type": "SEND_MESSAGE",
                        "wait_time_string": "2d wait",
                        "action_details": [],
                        "condition_logic": {"on": "connect", "if_true": "step_5", "if_false": "step_6"}
                    },
                    {
                        "step_number": 5,
                        "step_type": "SEND_MESSAGE",
                        "wait_time_string": "3d wait",
                        "action_details": [],
                        "condition_logic": None
                    },
                    {
                        "step_number": 6,
                        "step_type": "SEND_EMAIL",
                        "wait_time_string": "4d wait",
                        "action_details": [],
                        "condition_logic": None
                    }
                ]
            }
        else: # Simple linear campaign
            return {
                "steps": [
                    {
                        "step_number": 1,
                        "step_type": "SEND_CONNECTION_REQUEST",
                        "wait_time_string": "0d wait",
                        "action_details": [],
                        "condition_logic": None
                    },
                    {
                        "step_number": 2,
                        "step_type": "PERFORM_ACTION",
                        "wait_time_string": "0d 1h wait",
                        "action_details": ["View profile page"],
                        "condition_logic": None
                    },
                    {
                        "step_number": 3,
                        "step_type": "SEND_MESSAGE",
                        "wait_time_string": "2d wait",
                        "action_details": [],
                        "condition_logic": None
                    },
                    {
                        "step_number": 4,
                        "step_type": "SEND_MESSAGE",
                        "wait_time_string": "4d wait",
                        "action_details": [],
                        "condition_logic": None
                    }
                ]
            }

if __name__ == "__main__":
    planner = PlannerAgent()
    plan = planner.run("Simple", "Book calls", "CFOs", "Fintech", "Free Audit", "Professional", "", [])
    print(json.dumps(plan, indent=2))
