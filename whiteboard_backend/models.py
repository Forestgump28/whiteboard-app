from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from datetime import datetime
from database import Base

class SessionRecord(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    child_id = Column(String(64), index=True, nullable=False)
    subject = Column(String(16), nullable=False)
    verdict = Column(String(16), nullable=False)
    explanation = Column(Text, nullable=True)
    parent_note = Column(Text, nullable=True)
    image_path = Column(String(255), nullable=True)     # ← NEW
    escalated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)