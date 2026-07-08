"""
Output Skill
Handles persisting JSON and Markdown outputs to the filesystem.

All writes go through this single module so paths never leak into agents.
"""

import json
from pathlib import Path
from typing import Any

from config.settings import OUTPUT_DIR, REPORT_DIR
from utils.logger import logger


class OutputSkill:

    @staticmethod
    def save_json(data: Any, filename: str) -> Path:
        """
        Serialize *data* as indented JSON and write it to the outputs directory.

        Args:
            data:     Any JSON-serialisable value.
            filename: Target filename (e.g. "ads.json").

        Returns:
            Absolute path of the written file.
        """
        path = OUTPUT_DIR / filename
        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(data, fh, indent=4, ensure_ascii=False)
            logger.debug(f"JSON saved → {path}")
        except OSError as exc:
            logger.error(f"Failed to write JSON '{filename}': {exc}")
        return path

    @staticmethod
    def save_markdown(text: str, filename: str) -> Path:
        """
        Write *text* as a Markdown file to the reports directory.

        Args:
            text:     Markdown content to persist.
            filename: Target filename (e.g. "research.md").

        Returns:
            Absolute path of the written file.
        """
        path = REPORT_DIR / filename
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            logger.debug(f"Markdown saved → {path}")
        except OSError as exc:
            logger.error(f"Failed to write Markdown '{filename}': {exc}")
        return path


# Singleton instance
output = OutputSkill()