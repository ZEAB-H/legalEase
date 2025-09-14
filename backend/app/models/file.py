from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class FileModel(BaseModel):
    """Model for legal document files."""
    id: Optional[str] = None
    owner_id: str
    filename: str
    s3_key: str
    status: str  # uploaded, processing, done, failed
    created_at: datetime
    processed_at: Optional[datetime] = None
    pages: Optional[int] = None

class FileCreateModel(BaseModel):
    """Model for creating a new file."""
    owner_id: str
    filename: str
    s3_key: str
