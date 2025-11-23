from app.domain.models import TranscriptionJob

JOB_ID: dict[str, TranscriptionJob] = {}

class InMemoryJobRepository:
    '''In memory job repository'''

    def get_by_id(self, job_id: str) -> TranscriptionJob | None:
        '''Get job by id'''
        return JOB_ID.get(job_id)

    def delete(self, job_id: str) -> None:
        '''Delete job by id'''
        del JOB_ID[job_id]

    def save(self, job: TranscriptionJob) -> None:
        '''Save job'''
        JOB_ID[job.id] = job