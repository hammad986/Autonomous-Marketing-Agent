"""
Report Skill
Assembles a Markdown report and writes it to the reports directory.

Bug fix: previously used a relative Path("outputs") which broke when the
script was run from a different working directory.  Now uses REPORT_DIR
from config so the path is always absolute and correct.
"""

from pathlib import Path

from config.settings import REPORT_DIR
from utils.logger import logger


class ReportSkill:

    def generate(self, title: str, content: str, filename: str) -> Path:
        """
        Write a titled Markdown report to the reports directory.

        Args:
            title:    H1 heading for the report.
            content:  Body content (Markdown).
            filename: Base filename without extension (e.g. "marketing_report").

        Returns:
            Absolute path of the written file.
        """
        md_file = REPORT_DIR / f"{filename}.md"
        final_content = f"# {title}\n\n{content}\n"

        try:
            md_file.write_text(final_content, encoding="utf-8")
            logger.info(f"Report saved → {md_file}")
        except OSError as exc:
            logger.error(f"Failed to save report '{filename}': {exc}")

        return md_file


# Singleton instance
report = ReportSkill()