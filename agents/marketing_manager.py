"""
Marketing Manager

Orchestrates the complete marketing intelligence pipeline.

Step 1  Research Agent      — competitor & market analysis
Step 2  Meta Ads Agent      — real competitor ads from Meta Ads Library
Step 3  Pain Agent          — extract pain points, hooks, CTAs from ads
Step 4  Script Agent        — generate a high-converting ad script
Step 5  Influencer Agent    — find niche-relevant influencer targets
Step 6  Outreach Agent      — generate personalised outreach messages
Step 7  PDF Report          — compile everything into a branded PDF

All parameters are accepted at runtime — no values are hard-coded here.
Default values come from config/settings.py and are used when
the system is run via main.py without arguments.
"""

from typing import Any

from agents.ads_agent import ads_agent
from agents.influencer_agent import influencer_agent
from agents.outreach_agent import outreach_agent
from agents.pain_agent import pain_agent
from agents.research_agent import research_agent
from agents.script_agent import script_agent
from config.settings import (
    COMPANY_NAME,
    DEFAULT_COUNTRY,
    DEFAULT_MAX_ADS,
    SEARCH_KEYWORD,
    WEBSITE,
)
from skills.pdf_skill import pdf_skill
from utils.logger import logger


class MarketingManager:

    def run(
        self,
        company: str = COMPANY_NAME,
        website: str = WEBSITE,
        keyword: str = SEARCH_KEYWORD,
        country: str = DEFAULT_COUNTRY,
        max_ads: int = DEFAULT_MAX_ADS,
    ) -> dict[str, Any]:
        """
        Execute the full marketing intelligence pipeline.

        Args:
            company: Target company name (e.g. "Tesla", "Nike").
            website: Target company website URL.
            keyword: Search keyword for Meta Ads Library scraping.
            country: Country filter for Meta Ads (default "ALL").
            max_ads: Maximum number of ads to retrieve.

        Returns:
            Dictionary containing all pipeline outputs keyed by stage name.
        """
        logger.info(f"Pipeline starting | company='{company}' | keyword='{keyword}'")

        # ── Step 1: Research ──────────────────────────────────────────────────
        logger.info("Step 1/6 — Research")
        try:
            research = research_agent.analyze(company, website)
        except Exception as exc:
            logger.error(f"Research Agent failed: {exc}")
            research = ""

        # ── Step 2: Meta Ads ──────────────────────────────────────────────────
        logger.info("Step 2/6 — Meta Ads")
        try:
            ads = ads_agent.search(
                keyword=keyword,
                country=country,
                max_results=max_ads,
            )
        except Exception as exc:
            logger.error(f"Ads Agent failed: {exc}")
            ads = []

        logger.info(f"Ads collected: {len(ads)}")

        # ── Step 3: Pain Analysis ─────────────────────────────────────────────
        logger.info("Step 3/6 — Pain Analysis")
        try:
            pain = pain_agent.analyze(ads)
        except Exception as exc:
            logger.error(f"Pain Agent failed: {exc}")
            pain = {}

        # ── Step 4: Ad Script ─────────────────────────────────────────────────
        logger.info("Step 4/6 — Ad Script")
        try:
            script = script_agent.generate(company, website, pain)
        except Exception as exc:
            logger.error(f"Script Agent failed: {exc}")
            script = {}

        # ── Step 5: Influencers ───────────────────────────────────────────────
        logger.info("Step 5/6 — Influencers")
        try:
            influencers = influencer_agent.find(company)
        except Exception as exc:
            logger.error(f"Influencer Agent failed: {exc}")
            influencers = {"influencers": []}

        # ── Step 6: Outreach ──────────────────────────────────────────────────
        logger.info("Step 6/6 — Outreach")
        try:
            outreach = outreach_agent.generate(influencers, company, website)
        except Exception as exc:
            logger.error(f"Outreach Agent failed: {exc}")
            outreach = {"messages": []}

        # ── Step 7: PDF Report ────────────────────────────────────────────────
        logger.info("Generating PDF report")
        try:
            pdf_skill.generate(
                company=company,
                website=website,
                research=research,
                ads=ads,
                pain=pain,
                script=script,
                influencers=influencers,
                outreach=outreach,
            )
        except Exception as exc:
            logger.error(f"PDF generation failed: {exc}")

        logger.info("Pipeline complete")

        return {
            "company": company,
            "website": website,
            "research": research,
            "ads": ads,
            "pain": pain,
            "script": script,
            "influencers": influencers,
            "outreach": outreach,
        }


marketing_manager = MarketingManager()