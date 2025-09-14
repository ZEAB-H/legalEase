from pydantic import BaseModel
from typing import Optional, Dict

class RuleModel(BaseModel):
    """Model for compliance rules."""
    id: Optional[str] = None
    name: str
    description: str
    conditions: Dict
    severity: str  # high, medium, low
    created_by: str
