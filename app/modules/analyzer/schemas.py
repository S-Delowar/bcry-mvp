from pydantic import BaseModel, Field
from datetime import datetime

class AnalyzeResponse(BaseModel):
    reason: str = Field(..., description="The classified reason for the cry (Hunger, Pain, Sleepiness, Colic, Discomfort).")
    confidence: float = Field(..., description="Model confidence score between 0.0 and 1.0.")
    recommendation: str = Field(..., description="Actionable recommendation for the parent.")

class CryLogResponse(AnalyzeResponse):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True
