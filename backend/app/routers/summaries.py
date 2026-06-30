from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas
from ..database import get_db
from ..auth import get_current_user

router = APIRouter(
    prefix="/api/summaries",
    tags=["summaries"]
)

@router.get("/", response_model=List[schemas.SummaryResponse])
def read_summaries(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    summaries = crud.get_summaries_by_user(db, user_id=user_id, skip=skip, limit=limit)
    return summaries

@router.get("/{summary_id}", response_model=schemas.SummaryResponse)
def read_summary(
    summary_id: int, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    summary = crud.get_summary(db, summary_id=summary_id)
    if summary is None:
        raise HTTPException(status_code=404, detail="Summary not found")
    if summary.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to view this summary")
    return summary
