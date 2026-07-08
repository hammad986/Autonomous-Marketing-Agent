"""
Ads Agent

Searches the Meta Ads Library via Apify and produces a clean,
normalised JSON output saved to outputs/ads.json.

Supports:
    - Runtime keyword injection (no hardcoded search terms)
    - Country filtering
    - Max results control
    - Optional platform filtering (facebook, instagram, messenger, …)
"""

from typing import Any, Optional

from skills.apify_skill import apify
from skills.output_skill import output
from utils.logger import logger


class AdsAgent:

    def search(
        self,
        keyword: str,
        country: str = "ALL",
        max_results: int = 20,
        platforms: Optional[list[str]] = None,
    ) -> list[dict[str, Any]]:
        """
        Search the Meta Ads Library and return normalised ad data.

        Args:
            keyword:     Search term (e.g. "AI Trading", "Tesla").
            country:     ISO country code or "ALL" for global.
            max_results: Maximum ads to retrieve.
            platforms:   Optional platform filter list.

        Returns:
            List of normalised ad dictionaries.
            Returns empty list if Apify fails.
        """
        logger.info(
            f"Ads Agent | keyword='{keyword}' | country={country} | max={max_results}"
        )

        raw_ads = apify.search_meta_ads(
            keyword=keyword,
            country=country,
            max_results=max_results,
            platforms=platforms,
        )

        cleaned_ads: list[dict[str, Any]] = []

        for ad in raw_ads:
            cleaned_ads.append({
                "ad_id":          ad.get("adArchiveID"),
                "advertiser":     ad.get("pageName"),
                "page_url":       ad.get("pageURL"),
                "library_url":    ad.get("adLibraryURL"),
                "snapshot_url":   ad.get("adSnapshotUrl"),
                "status":         ad.get("adStatus"),
                "platforms":      ad.get("publisherPlatforms", []),
                "start_date":     ad.get("startDate"),
                "end_date":       ad.get("endDate"),
                "source_query":   ad.get("sourceQuery"),
                "headline":       ad.get("ctaHeadline"),
                "description":    ad.get("ctaDescription"),
                "cta":            ad.get("ctaText"),
                "cta_domain":     ad.get("ctaDomain"),
                "ad_text":        ad.get("adText"),
                "creative_bodies": ad.get("adCreativeBodies", []),
            })

        output.save_json(cleaned_ads, "ads.json")
        logger.info(f"Ads Agent complete | {len(cleaned_ads)} ads saved.")
        return cleaned_ads


ads_agent = AdsAgent()