import os
import json
from typing import List, Dict, Any, Optional
from google import genai
from pydantic import BaseModel, Field

class StepContentDetail(BaseModel):
    subject: Optional[str] = None
    body: str
    cta_type: Optional[str] = None
    comment_tone: Optional[str] = None

class GeneratedStep(BaseModel):
    step_number: int
    step_type: str
    wait_time_string: str
    action_details: Optional[List[str]] = Field(default_factory=list)
    condition_logic: Optional[Dict[str, Any]] = None
    content: Optional[StepContentDetail] = None

class GeneratedCampaign(BaseModel):
    steps: List[GeneratedStep]

class GeneratorAgent:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.prompt_path = os.path.join(self.base_dir, "prompts", "generator.txt")
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.client = None
        
        if self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"Warning: Failed to init GenAI client in Generator: {e}")

    def run(self, goal: str, target_audience: str, offer: str, tone: str, notes: str, planned_skeleton: Dict[str, Any], analysis_guidelines: str) -> Dict[str, Any]:
        print("[Campaign Generator Agent] Writing campaign copywriting templates...")
        
        # Load prompt template
        with open(self.prompt_path, 'r', encoding='utf-8') as f:
            prompt_template = f.read()

        prompt = prompt_template.format(
            goal=goal,
            target_audience=target_audience,
            offer=offer,
            tone=tone,
            notes=notes,
            planned_skeleton=json.dumps(planned_skeleton, indent=2),
            analysis_guidelines=analysis_guidelines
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
                print(f"[Campaign Generator Agent] Gemini API failed: {e}. Falling back to default copywriting templates.")

        # Fallback generator logic (offline/no key)
        return self._generate_fallback_copy(planned_skeleton, goal, target_audience, offer, tone)

    def _generate_fallback_copy(self, planned_skeleton: Dict[str, Any], goal: str, target_audience: str, offer: str, tone: str) -> Dict[str, Any]:
        """Generates standard outreach texts matching the skeleton when offline."""
        campaign_steps = []
        for step in planned_skeleton.get("steps", []):
            step_num = step.get("step_number")
            step_type = step.get("step_type")
            wait_time = step.get("wait_time_string")
            action_details = step.get("action_details", [])
            condition = step.get("condition_logic")
            
            content = None
            if step_type == "SEND_CONNECTION_REQUEST":
                content = {
                    "subject": None,
                    "body": f"Hi {{first_name}}, noticed your profile in the {target_audience} space. I thought it would make sense to connect here. Let's connect!",
                    "cta_type": "Connection Request",
                    "comment_tone": None
                }
            elif step_type == "SEND_MESSAGE" and step_num == 3:
                content = {
                    "subject": "Quick question",
                    "body": f"Thanks for connecting {{first_name}}! I'm curious if your team is currently focused on ways to achieve {goal}. We are helping companies with our offer: {offer}. Open to sharing ideas? [CALENDAR_LINK]",
                    "cta_type": "Calendar Link",
                    "comment_tone": None
                }
            elif step_type == "SEND_MESSAGE" and step_num > 3:
                content = {
                    "subject": "Following up",
                    "body": f"Hey {{first_name}}, just following up on my previous message. We have noticed that many {target_audience} leaders struggle with pipeline visibility, and our {offer} helps resolve this directly. Would you be open to a quick 10-minute chat?",
                    "cta_type": "Open-ended Question / Reply Request",
                    "comment_tone": None
                }
            elif step_type == "SEND_EMAIL":
                content = {
                    "subject": f"Achieving {goal} for {{company_name}}",
                    "body": f"Hi {{first_name}},\n\nI wanted to reach out regarding our {offer} designed to help {target_audience} teams achieve {goal}.\n\nSpecifically, we assist teams in:\n- Reducing manual tasks\n- Increasing response rates\n\nWould it make sense to connect for a quick 10-minute call next Tuesday? You can check my availability here: [CALENDAR_LINK]\n\nBest,\nSales Team",
                    "cta_type": "Calendar Link",
                    "comment_tone": None
                }
            elif step_type == "POST_AI_COMMENT":
                content = {
                    "subject": None,
                    "body": "",
                    "cta_type": None,
                    "comment_tone": "Positive"
                }
                
            campaign_steps.append({
                "step_number": step_num,
                "step_type": step_type,
                "wait_time_string": wait_time,
                "action_details": action_details,
                "condition_logic": condition,
                "content": content
            })
            
        return {"steps": campaign_steps}

if __name__ == "__main__":
    gen = GeneratorAgent()
    res = gen.run("Book calls", "CFOs", "Free audit", "Professional", "", {"steps": [{"step_number": 1, "step_type": "SEND_CONNECTION_REQUEST", "wait_time_string": "0d wait"}]}, "Write guidelines here.")
    print(json.dumps(res, indent=2))
