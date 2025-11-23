from fastapi import FastAPI
from app.api.endpoints import transcription

app = FastAPI(
    title="Audio Transcription Service",
    description="An API to transcribe audio files using LangChain and LangGraph.",
    version="1.0.0",
)
app.include_router(transcription.router)

@app.get("/", tags=["Health Check"])
def read_root():
    return {"status": "ok"}
