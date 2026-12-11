from __future__ import annotations

from voice_rag.models import AskResponse, Source
from voice_rag.services.llm import MistralLLM
from voice_rag.services.rag import VectorStore
from voice_rag.services.tts import ElevenLabsTTS


class VoiceRAGPipeline:
    def __init__(self) -> None:
        self.store = VectorStore()
        self.llm = MistralLLM()
        self.tts = ElevenLabsTTS()

    def ingest_text(self, text: str, title: str) -> int:
        return self.store.add_text(text, {"title": title})

    async def ask(self, question: str, history: list[dict[str, str]]) -> AskResponse:
        matches = self.store.search(question)
        sources = [
            Source(
                text=document.text,
                metadata=document.metadata,
                score=round(score, 4),
            )
            for document, score in matches
        ]
        context = "\n\n".join(
            f"[Source: {source.metadata.get('title', 'Untitled')}]\n{source.text}"
            for source in sources
        )
        answer = await self.llm.answer(question, context, history)
        return AskResponse(answer=answer, sources=sources)

    async def synthesize(self, text: str) -> bytes:
        return await self.tts.synthesize(text)
