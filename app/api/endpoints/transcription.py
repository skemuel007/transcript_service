from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from fastapi.responses import ORJSONResponse
from pydantic import BaseModel

from app.services.transcription_service import TranscriptionService
from app.domain.models import TranscriptionJob
from app.api.dependencies import get_transcription_service

router = APIRouter(prefix="/transcribe", tags=["Transcription"])

# We can define a model for our error responses for better documentation
class HTTPError(BaseModel):
    detail: str

# We define a response model to avoid leaking implementation details
class JobResponse(TranscriptionJob):
    pass

@router.post(
    "/",
    response_model=JobResponse,
    response_class=ORJSONResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Submit an audio file for transcription",
    description="Upload an audio file (e.g., mp3, m4a, wav). The transcription process will start in the background. The job ID is returned immediately, which can be used to check the status.",
    responses={
        400: {"model": HTTPError, "description": "Invalid file type submitted."}
    }
)
async def create_transcription_job(
    file: UploadFile = File(..., description="The audio file to be transcribed."),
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

    # --- MANUAL RESPONSE CREATION ---
    # 1. Convert the Pydantic model to a dictionary.
    #    This preserves the datetime objects.
    job_content = job.model_dump()

    # 2. Return an ORJSONResponse, passing the content directly.
    #    orjson will correctly serialize the dictionary with datetime objects.
    return ORJSONResponse(content=job_content, status_code=status.HTTP_202_ACCEPTED)

@router.get(
    "/{job_id}",
    response_model=JobResponse,
    response_class=ORJSONResponse,
    summary="Get job status and result",
    description="Retrieves the current status of a transcription job. If the job is completed, the transcribed text will be in the 'result' field.",
    responses={
        404: {"model": HTTPError, "description": "The job with the specified ID was not found."}
    }
)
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

    job_content = job.model_dump()
    return ORJSONResponse(content=job_content)
