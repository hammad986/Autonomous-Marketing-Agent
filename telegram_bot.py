"""
CrowdWisdom Marketing Bot

Telegram bot interface for the CrowdWisdom Marketing Agent pipeline.

Commands:
    /start                       — Welcome message
    /help                        — Full command reference
    /research COMPANY [WEBSITE]  — Run the full marketing pipeline
    /report                      — Send the last Markdown report
    /pdf                         — Send the last PDF report
    /ads                         — Send the last ads JSON
    /influencers                 — Send the last influencers JSON
    /script                      — Send the last ad script JSON
    /status                      — Show last run status
    /history                     — Show run history

Notes:
    - /research runs in a background thread (asyncio.to_thread) so the
      bot stays responsive during the 2-3 minute pipeline execution.
    - Session state is held in memory (_session dict) for the bot's lifetime.
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from agents.marketing_manager import marketing_manager
from config.settings import (
    ADS_JSON,
    INFLUENCER_JSON,
    OUTREACH_JSON,
    PDF_DIR,
    REPORT_DIR,
    SCRIPT_JSON,
    TELEGRAM_BOT_TOKEN,
)
from utils.logger import logger

# ─── In-memory session state ─────────────────────────────────────────────────
# Holds the last run's metadata. Reset on each new /research call.

_session: dict = {
    "company": None,
    "website": None,
    "status": "idle",      # idle | running | completed | failed
    "started_at": None,
    "completed_at": None,
    "error": None,
    "history": [],         # list of past run summaries
}

_HELP_TEXT = """
📊 *CrowdWisdom Marketing Agent*

*Commands:*

/research `COMPANY` `[WEBSITE]`
Run the full marketing pipeline for a company.
Examples:
  `/research CrowdWisdomTrading`
  `/research Tesla https://tesla.com`

/report   — Send the last Markdown report
/pdf      — Send the last PDF report
/ads      — Send the last ads JSON
/script   — Send the last ad script JSON
/influencers — Send the last influencers JSON
/status   — Show current pipeline status
/history  — Show previous run history
/help     — Show this message
"""


# ─── Helpers ─────────────────────────────────────────────────────────────────

async def _send_file(
    update: Update,
    path: Path,
    caption: str,
    display_name: str,
) -> None:
    """Send a file document if it exists, otherwise notify the user."""
    if path.exists():
        await update.message.reply_document(
            document=open(path, "rb"),
            filename=display_name,
            caption=caption,
        )
    else:
        await update.message.reply_text(
            f"⚠️ File not found: `{path.name}`\n"
            "Run /research first to generate outputs.",
            parse_mode="Markdown",
        )


# ─── Command handlers ─────────────────────────────────────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "👋 *Welcome to CrowdWisdom Marketing Agent!*\n\n"
        "I run a full AI marketing pipeline for any company.\n\n"
        "Get started:\n"
        "`/research CrowdWisdomTrading`\n\n"
        "Type /help to see all commands.",
        parse_mode="Markdown",
    )


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(_HELP_TEXT, parse_mode="Markdown")


async def cmd_research(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Parse /research COMPANY [WEBSITE] and run the full pipeline.

    The pipeline is executed in a background thread via asyncio.to_thread()
    so the Telegram event loop is never blocked.
    """
    args = context.args

    if not args:
        await update.message.reply_text(
            "⚠️ Usage: `/research COMPANY [WEBSITE]`\n\n"
            "Examples:\n"
            "`/research Tesla`\n"
            "`/research Nike https://nike.com`",
            parse_mode="Markdown",
        )
        return

    company = args[0]
    website = args[1] if len(args) > 1 else f"https://www.{company.lower()}.com"
    keyword = company  # Use company name as Meta Ads search keyword

    # ── Update session ────────────────────────────────────────────────────────
    _session["company"] = company
    _session["website"] = website
    _session["status"] = "running"
    _session["started_at"] = datetime.now().isoformat()
    _session["completed_at"] = None
    _session["error"] = None

    logger.info(f"Telegram | /research '{company}' | website='{website}'")

    status_msg = await update.message.reply_text(
        f"⏳ Running pipeline for *{company}*…\n"
        f"Website: {website}\n\n"
        "This usually takes 2–3 minutes. I'll message you when done.",
        parse_mode="Markdown",
    )

    try:
        # Run blocking pipeline in a thread so the bot stays responsive
        result = await asyncio.to_thread(
            marketing_manager.run,
            company=company,
            website=website,
            keyword=keyword,
        )

        _session["status"] = "completed"
        _session["completed_at"] = datetime.now().isoformat()

        # Persist to history
        _session["history"].append({
            "company": company,
            "website": website,
            "started_at": _session["started_at"],
            "completed_at": _session["completed_at"],
            "status": "completed",
        })

        await status_msg.edit_text(
            f"✅ Pipeline complete for *{company}*!\n\n"
            f"Use /report or /pdf to download the report.\n"
            f"Use /ads, /script, /influencers for individual outputs.",
            parse_mode="Markdown",
        )

        # Auto-send Markdown report
        report_path = REPORT_DIR / "marketing_report.md"
        if report_path.exists():
            await _send_file(
                update,
                report_path,
                "📄 Marketing Report (Markdown)",
                f"{company}_marketing_report.md",
            )

        # Auto-send PDF
        pdf_path = PDF_DIR / "marketing_report.pdf"
        if pdf_path.exists():
            await _send_file(
                update,
                pdf_path,
                "📊 Marketing Report (PDF)",
                f"{company}_marketing_report.pdf",
            )

    except Exception as exc:
        logger.error(f"Pipeline failed for '{company}': {exc}")
        _session["status"] = "failed"
        _session["error"] = str(exc)
        _session["history"].append({
            "company": company,
            "website": website,
            "started_at": _session["started_at"],
            "completed_at": datetime.now().isoformat(),
            "status": "failed",
            "error": str(exc),
        })
        await status_msg.edit_text(
            f"❌ Pipeline failed for *{company}*.\n\nError: `{exc}`",
            parse_mode="Markdown",
        )


async def cmd_report(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    company = _session.get("company", "company")
    await _send_file(
        update,
        REPORT_DIR / "marketing_report.md",
        "📄 Last Marketing Report (Markdown)",
        f"{company}_marketing_report.md",
    )


async def cmd_pdf(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    company = _session.get("company", "company")
    await _send_file(
        update,
        PDF_DIR / "marketing_report.pdf",
        "📊 Last Marketing Report (PDF)",
        f"{company}_marketing_report.pdf",
    )


async def cmd_ads(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _send_file(update, ADS_JSON, "📋 Meta Ads Data", "ads.json")


async def cmd_script(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _send_file(update, SCRIPT_JSON, "✍️ Ad Script", "ad_script.json")


async def cmd_influencers(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _send_file(update, INFLUENCER_JSON, "🌟 Influencer Targets", "influencers.json")


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    status = _session["status"]
    company = _session.get("company") or "—"
    started = _session.get("started_at") or "—"
    completed = _session.get("completed_at") or "—"
    error = _session.get("error") or "—"

    emoji = {"idle": "💤", "running": "⏳", "completed": "✅", "failed": "❌"}.get(
        status, "❓"
    )

    text = (
        f"{emoji} *Pipeline Status*\n\n"
        f"*Status:*    {status}\n"
        f"*Company:*   {company}\n"
        f"*Started:*   {started}\n"
        f"*Completed:* {completed}\n"
    )
    if status == "failed":
        text += f"*Error:*     `{error}`\n"

    await update.message.reply_text(text, parse_mode="Markdown")


async def cmd_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    history = _session.get("history", [])

    if not history:
        await update.message.reply_text("No runs recorded in this session yet.")
        return

    lines = ["📜 *Run History* (this session)\n"]
    for i, run in enumerate(reversed(history[-10:]), 1):  # Last 10
        emoji = "✅" if run["status"] == "completed" else "❌"
        lines.append(
            f"{i}. {emoji} *{run['company']}* — {run.get('started_at', '—')[:19]}"
        )

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


# ─── Bot setup ────────────────────────────────────────────────────────────────

async def run_bot() -> None:
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN is not set in .env. Bot cannot start.")
        return

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start",       cmd_start))
    app.add_handler(CommandHandler("help",        cmd_help))
    app.add_handler(CommandHandler("research",    cmd_research))
    app.add_handler(CommandHandler("report",      cmd_report))
    app.add_handler(CommandHandler("pdf",         cmd_pdf))
    app.add_handler(CommandHandler("ads",         cmd_ads))
    app.add_handler(CommandHandler("script",      cmd_script))
    app.add_handler(CommandHandler("influencers", cmd_influencers))
    app.add_handler(CommandHandler("status",      cmd_status))
    app.add_handler(CommandHandler("history",     cmd_history))

    logger.info("Telegram bot starting…")

    await app.initialize()
    await app.start()
    await app.updater.start_polling()

    try:
        await asyncio.Event().wait()
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()


def main() -> None:
    asyncio.run(run_bot())


if __name__ == "__main__":
    main()
