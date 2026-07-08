"""
Research Agent

Performs competitor and marketing strategy analysis using an LLM.

Output:
    Structured Markdown covering target audience, pain points,
    competitors, their strengths/weaknesses, and recommended strategy.
    Saved to outputs/reports/research.md.
"""

from skills.llm_skill import llm
from skills.output_skill import output
from utils.logger import logger


_SYSTEM_PROMPT = """
You are a senior marketing strategist.

Return clear structured markdown.

Always include:

1. Target Audience
2. Customer Pain Points
3. Competitors
4. Competitor Strengths
5. Competitor Weaknesses
6. Marketing Opportunities
7. Suggested Marketing Strategy

Keep answers concise and practical.
"""


class ResearchAgent:

    def analyze(self, company_name: str, website: str) -> str:
        """
        Analyse a company's competitive landscape and marketing strategy.

        Args:
            company_name: Name of the company to research.
            website:      Company website URL.

        Returns:
            Structured Markdown analysis string.
            Returns empty string on LLM failure.
        """
        logger.info(f"Research Agent | company='{company_name}' | website='{website}'")

        prompt = f"""
Research this company.

Company:
{company_name}

Website:
{website}

Perform competitor and marketing analysis.
"""

        result = llm.generate(
            prompt=prompt,
            system_prompt=_SYSTEM_PROMPT,
            temperature=0.3,
        )

        if not result:
            logger.warning("Research Agent received empty response from LLM.")
            return ""

        output.save_markdown(result, "research.md")
        logger.info("Research Agent complete.")
        return result


research_agent = ResearchAgent()