from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class StepContent(BaseModel):
    subject: Optional[str] = None
    body: str
    cta_type: Optional[str] = None
    comment_tone: Optional[str] = None  # for AI comments

class CampaignStep(BaseModel):
    step_number: int
    step_type: str  # 'ENRICH_PROFILE', 'SEND_CONNECTION_REQUEST', 'SEND_MESSAGE', 'SEND_INMAIL', 'SEND_EMAIL', 'POST_AI_COMMENT', 'PERFORM_ACTION'
    wait_time_string: Optional[str] = None  # e.g., '2d wait', '0d 1h wait'
    action_details: Optional[List[str]] = None  # e.g. ['View profile page', 'Follow profile']
    content: Optional[StepContent] = None
    condition_logic: Optional[Dict[str, Any]] = None  # for branching logic

class Campaign(BaseModel):
    id: Optional[str] = None
    name: str
    type: str  # 'Simple' | 'Smart'
    goal: str
    industry: Optional[str] = None
    target_audience: Optional[str] = None
    acceptance_rate: Optional[float] = None
    reply_rate: Optional[float] = None
    open_rate: Optional[float] = None
    click_rate: Optional[float] = None
    success_score: float = 0.0
    steps: List[CampaignStep] = Field(default_factory=list)

    def calculate_success_score(self) -> float:
        """
        Calculates a composite success score based on metrics.
        Weighting: Reply Rate (50%), Acceptance Rate (20%), Open Rate (20%), Click Rate (10%)
        """
        r_rate = self.reply_rate if self.reply_rate is not None else 0.0
        a_rate = self.acceptance_rate if self.acceptance_rate is not None else 0.0
        o_rate = self.open_rate if self.open_rate is not None else 0.0
        c_rate = self.click_rate if self.click_rate is not None else 0.0
        
        # Calculate composite score out of 100
        score = (r_rate * 0.50) + (a_rate * 0.20) + (o_rate * 0.20) + (c_rate * 0.10)
        self.success_score = round(score, 2)
        return self.success_score
