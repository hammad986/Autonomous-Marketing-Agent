"""
Influencer Agent

Finds niche-relevant influencer targets for a given company.

The agent infers the relevant niche from the company name and
returns 10 influencers suitable for partnership.

Examples:
    Tesla       → EV / clean energy creators
    Nike        → fitness / sport creators
    OpenAI      → AI / tech creators
    CrowdWisdomTrading → retail trading / finance creators

Output saved to outputs/influencers.json.
"""

import json
from typing import Any

from skills.llm_skill import llm
from skills.output_skill import output
from utils.helpers import clean_json_response
from utils.logger import logger


_SYSTEM_PROMPT = """
You are a marketing influencer researcher.

Return ONLY valid JSON.

Format:

{
  "influencers":[
    {
      "name":"",
      "platform":"",
      "followers":"",
      "profile_url":"",
      "audience":"",
      "reason":"",
      "outreach_angle":""
    }
  ]
}

Return 10 influencers.

Prefer creators with large, engaged audiences.

No markdown. No explanation. Only JSON.
"""


class InfluencerAgent:

    def find(self, company: str) -> dict[str, Any]:
        """
        Find influencer targets appropriate for the given company's niche.

        The LLM infers the relevant content niche from the company name
        and returns a structured list of influencer targets.

        Args:
            company: Company name (e.g. "Tesla", "Nike", "CrowdWisdomTrading").

        Returns:
            Dictionary with key "influencers" containing a list of dicts.
            Falls back to {"influencers": []} on failure.
        """
        logger.info(f"Influencer Agent | company='{company}'")

        prompt = (
            f"Find the top 10 social media influencers suitable for a brand partnership "
            f"with {company}. Identify the niche that best fits {company} and return "
            f"influencers from that niche. Return 10 influencers."
        )

        response = llm.generate(
            prompt=prompt,
            system_prompt=_SYSTEM_PROMPT,
            temperature=0.2,
        )

        if not response:
            logger.warning("Influencer Agent received empty response from LLM.")
            return {"influencers": []}

        try:
            result: dict[str, Any] = clean_json_response(response)
        except (json.JSONDecodeError, Exception) as exc:
            logger.warning(f"Influencer Agent: JSON parse failed ({exc}). Storing raw output.")
            result = {"raw_output": response}

        output.save_json(result, "influencers.json")
        count = len(result.get("influencers", []))
        logger.info(f"Influencer Agent complete | {count} influencers found.")
        return result


influencer_agent = InfluencerAgent()