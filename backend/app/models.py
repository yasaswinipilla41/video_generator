from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
import enum
from datetime import datetime
from .database import Base

class SummaryStatus(str, enum.Enum):
    pending = "pending"
    downloading = "downloading"
    transcribing = "transcribing"
    summarizing = "summarizing"
    completed = "completed"
    failed = "failed"

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True) # Clerk User ID
    email = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    summaries = relationship("Summary", back_populates="owner")

class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    youtube_url = Column(String, unique=True, index=True)
    youtube_id = Column(String, unique=True, index=True)
    title = Column(String)
    thumbnail_url = Column(String)
    duration = Column(Integer) # in seconds
    created_at = Column(DateTime, default=datetime.utcnow)

    summaries = relationship("Summary", back_populates="video")

class Summary(Base):
    __tablename__ = "summaries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"))
    video_id = Column(Integer, ForeignKey("videos.id"))
    status = Column(Enum(SummaryStatus), default=SummaryStatus.pending)
    
    transcript = Column(Text, nullable=True)
    summary_text = Column(Text, nullable=True)
    key_takeaways = Column(JSON, nullable=True) # List of strings
    keywords = Column(JSON, nullable=True) # List of strings
    pdf_url = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="summaries")
    video = relationship("Video", back_populates="summaries")
