from __future__ import annotations

import httpx

from voice_rag.config import settings


class ElevenLabsTTS:
    def status(self) -> str:
        return "available" if settings.elevenlabs_api_key and settings.elevenlabs_voice_id else "fallback"

    async def synthesize(self, text: str) -> bytes:
        if not settings.elevenlabs_api_key or not settings.elevenlabs_voice_id:
            return b""

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"https://api.elevenlabs.io/v1/text-to-speech/{settings.elevenlabs_voice_id}",
                headers={
                    "xi-api-key": settings.elevenlabs_api_key,
                    "Accept": "audio/mpeg",
                    "Content-Type": "application/json",
                },
                json={
                    "text": text,
                    "model_id": "eleven_multilingual_v2",
                    "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
                },
            )
            response.raise_for_status()
            return response.content
