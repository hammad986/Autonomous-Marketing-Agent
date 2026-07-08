"""
Script Agent

Generates a high-converting Meta / Facebook ad script using:
    - Company name and website
    - Pain analysis from the Pain Agent

Outputs:
    outputs/ad_script.json  — structured JSON
    outputs/reports/ad_script.md — Markdown version
"""

import json
from typing import Any

from skills.llm_skill import llm
from skills.output_skill import output
from utils.helpers import clean_json_response
from utils.logger import logger


_SYSTEM_PROMPT = """
You are a world-class Meta Ads copywriter.

Create ONE high-converting advertisement.

Return ONLY valid JSON.

Format:

{
  "headline": "",
  "hook": "",
  "body": "",
  "call_to_action": "",
  "marketing_angle": ""
}

No markdown.
No explanations.
Only JSON.
"""


class ScriptAgent:

    def generate(
        self,
        company_name: str,
        website: str,
        pain_analysis: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Generate a Facebook/Instagram ad script grounded in pain analysis.

        Args:
            company_name:  Target company name.
            website:       Target company website URL.
            pain_analysis: Output dict from the Pain Agent.

        Returns:
            Ad script as a dictionary with keys:
            headline, hook, body, call_to_action, marketing_angle.
            Falls back to {"raw_output": <text>} if JSON parsing fails.
        """
        logger.info(f"Script Agent | company='{company_name}'")

        prompt = f"""
Company:

{company_name}

Website:

{website}

Pain Analysis:

{json.dumps(pain_analysis, indent=2)}

Generate one Facebook/Instagram ad.

Focus on:

- Hook
- Emotion
- Curiosity
- Benefits
- Strong CTA
"""

        response = llm.generate(
            prompt=prompt,
            system_prompt=_SYSTEM_PROMPT,
            temperature=0.7,
        )

        if not response:
            logger.warning("Script Agent received empty response from LLM.")
            return {}

        try:
            result: dict[str, Any] = clean_json_response(response)
        except (json.JSONDecodeError, Exception) as exc:
            logger.warning(f"Script Agent: JSON parse failed ({exc}). Storing raw output.")
            result = {"raw_output": response}

        output.save_json(result, "ad_script.json")
        output.save_markdown(json.dumps(result, indent=2), "ad_script.md")
        logger.info("Script Agent complete.")
        return result


script_agent = ScriptAgent()