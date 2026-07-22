from pydantic import BaseModel
from typing import Optional

class Message(BaseModel):
    subject: Optional[str] = None
    body: str
    recipient_type: Optional[str] = None  # e.g., 'LinkedIn Connection', 'Email'
    character_count: int

    @classmethod
    def create(cls, body: str, subject: Optional[str] = None, recipient_type: Optional[str] = None):
        return cls(
            subject=subject,
            body=body,
            recipient_type=recipient_type,
            character_count=len(body)
        )
