"""
Shared helpers for CrowdWisdom Marketing Agent.

Functions here solve problems that were copy-pasted across multiple agents.
"""

import json
import re
from typing import Any


def clean_json_response(text: str) -> dict[str, Any]:
    """
    Strip markdown code fences and parse JSON from an LLM response.

    LLMs often wrap JSON output in ```json ... ``` blocks.
    This function removes those fences before parsing.

    Args:
        text: Raw LLM output that should contain JSON.

    Returns:
        Parsed dictionary.

    Raises:
        json.JSONDecodeError: If the cleaned text is not valid JSON.
    """
    text = text.strip()
    # Remove opening fence: ```json or ```
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    # Remove closing fence
    text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


def truncate_text(text: str, max_chars: int = 4_000) -> str:
    """
    Safely truncate *text* to at most *max_chars* characters.

    Appends an ellipsis character when truncation occurs so callers
    know the content was shortened.

    Args:
        text: Input string to truncate.
        max_chars: Maximum allowed length.

    Returns:
        Original string if short enough, otherwise a truncated version.
    """
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "…"


__all__ = ["clean_json_response", "truncate_text"]
