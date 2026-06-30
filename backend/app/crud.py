from sqlalchemy.orm import Session
from . import models, schemas
from typing import Optional, List

def get_user(db: Session, user_id: str):
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_user(db: Session, user_id: str, email: str = None):
    db_user = models.User(id=user_id, email=email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_or_create_user(db: Session, user_id: str):
    user = get_user(db, user_id)
    if not user:
        user = create_user(db, user_id)
    return user

def get_video_by_youtube_id(db: Session, youtube_id: str):
    return db.query(models.Video).filter(models.Video.youtube_id == youtube_id).first()

def create_video(db: Session, youtube_url: str, youtube_id: str, title: str, thumbnail_url: str, duration: int):
    db_video = models.Video(
        youtube_url=youtube_url,
        youtube_id=youtube_id,
        title=title,
        thumbnail_url=thumbnail_url,
        duration=duration
    )
    db.add(db_video)
    db.commit()
    db.refresh(db_video)
    return db_video

def create_summary(db: Session, user_id: str, video_id: int):
    db_summary = models.Summary(user_id=user_id, video_id=video_id, status=models.SummaryStatus.pending)
    db.add(db_summary)
    db.commit()
    db.refresh(db_summary)
    return db_summary

def update_summary_status(db: Session, summary_id: int, status: models.SummaryStatus, error_message: str = None):
    db_summary = db.query(models.Summary).filter(models.Summary.id == summary_id).first()
    if db_summary:
        db_summary.status = status
        if error_message:
            db_summary.error_message = error_message
        db.commit()
        db.refresh(db_summary)
    return db_summary

def update_summary_results(
    db: Session, 
    summary_id: int, 
    transcript: str, 
    summary_text: str, 
    key_takeaways: list, 
    keywords: list,
    pdf_url: str
):
    db_summary = db.query(models.Summary).filter(models.Summary.id == summary_id).first()
    if db_summary:
        db_summary.transcript = transcript
        db_summary.summary_text = summary_text
        db_summary.key_takeaways = key_takeaways
        db_summary.keywords = keywords
        db_summary.pdf_url = pdf_url
        db_summary.status = models.SummaryStatus.completed
        db.commit()
        db.refresh(db_summary)
    return db_summary

def get_summaries_by_user(db: Session, user_id: str, skip: int = 0, limit: int = 100):
    return db.query(models.Summary).filter(models.Summary.user_id == user_id).order_by(models.Summary.created_at.desc()).offset(skip).limit(limit).all()

def get_summary(db: Session, summary_id: int):
    return db.query(models.Summary).filter(models.Summary.id == summary_id).first()
