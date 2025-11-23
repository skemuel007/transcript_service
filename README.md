# Audio Transcription Service

FastAPI-based service that accepts audio uploads, stores them locally, and runs an asynchronous transcription workflow powered by LangChain/LangGraph and OpenAI Whisper. Jobs are tracked in-memory making it easy to prototype the flow without provisioning persistent infrastructure.

## Features
- `POST /transcribe/` accepts audio files and schedules background processing.
- `GET /transcribe/{job_id}` lets clients poll job status/results.
- Local file storage keeps uploaded audio under `./uploads`.
- LangGraph workflow wraps the Whisper transcription call for easier future expansion.

## Requirements
- Python 3.12+
- OpenAI API key with access to the Whisper `whisper-1` model.

## Setup
1. Create and activate a virtual environment, then install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Create a `.env` file in the project root and add your key:
   ```
   OPENAI_API_KEY=sk-...
   ```

## Run the API
```bash
uvicorn main:app --reload
```
The API will be available at `http://127.0.0.1:8000`.

## Usage
### Start a transcription job
```bash
curl -X POST http://127.0.0.1:8000/transcribe/ \
  -F "file=@/path/to/audio.wav" \
  -H "accept: application/json"
```
_Response_
```json
{
  "id": "f3210c5d-7b8c-49e6-85d0-0a4b0d5ab69c",
  "original_file_name": "audio.wav",
  "status": "PENDING",
  "file_path": null,
  "result": null,
  "error_message": null,
  "created_at": "...",
  "updated_at": "..."
}
```

### Check job status
```bash
curl http://127.0.0.1:8000/transcribe/f3210c5d-7b8c-49e6-85d0-0a4b0d5ab69c
```
Statuses progress from `PENDING` → `PROCESSING` → `COMPLETED` (with a `result`) or `FAILED` (with an `error_message`).

## Project Structure
```
app/
├── api/                # FastAPI routers & dependencies
├── core/               # Settings management
├── domain/             # Pydantic models and enums
├── infrastructure/
│   ├── ai/             # LangGraph-based transcriber
│   ├── persistence/    # In-memory job repository
│   └── storage/        # Local file storage adapter
└── services/           # Orchestrates storage + AI workflow
main.py                 # FastAPI entry point
uploads/                # Saved audio files
```

> ⚠️ Jobs currently live in memory; restart the API and existing job data is lost. Swap `InMemoryJobRepository` for a persistent implementation before production use.
