"""
Centralised logger for CrowdWisdom Marketing Agent.

Usage (in any module):
    from utils.logger import logger
    logger.info("Message")
    logger.error("Error: {err}", err=exc)

Outputs:
  - Console  : INFO+ with colour formatting
  - File     : DEBUG+ in logs/crowdwisdom_YYYY-MM-DD.log
                Rotated daily, kept for 7 days.
"""

import sys
from loguru import logger
from config.settings import LOG_DIR

# ─── Remove loguru's default stderr handler ───────────────────────────────────
logger.remove()

# ─── Console handler ─────────────────────────────────────────────────────────
logger.add(
    sys.stderr,
    level="INFO",
    colorize=True,
    format=(
        "<green>{time:HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{line}</cyan> — "
        "<level>{message}</level>"
    ),
)

# ─── File handler ─────────────────────────────────────────────────────────────
logger.add(
    str(LOG_DIR / "crowdwisdom_{time:YYYY-MM-DD}.log"),
    rotation="1 day",
    retention="7 days",
    level="DEBUG",
    encoding="utf-8",
    format=(
        "{time:YYYY-MM-DD HH:mm:ss} | "
        "{level: <8} | "
        "{name}:{function}:{line} — "
        "{message}"
    ),
)

__all__ = ["logger"]
