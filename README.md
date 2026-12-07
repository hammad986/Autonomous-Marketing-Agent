# 🤖 CrowdWisdom Marketing Agent

> **AI-powered multi-agent marketing intelligence system** for any company.
> Researches competitors, scrapes real Meta Ads, extracts pain points, generates
> ad scripts, finds influencers, writes personalised outreach — and compiles it
> all into a branded PDF report.  Controllable via CLI or Telegram bot.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Production--Ready-brightgreen)
![LLM](https://img.shields.io/badge/LLM-OpenRouter%20%7C%20Qwen3--32B-orange)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔍 **Research Agent** | LLM-powered competitor & market analysis |
| 📢 **Meta Ads Agent** | Real ads scraped from Meta Ads Library via Apify |
| 🧠 **Pain Agent** | Extracts pain points, hooks, offers, and CTAs from ads |
| ✍️ **Script Agent** | Generates high-converting Facebook/Instagram ad copy |
| 🌟 **Influencer Agent** | Finds niche-relevant influencer targets for any company |
| 📬 **Outreach Agent** | Writes personalised email + Twitter DM outreach |
| 📄 **Markdown Report** | Full structured marketing report |
| 📊 **PDF Report** | Branded, professional PDF with tables and colour design |
| 🤖 **Telegram Bot** | Full command interface — trigger runs, fetch outputs |
| 📝 **Logging** | Structured logs via `loguru` — console + rotating file |

---

## 🏗️ Architecture

```
  main.py / telegram_bot.py (/research COMPANY)
                │
                ▼
        ┌──────────────────┐
        │  MarketingManager │  ← orchestrates all steps
        └────────┬─────────┘
                 │
     ┌───────────┼────────────────────────────┐
     │           │            │               │
     ▼           ▼            ▼               ▼
ResearchAgent  AdsAgent   PainAgent      ScriptAgent
  (LLM)        (Apify)      (LLM)          (LLM)
     │           │            │               │
     └───────────┴────────────┴───────────────┘
                             │
               ┌─────────────┼──────────────┐
               │             │              │
               ▼             ▼              ▼
        InfluencerAgent  OutreachAgent  PDFSkill
            (LLM)           (LLM)      (ReportLab)
               │             │              │
               └─────────────┴──────────────┘
                             │
                      outputs/ directory
                    ┌─────────────────┐
                    │ ads.json        │
                    │ pain_analysis   │
                    │ ad_script.json  │
                    │ influencers     │
                    │ outreach.json   │
                    │ reports/*.md    │
                    │ pdf/*.pdf       │
                    └─────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.10+ |
| LLM | [OpenRouter](https://openrouter.ai) · `qwen/qwen3-32b` (default, any model works) |
| Ads Scraping | [Apify](https://apify.com) · `solidcode/meta-ads-library-scraper` |
| PDF Generation | [ReportLab](https://www.reportlab.com) (pure Python) |
| Logging | [Loguru](https://github.com/Delgan/loguru) |
| Telegram | [python-telegram-bot](https://python-telegram-bot.org) v20+ (async) |

---

## 📁 Project Structure

```
CrowdWisdom-Marketing-Agent/
├── agents/
│   ├── marketing_manager.py   ← orchestrates the pipeline
│   ├── research_agent.py      ← competitor research (LLM)
│   ├── ads_agent.py           ← Meta Ads scraping (Apify)
│   ├── pain_agent.py          ← pain point extraction (LLM)
│   ├── script_agent.py        ← ad script generation (LLM)
│   ├── influencer_agent.py    ← influencer finder (LLM)
│   └── outreach_agent.py      ← outreach writer (LLM)
├── config/
│   └── settings.py            ← all constants, paths, API keys
├── skills/
│   ├── llm_skill.py           ← LLM wrapper with retry logic
│   ├── apify_skill.py         ← Apify client wrapper
│   ├── output_skill.py        ← JSON + Markdown file writer
│   ├── report_skill.py        ← Markdown report assembler
│   ├── pdf_skill.py           ← branded PDF generator (ReportLab)
│   └── youtube_skill.py       ← YouTube scraper (available, unused)
├── utils/
│   ├── logger.py              ← centralised loguru logger
│   └── helpers.py             ← shared utilities (JSON parsing, etc.)
├── tests/                     ← all test_*.py files
├── outputs/
│   ├── ads.json
│   ├── pain_analysis.json
│   ├── ad_script.json
│   ├── influencers.json
│   ├── outreach.json
│   ├── reports/               ← .md reports
│   └── pdf/                   ← .pdf reports
├── logs/                      ← auto-created, rotating daily logs
├── CrowdWisdomVault/          ← Obsidian knowledge vault
├── .env                       ← secrets (never committed)
├── .gitignore
├── generate_report.py         ← standalone report compiler
├── main.py                    ← CLI entry point
├── telegram_bot.py            ← Telegram bot entry point
└── requirements.txt
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/CrowdWisdom-Marketing-Agent.git
cd CrowdWisdom-Marketing-Agent
```

### 2. Create a virtual environment

```bash
python -m venv my_env

# Windows
my_env\Scripts\activate

# macOS / Linux
source my_env/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_openrouter_api_key
APIFY_API_TOKEN=your_apify_token
TELEGRAM_BOT_TOKEN=your_telegram_bot_token   # optional
```

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENROUTER_API_KEY` | ✅ | Get free key at [openrouter.ai](https://openrouter.ai) |
| `APIFY_API_TOKEN` | ✅ | Get token at [apify.com](https://apify.com) |
| `TELEGRAM_BOT_TOKEN` | Optional | Only needed for the Telegram bot |

---

## 🚀 Usage

### CLI — Run the full pipeline

```bash
python main.py
```

Uses the default company (`CrowdWisdomTrading`) defined in `config/settings.py`.

### CLI — Compile reports from existing outputs

```bash
python generate_report.py
```

Reads existing JSON/Markdown files and generates a fresh Markdown + PDF report.

### Telegram Bot

```bash
python telegram_bot.py
```

---

## 🤖 Telegram Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message |
| `/help` | Full command reference |
| `/research COMPANY [WEBSITE]` | Run the full pipeline for any company |
| `/report` | Download the last Markdown report |
| `/pdf` | Download the last PDF report |
| `/ads` | Download the last ads JSON |
| `/script` | Download the last ad script JSON |
| `/influencers` | Download the last influencers JSON |
| `/status` | Show current pipeline status |
| `/history` | Show run history for this session |

### Examples

```
/research CrowdWisdomTrading
/research Tesla https://tesla.com
/research Nike
/research OpenAI https://openai.com
```

---

## 📊 Pipeline Output Files

After a successful run, the following files are created:

| File | Description |
|------|-------------|
| `outputs/ads.json` | Scraped & normalised Meta Ads |
| `outputs/pain_analysis.json` | Extracted pain points, hooks, CTAs |
| `outputs/ad_script.json` | Generated ad script (JSON) |
| `outputs/influencers.json` | Influencer targets |
| `outputs/outreach.json` | Personalised outreach messages |
| `outputs/reports/research.md` | Competitor analysis (Markdown) |
| `outputs/reports/marketing_report.md` | Full Markdown report |
| `outputs/pdf/marketing_report.pdf` | Branded PDF report |
| `logs/crowdwisdom_YYYY-MM-DD.log` | Daily rotating log file |

---

## 🔧 Configuration

All project constants live in [`config/settings.py`](config/settings.py).

Key settings you can customise:

```python
DEFAULT_MODEL    = "qwen/qwen3-32b"   # Switch to any OpenRouter model
DEFAULT_MAX_ADS  = 10                 # Ads to scrape per run
LLM_RETRY_ATTEMPTS = 3               # Retry attempts on API errors
```

---

## 🗺️ Future Work

- [ ] Google Search integration for Research Agent (Serper.dev)
- [ ] Website content extraction for deeper competitor analysis
- [ ] Telegram user authorisation whitelist
- [ ] Database persistence for run history (SQLite)
- [ ] Scheduled recurring runs (weekly market intelligence)
- [ ] Multi-company batch processing
- [ ] Campaign performance tracking integration
- [ ] Slack / Discord notification support

---

## 📄 License

MIT © CrowdWisdomTrading

---

*Founder of [PaperPlanePDF.me](https://paperplanepdf.me), an advanced PDF editor. Use it for free without signing in; some advanced features require an account, with 10 free OCR/AI uses per day.*
