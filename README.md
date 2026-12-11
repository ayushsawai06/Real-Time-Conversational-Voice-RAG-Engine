# Real-Time Conversational Voice RAG Engine

An end-to-end voice question-answering service built with FastAPI, Whisper ASR, vector search, Mistral, ElevenLabs TTS, Docker, and AWS ECS infrastructure.

## Features

- Browser microphone recording and transcription
- Text document ingestion and semantic chunk search
- Mistral chat completions with source-grounded prompts
- ElevenLabs speech synthesis
- Local fallback behavior for development without API keys
- Docker and AWS ECS deployment files

## Local setup

From PowerShell:

```powershell
.\scripts\setup.ps1
Copy-Item .env.example .env
.\scripts\run.ps1
```

Open `http://127.0.0.1:8000`.

## API

- `GET /api/health` — provider readiness
- `POST /api/ingest` — index text
- `POST /api/ask` — ask a grounded question
- `POST /api/transcribe` — upload or record audio
- `POST /api/speak` — synthesize answer audio

## Optional integrations

Set values in `.env`:

```text
MISTRAL_API_KEY=...
ELEVENLABS_API_KEY=...
ELEVENLABS_VOICE_ID=...
WHISPER_MODEL=base
```

Install optional ASR/AI packages as your Python environment supports:

```powershell
.\\.venv\\Scripts\\python.exe -m pip install openai-whisper mistralai elevenlabs langchain langchain-community faiss-cpu
```

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

## Tests

```powershell
.\\.venv\\Scripts\\python.exe -m pytest -q
```
