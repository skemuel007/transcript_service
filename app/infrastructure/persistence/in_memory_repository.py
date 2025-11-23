from app.domain.models import TranscriptionJob

JOB_DB: dict[str, TranscriptionJob] = {}

class InMemoryJobRepository:
    def get_by_id(self, job_id: str) -> TranscriptionJob | None:
        job = JOB_DB.get(job_id)
        if job:
            # Return a copy to prevent external mutation of the stored object
            return job.model_copy(deep=True)
        return None

    def save(self, job: TranscriptionJob) -> None:
        # Save a copy to ensure the stored object is a consistent snapshot
        # and not a reference that can be mutated elsewhere.
        JOB_DB[job.id] = job.model_copy(deep=True)