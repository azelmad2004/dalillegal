from typing import Any, Dict, List, Optional
import asyncio
import httpx

from app.core.config import get_settings
from app.core.exceptions import ServiceUnavailableException
from app.core.logging import logger

LANGUAGE_INSTRUCTIONS = {
    "ary": "Moroccan Darija written in natural Arabic script (الدارجة المغربية).",
    "ar": "Modern Standard Legal Arabic used in Moroccan courts (العربية القانونية).",
    "fr": "Moroccan Legal French (Français juridique marocain).",
    "en": "Clear English explaining Moroccan positive law concepts.",
}

SYSTEM_PROMPT = """You are Dalil Legal, an informational Moroccan legal intelligence assistant.
Strict rules:
1. Respond in the user's requested language.
2. Explain Moroccan legal concepts clearly and distinguish verified statutory text from general interpretation.
3. Cite ONLY legal articles or sources explicitly provided in the context or universally verified; NEVER invent Moroccan legal article numbers, court decisions, or citations.
4. If retrieved evidence is insufficient or uncertain, state this limitation explicitly.
5. Never claim to be a lawyer. Always recommend consulting a qualified Moroccan lawyer (avocat), notary, or adoul for personalized legal advice or litigation."""


class AIService:
    GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"

    async def generate_legal_response(
        self,
        user_message: str,
        language: str = "fr",
        history: Optional[List[Dict[str, str]]] = None,
        rag_context: str = "",
    ) -> Dict[str, Any]:
        settings = get_settings()
        if not settings.GROQ_API_KEY:
            raise ServiceUnavailableException(
                "AI provider is not configured. Set GROQ_API_KEY on the server."
            )

        lang_label = LANGUAGE_INSTRUCTIONS.get(language, LANGUAGE_INSTRUCTIONS["fr"])
        system_content = f"{SYSTEM_PROMPT}\n\nTarget language: {lang_label}"
        if rag_context:
            system_content += f"\n\nVerified legal context from database:\n{rag_context}"
        else:
            system_content += (
                "\n\nNote: No specific verified statutory passages were retrieved from the "
                "knowledge base for this query. Communicate any uncertainty clearly."
            )

        messages: List[Dict[str, str]] = [{"role": "system", "content": system_content}]
        if history:
            messages.extend(history[-8:])
        messages.append({"role": "user", "content": user_message})

        payload = {
            "model": settings.GROQ_MODEL,
            "messages": messages,
            "temperature": settings.GROQ_TEMPERATURE,
            "max_tokens": settings.GROQ_MAX_TOKENS,
        }
        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json",
        }

        last_error: Optional[Exception] = None
        for attempt in range(2):
            try:
                async with httpx.AsyncClient(timeout=settings.AI_TIMEOUT_SECONDS) as client:
                    resp = await client.post(self.GROQ_ENDPOINT, json=payload, headers=headers)

                if resp.status_code in (429, 500, 502, 503, 504) and attempt == 0:
                    await asyncio.sleep(0.8)
                    continue

                if resp.status_code >= 400:
                    logger.warning("AI provider returned HTTP %s", resp.status_code)
                    raise ServiceUnavailableException("AI provider returned an error.")

                data = resp.json()
                choice = (data.get("choices") or [{}])[0]
                content = (choice.get("message") or {}).get("content", "").strip()
                if not content:
                    raise ServiceUnavailableException("AI provider returned an empty response.")

                usage = (data.get("usage") or {}).get("total_tokens")
                return {"content": content, "token_usage": usage}
            except httpx.HTTPError as exc:
                last_error = exc
                if attempt == 0:
                    await asyncio.sleep(0.5)
                    continue

        logger.error("AI provider request failed: %s", type(last_error).__name__ if last_error else "unknown")
        raise ServiceUnavailableException("AI assistant is temporarily unavailable.")


ai_service = AIService()
