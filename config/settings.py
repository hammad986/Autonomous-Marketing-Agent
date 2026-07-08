"""
Central configuration for CrowdWisdom Marketing Agent.

All constants, paths, and environment variables are defined here.
Import from this module — never hard-code values in agents or skills.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
load_dotenv()

# ─── Project Paths ────────────────────────────────────────────────────────────

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

OUTPUT_DIR: Path = PROJECT_ROOT / "outputs"
REPORT_DIR: Path = OUTPUT_DIR / "reports"
LOG_DIR: Path = PROJECT_ROOT / "logs"
PDF_DIR: Path = OUTPUT_DIR / "pdf"

# Auto-create all required directories at import time
for _dir in (OUTPUT_DIR, REPORT_DIR, LOG_DIR, PDF_DIR):
    _dir.mkdir(parents=True, exist_ok=True)

# ─── API Keys ─────────────────────────────────────────────────────────────────

OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
APIFY_API_TOKEN: str = os.getenv("APIFY_API_TOKEN", "")
TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")

# ─── LLM / OpenRouter ─────────────────────────────────────────────────────────

OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
DEFAULT_MODEL: str = "qwen/qwen3-32b"
LLM_RETRY_ATTEMPTS: int = 3
LLM_RETRY_DELAY: float = 2.0  # seconds between retries

# ─── Project Identity (defaults — overridden at runtime) ─────────────────────

PROJECT_NAME: str = "CrowdWisdom Marketing Agent"
COMPANY_NAME: str = "CrowdWisdomTrading"
WEBSITE: str = "https://crowdwisdomtrading.com"
SEARCH_KEYWORD: str = "AI Trading"

# ─── Pipeline Defaults ────────────────────────────────────────────────────────

DEFAULT_COUNTRY: str = "ALL"
DEFAULT_MAX_ADS: int = 10

# ─── Output File Paths ────────────────────────────────────────────────────────

ADS_JSON: Path = OUTPUT_DIR / "ads.json"
PAIN_JSON: Path = OUTPUT_DIR / "pain_analysis.json"
SCRIPT_JSON: Path = OUTPUT_DIR / "ad_script.json"
INFLUENCER_JSON: Path = OUTPUT_DIR / "influencers.json"
OUTREACH_JSON: Path = OUTPUT_DIR / "outreach.json"

RESEARCH_MD: Path = REPORT_DIR / "research.md"
REPORT_MD: Path = REPORT_DIR / "marketing_report.md"
REPORT_PDF: Path = PDF_DIR / "marketing_report.pdf"

# Legacy alias kept for any existing imports
COMPETITOR_JSON: Path = OUTPUT_DIR / "competitors.json"