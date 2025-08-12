from pydantic import BaseModel
from typing import List, Optional

class Prompt(BaseModel):
    type: str
    value: Optional[int] = None

class PromptTimestamp(BaseModel):
    prompt: Prompt
    start: float
    end: Optional[float]

class AnalysisPayload(BaseModel):
    audioBase64: str
    promptTimestamps: List[PromptTimestamp]
    topic: str
