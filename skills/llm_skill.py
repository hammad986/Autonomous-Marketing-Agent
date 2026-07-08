"""
LLM Skill
Single interface for all LLM interactions via OpenRouter.

Features:
- Automatic retry with exponential back-off on rate-limit / API errors
- Structured logging at DEBUG level for every request/response
- Returns empty string (never raises) so callers get graceful fallback
"""

import time
from typing import Optional

from openai import APIConnectionError, APIError, OpenAI, RateLimitError

from config.settings import (
    DEFAULT_MODEL,
    LLM_RETRY_ATTEMPTS,
    LLM_RETRY_DELAY,
    OPENROUTER_API_KEY,
    OPENROUTER_BASE_URL,
)
from utils.logger import logger


class LLMSkill:

    def __init__(self) -> None:
        self.client = OpenAI(
            api_key=OPENROUTER_API_KEY,
            base_url=OPENROUTER_BASE_URL,
        )

    def generate(
        self,
        prompt: str,
        system_prompt: str = "You are a helpful AI assistant.",
        temperature: float = 0.7,
        model: str = DEFAULT_MODEL,
    ) -> str:
        """
        Generate a response from the configured LLM.

        Retries up to LLM_RETRY_ATTEMPTS times on transient errors using
        exponential back-off.  Returns an empty string on final failure so
        callers can handle the absence of output gracefully.

        Args:
            prompt:        The user message sent to the model.
            system_prompt: System-level instruction for the model.
            temperature:   Sampling temperature (0.0 – 1.0).
            model:         OpenRouter model identifier.

        Returns:
            Model response text, or "" on failure.
        """
        for attempt in range(1, LLM_RETRY_ATTEMPTS + 1):
            try:
                logger.debug(
                    f"LLM request | model={model} | temp={temperature} | attempt={attempt}"
                )

                response = self.client.chat.completions.create(
                    model=model,
                    temperature=temperature,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt},
                    ],
                )

                content: str = response.choices[0].message.content.strip()
                logger.debug(f"LLM response OK | {len(content)} chars")
                return content

            except RateLimitError:
                wait = LLM_RETRY_DELAY * attempt
                logger.warning(
                    f"Rate limit hit (attempt {attempt}/{LLM_RETRY_ATTEMPTS}). "
                    f"Waiting {wait}s…"
                )
                time.sleep(wait)

            except (APIConnectionError, APIError) as exc:
                logger.warning(
                    f"LLM API error (attempt {attempt}/{LLM_RETRY_ATTEMPTS}): {exc}"
                )
                if attempt < LLM_RETRY_ATTEMPTS:
                    time.sleep(LLM_RETRY_DELAY)

            except Exception as exc:
                logger.error(f"Unexpected LLM error: {exc}")
                break

        logger.error("LLM generation failed after all retries. Returning empty string.")
        return ""


# Singleton instance
llm = LLMSkill()