from pydantic import BaseModel
from typing import Optional, List

class SuggestionModel(BaseModel):
    """Model for clause suggestions."""
    model: str
    text: str

class AnnotationModel(BaseModel):
    """Model for user annotations."""
    user_id: str
    action: str  # accepted, rejected, edited
    comment: Optional[str] = None

class ClauseModel(BaseModel):
    """Model for contract clauses."""
    id: Optional[str] = None
    file_id: str
    text: str
    start_offset: int
    end_offset: int
    clause_type: str
    risk_score: float
    suggestions: Optional[List[SuggestionModel]] = None
    annotations: Optional[List[AnnotationModel]] = None
