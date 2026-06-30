from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime
from .models import SummaryStatus

class VideoCreate(BaseModel):
    youtube_url: HttpUrl

class VideoResponse(BaseModel):
    id: int
    youtube_url: str
    youtube_id: str
    title: str
    thumbnail_url: str
    duration: int
    created_at: datetime

    class Config:
        from_attributes = True

class SummaryResponse(BaseModel):
    id: int
    video_id: int
    status: SummaryStatus
    transcript: Optional[str] = None
    summary_text: Optional[str] = None
    key_takeaways: Optional[List[str]] = None
    keywords: Optional[List[str]] = None
    pdf_url: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
