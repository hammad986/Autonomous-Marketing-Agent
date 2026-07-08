"""
Outreach Agent

Generates personalised influencer outreach messages using:
    - Company name and website (runtime — not hardcoded)
    - Influencer profile data from the Influencer Agent

Outputs:
    outputs/outreach.json     — structured JSON
    outputs/reports/outreach.md — Markdown version
"""

import json
from typing import Any

from skills.llm_skill import llm
from skills.output_skill import output
from utils.helpers import clean_json_response
from utils.logger import logger


_SYSTEM_PROMPT = """
You are an expert influencer marketing manager.

Generate a personalized outreach message.

Return ONLY valid JSON.

Format:

{
  "messages":[
      {
        "name":"",
        "subject":"",
        "email":"",
        "twitter_dm":"",
        "why_them":""
      }
  ]
}

No markdown. No explanation. Only JSON.
"""


class OutreachAgent:

    def generate(
        self,
        influencers: dict[str, Any],
        company: str,
        website: str,
    ) -> dict[str, Any]:
        """
        Generate personalised outreach messages for each influencer.

        Args:
            influencers: Dictionary from the Influencer Agent
                         (expected key: "influencers" list).
            company:     Company name for the outreach sender.
            website:     Company website URL included in messages.

        Returns:
            Dictionary with key "messages" containing personalised outreach.
            Falls back to {"messages": []} on failure.
        """
        logger.info(
            f"Outreach Agent | company='{company}' | "
            f"{len(influencers.get('influencers', []))} influencers"
        )

        prompt = f"""
Company:

{company}

Website:

{website}

Influencers:

{json.dumps(influencers, indent=2)}

Generate one personalized outreach
for every influencer.
"""

        response = llm.generate(
            prompt=prompt,
            system_prompt=_SYSTEM_PROMPT,
            temperature=0.6,
        )

        if not response:
            logger.warning("Outreach Agent received empty response from LLM.")
            return {"messages": []}

        try:
            result: dict[str, Any] = clean_json_response(response)
        except (json.JSONDecodeError, Exception) as exc:
            logger.warning(f"Outreach Agent: JSON parse failed ({exc}). Storing raw output.")
            result = {"raw_output": response}

        output.save_json(result, "outreach.json")
        output.save_markdown(json.dumps(result, indent=2), "outreach.md")
        count = len(result.get("messages", []))
        logger.info(f"Outreach Agent complete | {count} messages generated.")
        return result


outreach_agent = OutreachAgent()