from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from . import models, database
from .routers import videos, summaries
import os

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="AI Video Synopsis Generator API")

# Mount static files for PDFs
os.makedirs("./static/pdfs", exist_ok=True)
app.mount("/static", StaticFiles(directory="./static"), name="static")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, replace with frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(videos.router)
app.include_router(summaries.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to AI Video Synopsis Generator API"}
