"""
PDF Skill
Generates a professional, branded marketing intelligence report PDF.

Uses ReportLab's PLATYPUS framework (pure Python — no system dependencies).

Layout:
  Page 1  : Cover (company name, date)
  Page 2  : Executive Summary
  Page 3  : Research & Competitor Analysis
  Page 4  : Meta Ads Intelligence (table)
  Page 5  : Customer Pain Analysis
  Page 6  : Generated Ad Script
  Page 7  : Influencer Targets (table)
  Page 8  : Personalised Outreach
  Page 9  : Recommendations & Action Plan
  Page 10 : Appendix
"""

from datetime import datetime
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from config.settings import PDF_DIR
from utils.logger import logger

# ─── Brand palette ────────────────────────────────────────────────────────────
_NAVY = colors.HexColor("#1B2A4A")
_BLUE = colors.HexColor("#2E86AB")
_LIGHT = colors.HexColor("#F4F6F8")
_MID = colors.HexColor("#BDC3C7")
_MUTED = colors.HexColor("#7F8C8D")
_WHITE = colors.white
_BLACK = colors.black

# ─── Page geometry ────────────────────────────────────────────────────────────
_W, _H = A4  # 210 × 297 mm
_CONTENT_W = _W - 30 * mm  # 180 mm (15 mm margins each side)


# ─── Style factory ────────────────────────────────────────────────────────────

def _make_styles() -> dict[str, ParagraphStyle]:
    return {
        "cover_title": ParagraphStyle(
            "cover_title",
            fontName="Helvetica-Bold",
            fontSize=26,
            textColor=_WHITE,
            alignment=TA_CENTER,
            spaceAfter=4,
            leading=32,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            fontName="Helvetica",
            fontSize=12,
            textColor=_MID,
            alignment=TA_CENTER,
            spaceAfter=3,
        ),
        "cover_label": ParagraphStyle(
            "cover_label",
            fontName="Helvetica-Oblique",
            fontSize=10,
            textColor=_MID,
            alignment=TA_CENTER,
        ),
        "h1": ParagraphStyle(
            "h1",
            fontName="Helvetica-Bold",
            fontSize=16,
            textColor=_NAVY,
            spaceBefore=14,
            spaceAfter=6,
        ),
        "h2": ParagraphStyle(
            "h2",
            fontName="Helvetica-Bold",
            fontSize=11,
            textColor=_BLUE,
            spaceBefore=8,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Helvetica",
            fontSize=9,
            textColor=_BLACK,
            leading=13,
            spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            fontName="Helvetica",
            fontSize=9,
            textColor=_BLACK,
            leading=13,
            leftIndent=10,
            spaceAfter=2,
        ),
        "caption": ParagraphStyle(
            "caption",
            fontName="Helvetica-Oblique",
            fontSize=8,
            textColor=_MUTED,
            spaceAfter=4,
        ),
        # Inline table cell styles
        "th": ParagraphStyle(
            "th",
            fontName="Helvetica-Bold",
            fontSize=8,
            textColor=_WHITE,
            leading=10,
        ),
        "td": ParagraphStyle(
            "td",
            fontName="Helvetica",
            fontSize=8,
            textColor=_BLACK,
            leading=10,
        ),
        "td_key": ParagraphStyle(
            "td_key",
            fontName="Helvetica-Bold",
            fontSize=9,
            textColor=_NAVY,
            leading=12,
        ),
        "td_val": ParagraphStyle(
            "td_val",
            fontName="Helvetica",
            fontSize=9,
            textColor=_BLACK,
            leading=12,
        ),
    }


# ─── Page decorators ─────────────────────────────────────────────────────────

def _draw_header_footer(canvas: Any, doc: Any) -> None:
    """Header bar + footer line drawn on every page after the cover."""
    canvas.saveState()

    # Header bar
    canvas.setFillColor(_NAVY)
    canvas.rect(0, _H - 18 * mm, _W, 18 * mm, fill=True, stroke=False)
    canvas.setFillColor(_WHITE)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(15 * mm, _H - 11 * mm, "CrowdWisdom Marketing Intelligence Report")
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(_W - 15 * mm, _H - 11 * mm, datetime.now().strftime("%d %B %Y"))

    # Footer
    canvas.setStrokeColor(_MID)
    canvas.line(15 * mm, 14 * mm, _W - 15 * mm, 14 * mm)
    canvas.setFillColor(_MUTED)
    canvas.setFont("Helvetica", 7)
    canvas.drawCentredString(_W / 2, 8 * mm, f"Page {doc.page}  ·  CrowdWisdom Marketing Agent")

    canvas.restoreState()


# ─── Layout helpers ──────────────────────────────────────────────────────────

def _divider(story: list, styles: dict) -> None:
    story.append(HRFlowable(width="100%", thickness=1.5, color=_BLUE, spaceAfter=4))


def _h1(story: list, styles: dict, text: str) -> None:
    _divider(story, styles)
    story.append(Paragraph(text, styles["h1"]))


def _h2(story: list, styles: dict, text: str) -> None:
    story.append(Paragraph(text, styles["h2"]))


def _body(story: list, styles: dict, text: str) -> None:
    if text:
        story.append(Paragraph(text, styles["body"]))


def _bullets(story: list, styles: dict, items: list[str]) -> None:
    for item in items:
        story.append(Paragraph(f"• {str(item)}", styles["bullet"]))


def _kv_table(story: list, styles: dict, rows: list[tuple[str, str]]) -> None:
    """Two-column key/value table with a shaded key column."""
    data = [
        [
            Paragraph(k, styles["td_key"]),
            Paragraph(str(v), styles["td_val"]),
        ]
        for k, v in rows
    ]
    t = Table(data, colWidths=[52 * mm, _CONTENT_W - 52 * mm])
    commands = [
        ("BACKGROUND", (0, 0), (0, -1), _LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.4, _MID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    t.setStyle(TableStyle(commands))
    story.append(t)
    story.append(Spacer(1, 4 * mm))


def _data_table(
    story: list,
    styles: dict,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
) -> None:
    """Generic data table with navy header row and alternating row shading."""
    header_row = [Paragraph(h, styles["th"]) for h in headers]
    table_data = [header_row] + [
        [Paragraph(str(cell)[:120], styles["td"]) for cell in row]
        for row in rows
    ]

    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), _NAVY),
        ("GRID", (0, 0), (-1, -1), 0.4, _MID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    # Alternating row background
    for i in range(1, len(table_data)):
        bg = _LIGHT if i % 2 == 0 else _WHITE
        commands.append(("BACKGROUND", (0, i), (-1, i), bg))

    t = Table(table_data, colWidths=col_widths)
    t.setStyle(TableStyle(commands))
    story.append(t)
    story.append(Spacer(1, 4 * mm))


# ─── Section builders ─────────────────────────────────────────────────────────

def _cover(story: list, styles: dict, company: str, website: str, generated_at: str) -> None:
    cover_rows = [
        [Paragraph("MARKETING INTELLIGENCE REPORT", styles["cover_label"])],
        [Paragraph(company, styles["cover_title"])],
        [Paragraph(website, styles["cover_sub"])],
        [Paragraph(" ", styles["cover_sub"])],
        [Paragraph(f"Generated: {generated_at}", styles["cover_sub"])],
        [Paragraph("Powered by CrowdWisdom Multi-Agent System", styles["cover_label"])],
    ]
    cover_table = Table(cover_rows, colWidths=[_CONTENT_W])
    cover_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), _NAVY),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, 0), 20),
        ("TOPPADDING", (0, 1), (-1, 1), 16),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 16),
        ("TOPPADDING", (0, 2), (-1, -1), 6),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 20),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(Spacer(1, 55 * mm))
    story.append(cover_table)
    story.append(PageBreak())


def _exec_summary(
    story: list,
    styles: dict,
    company: str,
    website: str,
    ads: list,
    influencers: dict,
    generated_at: str,
) -> None:
    _h1(story, styles, "1. Executive Summary")
    _body(
        story,
        styles,
        f"This report presents a full marketing intelligence analysis for "
        f"<b>{company}</b> ({website}). The analysis covers competitor research, "
        f"Meta Ads intelligence, customer pain-point extraction, ad script "
        f"generation, influencer identification, and personalised outreach — "
        f"all generated autonomously by the CrowdWisdom Multi-Agent System.",
    )
    story.append(Spacer(1, 3 * mm))
    _kv_table(
        story,
        styles,
        [
            ("Company", company),
            ("Website", website),
            ("Ads Analysed", str(len(ads))),
            ("Influencers Found", str(len(influencers.get("influencers", [])))),
            ("Generated At", generated_at),
        ],
    )


def _research_section(story: list, styles: dict, research: str) -> None:
    story.append(PageBreak())
    _h1(story, styles, "2. Research & Competitor Analysis")

    if not research:
        _body(story, styles, "Research data not available.")
        return

    for line in research.splitlines():
        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 2 * mm))
        elif stripped.startswith("### "):
            story.append(Paragraph(stripped[4:], styles["h2"]))
        elif stripped.startswith("## "):
            story.append(Paragraph(stripped[3:], styles["h2"]))
        elif stripped.startswith("# "):
            story.append(Paragraph(stripped[2:], styles["h1"]))
        elif stripped.startswith(("- ", "* ")):
            story.append(Paragraph(f"• {stripped[2:]}", styles["bullet"]))
        elif stripped.startswith("**") and stripped.endswith("**"):
            story.append(Paragraph(f"<b>{stripped[2:-2]}</b>", styles["body"]))
        else:
            story.append(Paragraph(stripped, styles["body"]))


def _ads_section(story: list, styles: dict, ads: list[dict]) -> None:
    story.append(PageBreak())
    _h1(story, styles, "3. Meta Ads Intelligence")
    _body(
        story,
        styles,
        f"<b>{len(ads)}</b> competitor advertisements were retrieved from the "
        "Meta Ads Library and analysed for patterns, hooks, and CTAs.",
    )
    story.append(Spacer(1, 2 * mm))

    if not ads:
        _body(story, styles, "No ad data available.")
        return

    rows = []
    for ad in ads[:25]:  # Cap for page layout
        rows.append([
            str(ad.get("advertiser") or "—")[:28],
            str(ad.get("status") or "—")[:10],
            str(ad.get("headline") or ad.get("ad_text") or "—")[:55],
            str(ad.get("cta") or "—")[:20],
        ])

    _data_table(
        story,
        styles,
        ["Advertiser", "Status", "Headline / Body", "CTA"],
        rows,
        [38 * mm, 18 * mm, 88 * mm, 36 * mm],
    )


def _pain_section(story: list, styles: dict, pain: dict) -> None:
    story.append(PageBreak())
    _h1(story, styles, "4. Customer Pain Analysis")

    if not pain or "raw_output" in pain:
        _body(story, styles, "Pain analysis data not available.")
        return

    sections: list[tuple[str, list]] = [
        ("Pain Points", pain.get("pain_points", [])),
        ("Marketing Angles", pain.get("marketing_angles", [])),
        ("Hooks", pain.get("hooks", [])),
        ("Offers", pain.get("offers", [])),
        ("Calls to Action", pain.get("calls_to_action", [])),
    ]
    for title, items in sections:
        if items:
            _h2(story, styles, title)
            _bullets(story, styles, [str(i) for i in items])

    if pain.get("summary"):
        _h2(story, styles, "Summary")
        _body(story, styles, str(pain["summary"]))


def _script_section(story: list, styles: dict, script: dict) -> None:
    story.append(PageBreak())
    _h1(story, styles, "5. Generated Ad Script")

    if not script or "raw_output" in script:
        _body(story, styles, "Ad script data not available.")
        return

    _kv_table(
        story,
        styles,
        [
            ("Headline", str(script.get("headline", "—"))),
            ("Hook", str(script.get("hook", "—"))),
            ("Body Copy", str(script.get("body", "—"))),
            ("Call to Action", str(script.get("call_to_action", "—"))),
            ("Marketing Angle", str(script.get("marketing_angle", "—"))),
        ],
    )


def _influencers_section(story: list, styles: dict, influencers: dict) -> None:
    story.append(PageBreak())
    _h1(story, styles, "6. Influencer Targets")

    inf_list: list[dict] = influencers.get("influencers", [])
    if not inf_list:
        _body(story, styles, "Influencer data not available.")
        return

    _body(story, styles, f"<b>{len(inf_list)}</b> influencer targets identified.")
    story.append(Spacer(1, 2 * mm))

    rows = []
    for inf in inf_list:
        rows.append([
            str(inf.get("name", "—"))[:22],
            str(inf.get("platform", "—"))[:12],
            str(inf.get("followers", "—"))[:12],
            str(inf.get("audience", "—"))[:28],
            str(inf.get("reason", "—"))[:45],
        ])

    _data_table(
        story,
        styles,
        ["Name", "Platform", "Followers", "Audience", "Why Them"],
        rows,
        [32 * mm, 20 * mm, 20 * mm, 44 * mm, 64 * mm],
    )


def _outreach_section(story: list, styles: dict, outreach: dict) -> None:
    story.append(PageBreak())
    _h1(story, styles, "7. Personalised Outreach Messages")

    messages: list[dict] = outreach.get("messages", [])
    if not messages:
        _body(story, styles, "Outreach data not available.")
        return

    for i, msg in enumerate(messages, 1):
        _h2(story, styles, f"{i}. {msg.get('name', 'Influencer')}")
        _kv_table(
            story,
            styles,
            [
                ("Subject Line", str(msg.get("subject", "—"))),
                ("Email", str(msg.get("email", "—"))),
                ("Twitter / DM", str(msg.get("twitter_dm", "—"))),
                ("Why Them", str(msg.get("why_them", "—"))),
            ],
        )


def _recommendations_section(story: list, styles: dict) -> None:
    story.append(PageBreak())
    _h1(story, styles, "8. Recommendations & Action Plan")

    _h2(story, styles, "Immediate Actions  (0 – 7 days)")
    _bullets(story, styles, [
        "Launch the generated ad script on Meta (Facebook + Instagram).",
        "Contact the top 3 influencers via the provided email templates.",
        "Set up conversion tracking and UTM parameters on the landing page.",
    ])

    _h2(story, styles, "Short-Term  (7 – 30 days)")
    _bullets(story, styles, [
        "A/B test the hooks identified in the pain analysis.",
        "Follow up with influencers who have not responded within 5 days.",
        "Monitor ad spend vs. CPA and iterate based on performance data.",
    ])

    _h2(story, styles, "Long-Term  (30 – 90 days)")
    _bullets(story, styles, [
        "Build a paid influencer ambassador programme with the top performers.",
        "Expand Meta Ads to additional countries based on early performance.",
        "Re-run this pipeline monthly to capture new competitor activity.",
    ])


def _appendix_section(story: list, styles: dict) -> None:
    story.append(PageBreak())
    _h1(story, styles, "Appendix — Output Files")
    _body(
        story,
        styles,
        "All raw JSON and Markdown data is saved alongside this PDF report.",
    )
    _h2(story, styles, "Generated Files")
    _bullets(story, styles, [
        "outputs/ads.json                   — raw Meta Ads data",
        "outputs/pain_analysis.json         — extracted pain points",
        "outputs/ad_script.json             — generated ad script",
        "outputs/influencers.json           — influencer targets",
        "outputs/outreach.json              — personalised outreach messages",
        "outputs/reports/research.md        — competitor research report",
        "outputs/reports/marketing_report.md — full Markdown report",
        "outputs/pdf/marketing_report.pdf   — this PDF report",
    ])


# ─── Public API ──────────────────────────────────────────────────────────────

class PDFSkill:

    def generate(
        self,
        company: str,
        website: str,
        research: str,
        ads: list[dict[str, Any]],
        pain: dict[str, Any],
        script: dict[str, Any],
        influencers: dict[str, Any],
        outreach: dict[str, Any],
        filename: str = "marketing_report.pdf",
    ) -> Path:
        """
        Generate a branded PDF marketing intelligence report.

        Args:
            company:     Company name (used in cover page and headings).
            website:     Company website URL.
            research:    Markdown string from the Research Agent.
            ads:         List of cleaned ad dicts from the Ads Agent.
            pain:        Pain analysis dict from the Pain Agent.
            script:      Ad script dict from the Script Agent.
            influencers: Influencer dict ({"influencers": [...]}) from Influencer Agent.
            outreach:    Outreach dict ({"messages": [...]}) from Outreach Agent.
            filename:    Output filename (default: marketing_report.pdf).

        Returns:
            Absolute path to the generated PDF.
        """
        path = PDF_DIR / filename
        styles = _make_styles()
        generated_at = datetime.now().strftime("%d %B %Y at %H:%M")

        logger.info(f"Generating PDF report for '{company}' → {path}")

        doc = SimpleDocTemplate(
            str(path),
            pagesize=A4,
            leftMargin=15 * mm,
            rightMargin=15 * mm,
            topMargin=24 * mm,
            bottomMargin=22 * mm,
            title=f"{company} — Marketing Intelligence Report",
            author="CrowdWisdom Marketing Agent",
            subject="AI-generated marketing intelligence",
        )

        story: list = []

        # Build each section
        _cover(story, styles, company, website, generated_at)
        _exec_summary(story, styles, company, website, ads, influencers, generated_at)
        _research_section(story, styles, research)
        _ads_section(story, styles, ads)
        _pain_section(story, styles, pain)
        _script_section(story, styles, script)
        _influencers_section(story, styles, influencers)
        _outreach_section(story, styles, outreach)
        _recommendations_section(story, styles)
        _appendix_section(story, styles)

        try:
            doc.build(
                story,
                onFirstPage=lambda c, d: None,   # No header/footer on cover
                onLaterPages=_draw_header_footer,
            )
            logger.info(f"PDF report generated successfully → {path}")
        except Exception as exc:
            logger.error(f"PDF generation failed: {exc}")

        return path


# Singleton instance
pdf_skill = PDFSkill()
