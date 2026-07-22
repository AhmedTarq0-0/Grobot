from pydantic import BaseModel
from typing import List, Optional

class Activity(BaseModel):
    action_type: str  # e.g., 'view_profile', 'follow', 'like_posts'
    description: str
    target_platform: str = "LinkedIn"
    details: Optional[List[str]] = None
