"""
Generate Report

Standalone script that compiles all pipeline outputs into:
  1. A comprehensive Markdown report  (outputs/reports/marketing_report.md)
  2. A branded PDF report             (outputs/pdf/marketing_report.pdf)

Run this after the main pipeline has completed:
    python generate_report.py

This script reads existing JSON/Markdown files from the outputs/
directory — it does NOT re-run any agents.
"""

import json
from pathlib import Path

from config.settings import OUTPUT_DIR, REPORT_DIR
from skills.pdf_skill import pdf_skill
from skills.report_skill import report
from utils.logger import logger


# ─── Loaders ─────────────────────────────────────────────────────────────────

def load_json(name: str) -> dict | list:
    """Load a JSON file from the outputs directory. Returns {} on failure."""
    file = OUTPUT_DIR / name
    if not file.exists():
        logger.warning(f"File not found: {file}")
        return {}
    try:
        with open(file, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (json.JSONDecodeError, OSError) as exc:
        logger.error(f"Failed to load {name}: {exc}")
        return {}


def load_markdown(name: str) -> str:
    """Load a Markdown file from the reports directory. Returns '' on failure."""
    file = REPORT_DIR / name
    if not file.exists():
        logger.warning(f"File not found: {file}")
        return ""
    try:
        return file.read_text(encoding="utf-8")
    except OSError as exc:
        logger.error(f"Failed to load {name}: {exc}")
        return ""


# ─── Load outputs ─────────────────────────────────────────────────────────────

logger.info("Loading pipeline outputs…")

research: str          = load_markdown("research.md")
ads: list              = load_json("ads.json") if isinstance(load_json("ads.json"), list) else []
pain: dict             = load_json("pain_analysis.json")  # type: ignore[assignment]
script: dict           = load_json("ad_script.json")      # type: ignore[assignment]
influencers: dict      = load_json("influencers.json")    # type: ignore[assignment]
outreach: dict         = load_json("outreach.json")       # type: ignore[assignment]

# Re-load ads as list (load_json may return {} if file missing)
_ads_raw = load_json("ads.json")
ads = _ads_raw if isinstance(_ads_raw, list) else []


# ─── Markdown Report ─────────────────────────────────────────────────────────

logger.info("Building Markdown report…")

_pain_json = json.dumps(pain, indent=2)
_script_json = json.dumps(script, indent=2)
_influencers_json = json.dumps(influencers, indent=2)
_outreach_json = json.dumps(outreach, indent=2)

content = f"""
## Research & Competitor Analysis

{research}

---

## Meta Ads Intelligence

**Ads Collected:** {len(ads)}

---

## Pain Analysis

```json
{_pain_json}
```

---

## Generated Ad Script

```json
{_script_json}
```

---

## Influencer Targets

```json
{_influencers_json}
```

---

## Personalised Outreach

```json
{_outreach_json}
```

---

## Recommendations

### Immediate Actions (0–7 days)
- Launch the generated ad script on Meta (Facebook + Instagram).
- Contact the top 3 influencers via the provided email templates.
- Set up conversion tracking and UTM parameters on the landing page.

### Short-Term (7–30 days)
- A/B test ad headlines identified from the pain analysis.
- Follow up with influencers who have not responded within 5 days.
- Monitor ad spend vs. CPA and iterate based on performance data.

### Long-Term (30–90 days)
- Build a paid influencer ambassador programme with top performers.
- Expand Meta Ads to additional countries based on early performance.
- Re-run the CrowdWisdom pipeline monthly to capture new competitor activity.
"""

report.generate(
    title="CrowdWisdomTrading — Marketing Intelligence Report",
    content=content,
    filename="marketing_report",
)

# ─── PDF Report ──────────────────────────────────────────────────────────────

logger.info("Building PDF report…")

pdf_skill.generate(
    company="CrowdWisdomTrading",
    website="https://crowdwisdomtrading.com",
    research=research,
    ads=ads,
    pain=pain,
    script=script,
    influencers=influencers,
    outreach=outreach,
)

logger.info("Report generation complete.")
print("\nDone — reports saved to outputs/reports/ and outputs/pdf/")