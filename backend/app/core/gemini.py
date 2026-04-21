"""
Gemini API client — thin wrapper with retry, timeout, and token-budget safety.
"""
import hashlib
import logging
import time

import google.generativeai as genai

from app.config import settings

logger = logging.getLogger(__name__)

# Hard limit: keep prompts under 900K chars (< 1M token ceiling)
MAX_PROMPT_CHARS = 900_000


class GeminiClient:
    """Singleton Gemini client with retry and cost-tracking."""

    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model_name = settings.GEMINI_MODEL

    def generate(
        self,
        prompt: str,
        *,
        max_output_tokens: int = 800,
        temperature: float = 0.3,
        model: str | None = None,
    ) -> str:
        """
        Generate a completion from Gemini.

        - Retries twice on ResourceExhausted with exponential backoff.
        - Truncates prompt to MAX_PROMPT_CHARS.
        - Logs prompt hash + response length for cost tracking.
        """
        model_name = model or self.model_name

        # Safety truncation
        if len(prompt) > MAX_PROMPT_CHARS:
            logger.warning("Prompt truncated from %d to %d chars", len(prompt), MAX_PROMPT_CHARS)
            prompt = prompt[:MAX_PROMPT_CHARS]

        prompt_hash = hashlib.md5(prompt.encode()).hexdigest()[:8]
        logger.debug("Gemini call [%s] model=%s max_tokens=%d", prompt_hash, model_name, max_output_tokens)

        model_obj = genai.GenerativeModel(model_name)
        generation_config = genai.types.GenerationConfig(
            max_output_tokens=max_output_tokens,
            temperature=temperature,
        )

        last_exc: Exception | None = None
        for attempt in range(3):
            try:
                response = model_obj.generate_content(
                    prompt,
                    generation_config=generation_config,
                )
                text = response.text or ""
                logger.debug(
                    "Gemini response [%s] len=%d attempt=%d",
                    prompt_hash, len(text), attempt,
                )
                return text.strip()
            except Exception as exc:
                last_exc = exc
                if "ResourceExhausted" in type(exc).__name__ or "429" in str(exc):
                    wait = 2 ** attempt
                    logger.warning("Gemini rate-limited, waiting %ds (attempt %d)", wait, attempt)
                    time.sleep(wait)
                else:
                    logger.error("Gemini error [%s]: %s", prompt_hash, exc)
                    raise

        raise RuntimeError(f"Gemini failed after 3 attempts: {last_exc}")
