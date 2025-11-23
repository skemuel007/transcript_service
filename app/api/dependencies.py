from fastapi import BackgroundTasks, Depends

from app.infrastructure.persistence.in_memory_repository import InMemoryJobRepository
from app.infrastructure.storage.local_file_storage import LocalFileStorage
from app.infrastructure.ai.langgraph_transcriber import LangGraphTranscriber
from app.services.transcription_service import (
TranscriptionService,
AbstractJobRepository,
AbstractFileStorage,
AbstractTranscriber
)


job_repository = InMemoryJobRepository()
file_storage = LocalFileStorage()
transcriber = LangGraphTranscriber()

# Dependence provider functions
def get_job_repository() -> AbstractJobRepository:
    return job_repository

def get_file_storage() -> AbstractFileStorage:
    return file_storage

def get_transcriber() -> AbstractTranscriber:
    return transcriber

def get_transcription_service(
        repo: AbstractJobRepository = Depends(get_job_repository),
        storage: AbstractFileStorage = Depends(get_file_storage),
        transcriber: AbstractTranscriber = Depends(get_transcriber),
        background_tasks: BackgroundTasks = BackgroundTasks
) -> TranscriptionService:
    return TranscriptionService(
        repository= repo,
        storage= storage,
        transcriber= transcriber,
        background_tasks= background_tasks)
