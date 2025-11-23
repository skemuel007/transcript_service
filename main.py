from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

from app.api.endpoints import transcription

app = FastAPI(
    title="Audio Transcription Service",
    default_response_class=ORJSONResponse,
    description="""
A clean architecture API to transcribe audio files using AI. 🚀

**Features:**
*   Upload audio files (mp3, wav, etc.).
*   Start asynchronous transcription jobs.
*   Check the status and retrieve the results of a job.
    """,
    version="1.0.0",
    contact={
        "name": "API Support",
        "url": "http://example.com/contact",
        "email": "support@example.com",
    },
    license_info={
        "name": "Apache 2.0",
        "url": "https://www.apache.org/licenses/LICENSE-2.0.html",
    }
)
app.include_router(transcription.router)

@app.get("/", tags=["Health Check"])
def read_root():
    """A simple health check endpoint."""
    return {"status": "ok"}
