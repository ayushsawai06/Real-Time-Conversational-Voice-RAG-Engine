from fastapi import APIRouter, UploadFile, File
from fastapi.responses import Response

from voice_rag.models import AskRequest, AskResponse, HealthResponse, IngestRequest
from voice_rag.services.asr import WhisperASR
from voice_rag.services.pipeline import VoiceRAGPipeline

router = APIRouter()
pipeline = VoiceRAGPipeline()
asr = WhisperASR()


@router.get("/api/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        asr=asr.status(),
        llm=pipeline.llm.status(),
        tts=pipeline.tts.status(),
    )


@router.post("/api/ingest")
async def ingest(request: IngestRequest) -> dict:
    chunks = pipeline.ingest_text(request.text, request.title)
    return {"chunks_added": chunks, "title": request.title}


@router.post("/api/ask", response_model=AskResponse)
async def ask(request: AskRequest) -> AskResponse:
    return await pipeline.ask(request.question, request.history)


@router.post("/api/transcribe")
async def transcribe(file: UploadFile = File(...)) -> dict:
    text = asr.transcribe(file.file, file.filename or "audio.wav")
    return {"text": text}


@router.post("/api/speak")
async def speak(request: dict) -> Response:
    text = str(request.get("text", "")).strip()
    audio = await pipeline.synthesize(text)
    if not audio:
        return Response(
            content="ElevenLabs is not configured.",
            status_code=503,
            media_type="text/plain",
        )
    return Response(content=audio, media_type="audio/mpeg")
