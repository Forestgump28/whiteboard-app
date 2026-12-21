from pydantic import BaseModel
from datetime import datetime

class SessionIn(BaseModel):
    child_id: str
    subject: str
    verdict: str
    explanation: str | None = None
    parent_note: str | None = None
    escalated: bool = False

class SessionOut(SessionIn):
    id: int
    image_path: str | None = None       # ← NEW
    created_at: datetime

    class Config:
        from_attributes = True