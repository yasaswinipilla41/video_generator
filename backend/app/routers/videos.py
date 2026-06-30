import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from .. import crud, models, schemas
from ..database import get_db
from ..auth import get_current_user
from ..services import audio_extractor, transcriber, summarizer, pdf_generator

router = APIRouter(
    prefix="/api/videos",
    tags=["videos"]
)

def process_video_pipeline(summary_id: int, youtube_url: str, title: str, db: Session):
    temp_files = []
    try:
        # 1. Download
        crud.update_summary_status(db, summary_id, models.SummaryStatus.downloading)
        audio_info = audio_extractor.download_audio(youtube_url, output_dir="./temp")
        temp_files.append(audio_info["file_path"])
        
        # 2. Transcribe
        crud.update_summary_status(db, summary_id, models.SummaryStatus.transcribing)
        transcript = transcriber.transcribe_audio(audio_info["file_path"])
        
        # 3. Summarize
        crud.update_summary_status(db, summary_id, models.SummaryStatus.summarizing)
        synopsis_result = summarizer.generate_synopsis(transcript)
        
        # 4. Generate PDF
        # We will save PDFs to a public static folder or an S3 bucket in a real app.
        # Here we'll save it to a local folder `backend/static/pdfs`
        os.makedirs("./static/pdfs", exist_ok=True)
        pdf_path = pdf_generator.generate_synopsis_pdf(
            title=title,
            summary=synopsis_result["summary"],
            key_takeaways=synopsis_result["key_takeaways"],
            keywords=synopsis_result["keywords"],
            output_dir="./static/pdfs"
        )
        pdf_url = f"/static/pdfs/{os.path.basename(pdf_path)}"
        
        # 5. Update DB
        crud.update_summary_results(
            db, 
            summary_id, 
            transcript=transcript,
            summary_text=synopsis_result["summary"],
            key_takeaways=synopsis_result["key_takeaways"],
            keywords=synopsis_result["keywords"],
            pdf_url=pdf_url
        )
        
    except Exception as e:
        crud.update_summary_status(db, summary_id, models.SummaryStatus.failed, error_message=str(e))
    finally:
        # Cleanup temp files
        for f in temp_files:
            if os.path.exists(f):
                os.remove(f)

@router.post("/process", response_model=schemas.SummaryResponse)
def process_video(
    video_req: schemas.VideoCreate, 
    background_tasks: BackgroundTasks, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    # Ensure user exists in our DB
    crud.get_or_create_user(db, user_id)
    
    url_str = str(video_req.youtube_url)
    
    try:
        # Quick extract to get video info without downloading
        import yt_dlp
        ydl_opts = {'quiet': True, 'no_warnings': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url_str, download=False)
            youtube_id = info.get('id')
            title = info.get('title')
            thumbnail = info.get('thumbnail')
            duration = info.get('duration')
            
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid YouTube URL or unable to fetch video info.")
        
    video = crud.get_video_by_youtube_id(db, youtube_id)
    if not video:
        video = crud.create_video(db, url_str, youtube_id, title, thumbnail, duration)
        
    summary = crud.create_summary(db, user_id=user_id, video_id=video.id)
    
    # Create temp dir if not exists
    os.makedirs("./temp", exist_ok=True)
    
    # Enqueue background task
    background_tasks.add_task(process_video_pipeline, summary.id, url_str, title, db)
    
    return summary
