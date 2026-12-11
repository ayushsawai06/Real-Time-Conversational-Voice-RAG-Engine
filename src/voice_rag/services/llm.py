from __future__ import annotations

import httpx

from voice_rag.config import settings


class MistralLLM:
    def status(self) -> str:
        return "available" if settings.mistral_api_key else "fallback"

    async def answer(self, question: str, context: str, history: list[dict[str, str]]) -> str:
        if not settings.mistral_api_key:
            if not context:
                return "I do not have any source documents yet. Please ingest a document before asking a question."
            return (
                "Based on the available sources: "
                f"{context[:700]}..."
            )

        messages: list[dict[str, str]] = [
            {
                "role": "system",
                "content": (
                    "Answer only from the supplied context. If the answer is not present, "
                    "say that it is not present in the provided sources. Cite source names."
                ),
            }
        ]
        messages.extend(
            {"role": item.get("role", "user"), "content": item.get("content", "")}
            for item in history[-6:]
            if item.get("role") in {"user", "assistant"}
        )
        messages.append(
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion:\n{question}",
            }
        )

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                "https://api.mistral.ai/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.mistral_api_key}"},
                json={
                    "model": settings.mistral_model,
                    "messages": messages,
                    "temperature": 0.2,
                },
            )
            response.raise_for_status()
            data = response.json()
        return data["choices"][0]["message"]["content"].strip()
