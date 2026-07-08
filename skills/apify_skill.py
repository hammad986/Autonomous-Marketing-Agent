"""
Apify Skill
Handles Meta Ads Library scraping via the Apify platform.

Features:
- Optional platform filter (facebook, instagram, messenger, etc.)
- Returns empty list on any failure — never crashes the pipeline
- Full debug logging for every request
"""

from typing import Any, Optional

from apify_client import ApifyClient

from config.settings import APIFY_API_TOKEN
from utils.logger import logger


class ApifySkill:

    def __init__(self) -> None:
        self.client = ApifyClient(APIFY_API_TOKEN)

    def search_meta_ads(
        self,
        keyword: str,
        country: str = "ALL",
        max_results: int = 20,
        platforms: Optional[list[str]] = None,
    ) -> list[dict[str, Any]]:
        """
        Search the Meta Ads Library via the Apify actor
        ``solidcode/meta-ads-library-scraper``.

        Args:
            keyword:     Search term for ads (e.g. "AI Trading").
            country:     ISO country code or "ALL" for global results.
            max_results: Maximum number of ads to retrieve.
            platforms:   Optional list of platform filters such as
                         ["facebook", "instagram"]. When omitted all
                         platforms are included.

        Returns:
            List of raw ad dictionaries from the Apify dataset.
            Returns an empty list on any error so the pipeline can continue.
        """
        logger.info(
            f"Apify | keyword='{keyword}' | country={country} | max={max_results}"
        )

        actor_input: dict[str, Any] = {
            "adActiveStatus": "ALL",
            "adType": "ALL",
            "country": country,
            "includeAboutPage": False,
            "maxResults": max_results,
            "mediaType": "ALL",
            "onlyTotalCount": False,
            "scrapeAdDetails": True,
            "searchTerms": [keyword],
        }

        if platforms:
            actor_input["publisherPlatforms"] = platforms
            logger.debug(f"Platform filter applied: {platforms}")

        try:
            run = self.client.actor("solidcode/meta-ads-library-scraper").call(
                run_input=actor_input
            )

            dataset_id = run.default_dataset_id
            results: list[dict[str, Any]] = list(
                self.client.dataset(dataset_id).iterate_items()
            )

            logger.info(f"Apify returned {len(results)} raw ads")
            return results

        except Exception as exc:
            logger.error(f"Apify search failed: {exc}")
            return []


# Singleton instance
apify = ApifySkill()