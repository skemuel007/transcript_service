from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from app.services.transcription_service import TranscriptionService
from app.domain.models import TranscriptionJob
from app.api.dependencies import get_transcription_service

router = APIRouter(prefix="/transcribe", tags=["Transcription"])

# We define a response model to avoid leaking implementation details
class JobResponse(TranscriptionJob):
    pass

@router.post("/", response_model=JobResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_transcription_job(
    file: UploadFile = File(...),
    service: TranscriptionService = Depends(get_transcription_service)
):
    """
    Accepts an audio file and starts the transcription process.
    Returns the job details immediately.
    """
    if not file.content_type.startswith("audio/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Please upload an audio file."
        )

    contents = await file.read()
    job = await service.start_transcription(contents, file.filename)
    return job

@router.get("/{job_id}", response_model=JobResponse)
def get_transcription_status(
    job_id: str,
    service: TranscriptionService = Depends(get_transcription_service)
):
    """
    Retrieves the status and result of a transcription job.
    """
    job = service.get_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found."
        )
    return job
