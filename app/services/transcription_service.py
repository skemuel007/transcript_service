
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from fastapi import BackgroundTasks

from app.domain.models import JobStatus, TranscriptionJob

class AbstractJobRepository(ABC):
    @abstractmethod
    def get_by_id(self, job_id: str) -> TranscriptionJob | None:
        ...
    @abstractmethod
    def save(self, job: TranscriptionJob) -> None:
        ...

class AbstractFileStorage(ABC):
    @abstractmethod
    async def save(self, file_content: bytes, filename: str) -> str:
        ...

class AbstractTranscriber(ABC):
    @abstractmethod
    def run(self, audio_path: str) -> dict:
        ...

class TranscriptionService:
    def __init__(self,
                 repository: AbstractJobRepository,
                 storage: AbstractFileStorage,
                 transcriber: AbstractTranscriber,
                 background_tasks: BackgroundTasks):
        self.repository = repository
        self.storage = storage
        self.transcriber = transcriber
        self.background_tasks = background_tasks

    async def start_transcription(self, file_content: bytes, filename: str) -> TranscriptionJob:
        # 1. Create a new job
        job = TranscriptionJob(original_filename=filename)
        self.repository.save(job)

        # 2. Save the audio file to storage
        file_path = await self.storage.save(file_content, f"{job.id}_{filename}")
        job.file_path = file_path
        self.repository.save(job)

        # 3. Add the transcription process to run in the background
        self.background_tasks.add_task(self._process_transcription, job.id, file_path)
        return job

    def get_job(self, job_id: str) -> TranscriptionJob | None:
        return self.repository.get_by_id(job_id)

    def _process_transcription(self, job_id: str, file_path: str):
        # This method runs in the background
        job = self.repository.get_by_id(job_id)
        if not job:
            return  # Should not happen

        # Update status to PROCESSING
        job.status = JobStatus.PROCESSING
        job.updated_at = datetime.now(timezone.utc)
        self.repository.save(job)

        try:
            # Run the AI workflow
            result = self.transcriber.run(file_path)

            if result.get("error"):
                raise Exception(result["error"])

            # Update job with the result
            job.result = result.get("transcription")
            job.status = JobStatus.COMPLETED
        except Exception as e:
            job.status = JobStatus.FAILED
            job.error_message = str(e)
        finally:
            job.updated_at = datetime.now(timezone.utc)
            self.repository.save(job)
