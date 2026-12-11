from __future__ import annotations

from pathlib import Path
from typing import BinaryIO

from voice_rag.config import settings


class WhisperASR:
    def __init__(self) -> None:
        self.available = False
        self.model = None
        try:
            import whisper

            self.model = whisper.load_model(settings.whisper_model)
            self.available = True
        except Exception:
            self.available = False

    def status(self) -> str:
        return "available" if self.available else "fallback"

    def transcribe(self, audio: BinaryIO, filename: str) -> str:
        if not self.available:
            return "Voice transcription is ready. Configure Whisper and upload an audio file to transcribe it."

        suffix = Path(filename).suffix or ".wav"
        upload_dir = Path("data/uploads")
        upload_dir.mkdir(parents=True, exist_ok=True)
        target = upload_dir / f"audio{suffix}"
        target.write_bytes(audio.read())
        result = self.model.transcribe(str(target))
        return str(result.get("text", "")).strip()
