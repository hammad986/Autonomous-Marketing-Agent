"""
Pain Agent

Analyses competitor Meta Ads to extract:
    - Customer Pain Points
    - Marketing Angles
    - Hooks
    - Offers
    - Calls to Action

Output saved to outputs/pain_analysis.json.
"""

import json
from typing import Any

from skills.llm_skill import llm
from skills.output_skill import output
from utils.helpers import clean_json_response
from utils.logger import logger


_SYSTEM_PROMPT = """
You are one of the world's best direct-response marketing strategists.

You analyze successful advertisements.

Return ONLY valid JSON.

Format:

{
    "pain_points": [],
    "marketing_angles": [],
    "hooks": [],
    "offers": [],
    "calls_to_action": [],
    "summary": ""
}

No markdown.
No explanation.
Only JSON.
"""


class PainAgent:

    def analyze(self, ads: list[dict[str, Any]]) -> dict[str, Any]:
        """
        Extract pain points, hooks, and CTAs from a list of Meta Ads.

        Args:
            ads: List of cleaned ad dictionaries from the Ads Agent.

        Returns:
            Parsed pain analysis dictionary.
            Falls back to {"raw_output": <text>} if JSON parsing fails.
            Falls back to {} if the LLM returns nothing.
        """
        logger.info(f"Pain Agent | analysing {len(ads)} ads")

        prompt = f"""
Analyze these Meta Ads.

Ads:

{json.dumps(ads, indent=2)}

Extract:

1. Customer Pain Points
2. Marketing Angles
3. Hooks
4. Offers
5. Calls To Action

Return JSON only.
"""

        response = llm.generate(
            prompt=prompt,
            system_prompt=_SYSTEM_PROMPT,
            temperature=0.2,
        )

        if not response:
            logger.warning("Pain Agent received empty response from LLM.")
            return {}

        try:
            result: dict[str, Any] = clean_json_response(response)
        except (json.JSONDecodeError, Exception) as exc:
            logger.warning(f"Pain Agent: JSON parse failed ({exc}). Storing raw output.")
            result = {"raw_output": response}

        output.save_json(result, "pain_analysis.json")
        logger.info("Pain Agent complete.")
        return result


pain_agent = PainAgent()